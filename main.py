import json
import os
import platform
import sys

from PySide6.QtMultimedia import QMediaPlayer
from PySide6.QtWidgets import (QApplication, QMainWindow, QFileDialog, QMessageBox)

from templates.Buttons_menu import Buttons_menu
from templates.Dj_panel import Dj_panel
from templates.TableWindow import TableWindow
from utils.Audio import Audio
from utils.Parse_folder import Parse_folder

system = platform.system()
if system == "Windows":
    os.environ['QT_MEDIA_BACKEND'] = 'windows'
elif system == "Linux":
    os.environ['QT_MEDIA_BACKEND'] = 'gstreamer'

class Constructor_app(QMainWindow):#класс с логикой программы

    def __init__(self):

        super().__init__()

        self.prev_row = None
        self.prev_audio_path = None
        self.audio_list = []

        self.audio_player = Audio()
        self.audio_player.player.mediaStatusChanged.connect(self.audio_is_end)

        self.table_audio = TableWindow()
        self.setCentralWidget(self.table_audio)

        self.dj_panel = Dj_panel(self.audio_player)

        self.dj_panel.set_connect("speed_slider", "valueChanged", self.dj_panel_change_speed)
        self.dj_panel.set_connect("volume_slider", "valueChanged", self.dj_panel_change_volume)
        self.dj_panel.set_connect("position_slider", "valueChanged", self.dj_slider_value_changed)

        self.dj_panel.set_connect("timer", "timeout", self.dj_update_slider_position)

        self.dj_panel.set_connect("position_slider", "sliderReleased", self.dj_slider_released)

        self.dj_panel.set_connect("button_pause", "clicked",
                                  lambda: self.click_on_audio_row(row=self.prev_row, column=-1))
        self.dj_panel.set_connect("button_prev_audio", "clicked",
                                  lambda: self.dj_panel_click_prev_next_audio(isPrev=True, isRecursion=False))
        self.dj_panel.set_connect("button_next_audio", "clicked",
                                  lambda: self.dj_panel_click_prev_next_audio(isPrev=False, isRecursion=False))

        self.init_app()
        self.selected_path = ""

        self.table_audio.set_connect(self.click_on_audio_row)

        self.audio_parser = Parse_folder()

        self.audio_parser.file_parsed.connect(self.table_audio.add_data_row)
        self.audio_parser.parsing_error.connect(self.on_parsing_error)
        self.audio_parser.file_parsed.connect(self.filed_parsed)

        self.buttons_menu = Buttons_menu()

        self.buttons_menu.path_button.clicked.connect(self.select_path)
        self.buttons_menu.export_audio_playlist.clicked.connect(self.export_audio_list)
        self.buttons_menu.import_audio_playlist.clicked.connect(self.import_audio_list)

        self.table_audio.set_widget(self.buttons_menu)

    def init_app(self):

        self.setWindowTitle("МедиаПлеер")
        self.resize(800, 600)

    def closeEvent(self, event):#закрытие окна

        if hasattr(self, 'audio_parser'):
            try:
                self.audio_parser.stop_parsing()
            except Exception as e:
                pass

        if hasattr(self, 'dj_panel') and hasattr(self.dj_panel, 'timer'):
            self.dj_panel.timer.stop()

        if hasattr(self, 'audio_player'):
            self.audio_player.player.stop()

        event.accept()

    def turn_off_audio_dj_panel(self):

        if self.dj_panel:
            self.dj_panel.set_speed_value(100)
            self.dj_panel.set_volume_value(10)
            self.dj_panel.hide()

        if self.audio_player:
            self.audio_player.set_speed_player(1)
            self.audio_player.set_volume(0.1)
            self.audio_player.turn_off_audio()

        self.prev_row = None
        self.prev_audio_path = None

    def select_path(self):

        folder = QFileDialog.getExistingDirectory(self, "Выберите папку", "")

        if folder:

            self.selected_path = folder
            print(f"Выбран путь: {self.selected_path}")

            self.turn_off_audio_dj_panel()
            self.table_audio.set_row_count(RowCount=0)
            self.audio_parser.parse_name_audio(self.selected_path)

    def export_audio_list(self):

        list_dict = []

        row_counter = self.table_audio.get_row_counter()

        for i in range(0, row_counter):
            list_dict.append(self.table_audio.get_row_data(i))

        file_path, _ = QFileDialog.getSaveFileName(self,"Сохранение плейлиста","","JSON Files (*.json);;")

        if file_path:
            if not file_path.endswith('.json'):
                file_path += '.json'

            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(list_dict, f, ensure_ascii=False, indent=4)
            except Exception as e:
                print(f"Ошибка при сохранении: {e}")

    def import_audio_list(self):

        file_path, _ = QFileDialog.getOpenFileName(self,"Выберите JSON файл","","JSON Files (*.json);;All Files (*)")

        if file_path:

            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    json_play_list = json.load(file)
            except Exception:
                return

            self.table_audio.set_row_count(0)
            self.turn_off_audio_dj_panel()
            print(json_play_list)
            for i in json_play_list:
                try:
                    self.table_audio.add_data_row(i)
                except Exception as e:
                    print("Error:", e, "row:", i)

    def filed_parsed(self, file_row: dict):
        self.audio_list.append(file_row)

    def on_parsing_error(self, error_msg: str):
        QMessageBox.warning(self, "Ошибка парсинга", error_msg)

    def click_on_audio_row(self, row: int, column: int):#метод включения/выключения аудио(пауза/возобнавление аудио)

        audio_path = self.table_audio.get_cell_data(row, 4)
        if not audio_path:
            return

        audio_status = self.audio_player.get_player_state()

        if self.prev_row is not None or (self.prev_row == row and audio_status == QMediaPlayer.PlayingState):

            self.table_audio.change_icon_on_play(True, self.prev_row)
            self.dj_panel.change_icon_on_play(True)

            if self.prev_row == row and audio_status == QMediaPlayer.PlayingState:

                self.audio_player.stop_audio()
                return

        if self.dj_panel.isHidden():#инициация панели управления параметрами аудио

            self.dj_panel.timer.start()
            self.table_audio.layout.addWidget(self.dj_panel)
            self.dj_panel.show()

        print("a_path", audio_path)

        if self.prev_row == row and audio_status == QMediaPlayer.StoppedState:
            self.audio_player.resume_audio()
        else:
            self.audio_player.play_audio(audio_path)

        self.prev_row = row
        self.prev_audio_path = self.table_audio.get_cell_data(row=row, column=4)

        self.change_both_icons_resume_play(False)

        track_name = self.table_audio.get_cell_data(row, 1)
        self.dj_panel.set_track_name_label(track_name)

    def dj_panel_click_prev_next_audio(self, isPrev: bool, isRecursion: bool, try_counter: int = 0):

        row_count = self.table_audio.get_row_counter()

        if self.prev_row != self.table_audio.get_cell_data(column=4, row=self.prev_row):
            for i in range(row_count):
                print("i:", i)
                if self.table_audio.get_cell_data(column=4, row=i) == self.prev_audio_path:
                    self.prev_row = i
                    print("prev_row!!!!, ", self.prev_row)
                    break

        print("a_list", self.audio_list)
        if try_counter >= row_count - 1:
            QMessageBox.warning(self, "Ошибка", "по указанному пути аудио файлов не найдено")
            return

        if not isRecursion:
            self.table_audio.change_icon_on_play(True, self.prev_row)

        if isPrev:

            if self.prev_row == 0:
                self.prev_row = row_count - 1
            else:
                self.prev_row -= 1
        else:

            if self.prev_row >= row_count - 1:
                self.prev_row = 0
            else:
                self.prev_row += 1

        audio_path = self.table_audio.get_cell_data(self.prev_row, 4)
        self.prev_audio_path = audio_path
        if not audio_path:
            try_counter += 1
            self.dj_panel_click_prev_next_audio(isPrev, True, try_counter)
            return

        self.audio_player.play_audio(audio_path)

        self.table_audio.change_icon_on_play(False, self.prev_row)
        track_name = self.table_audio.get_cell_data(self.prev_row, 1)
        self.dj_panel.set_track_name_label(track_name)

    def dj_panel_change_speed(self, value):

        speed_multiplier = self.dj_panel.speed_value_changed(value)
        self.audio_player.set_speed_player(speed_multiplier)

    def dj_panel_change_volume(self, value):

        volume_level = self.dj_panel.volume_value_changed(value)
        self.audio_player.set_volume(volume_level)

    def dj_slider_value_changed(self, value):
        duration = self.audio_player.get_player_duration()
        self.dj_panel.slider_value_changed(value, duration)

    def dj_update_slider_position(self):

        audio_status = self.audio_player.get_player_state()
        audio_position = self.audio_player.get_player_position()
        audio_duration = self.audio_player.get_player_duration()

        self.dj_panel.update_slider_position(audio_status, audio_position, audio_duration)

    def dj_slider_released(self):

        self.dj_panel.slider_released()
        value = self.dj_panel.get_position_slider()
        player_duration = self.audio_player.get_player_duration()

        if player_duration > 0:
            position = int(player_duration * value / 100)
            self.audio_player.set_audio_position(position)
            self.audio_player.save_audio_position(position)

    def audio_is_end(self):

        duration = self.audio_player.get_player_duration()
        position = self.audio_player.get_player_position()

        if (duration > 0 and position >= duration - 100):

            self.change_both_icons_resume_play(True)

    def change_both_icons_resume_play(self, isPlay: bool):

        self.table_audio.change_icon_on_play(isPlay, self.prev_row)
        self.dj_panel.change_icon_on_play(isPlay)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Constructor_app()
    window.show()
    sys.exit(app.exec())


