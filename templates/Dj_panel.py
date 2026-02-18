from PySide6.QtCore import Qt, QTimer
from PySide6.QtMultimedia import QMediaPlayer
from PySide6.QtWidgets import (QPushButton, QLabel, QVBoxLayout, QWidget, QHBoxLayout, QSlider, QFrame)
from utils.config import MILLISECS_TO_SECS, SECS_TO_MINS, MILLISECS_TO_MINS, UPDATE_SLIDER_MS

class Dj_panel(QFrame):# класс для создания/взаимодействия с панелью управления параметрами аудиозаписи

    def __init__(self, audio_player, parent=None):

        super().__init__(parent)
        self.audio_player = audio_player
        self.is_slider_pressed = False
        self.setup_ui()

        self.timer = QTimer()
        self.timer.setInterval(UPDATE_SLIDER_MS)
        #self.start_timer()

    def setup_ui(self):#создание панели управления параметрами аудиозаписи

        self.setFrameStyle(QFrame.Panel | QFrame.Raised)
        self.setLineWidth(2)

        panel_layout = QVBoxLayout(self)
        panel_layout.setContentsMargins(10, 5, 10, 5)

        # Label с названием текущего трека
        self.track_name_label = QLabel("")
        self.track_name_label.setAlignment(Qt.AlignCenter)
        panel_layout.addWidget(self.track_name_label)

        # слайдер для позиции трека
        slider_layout = QHBoxLayout()
        self.time_label = QLabel("00:00")
        self.time_label.setFixedWidth(50)
        slider_layout.addWidget(self.time_label)

        self.position_slider = QSlider(Qt.Horizontal)
        self.position_slider.setRange(0, 100)
        self.position_slider.setValue(0)

        self.position_slider.sliderPressed.connect(self.slider_pressed)

        slider_layout.addWidget(self.position_slider)

        self.duration_label = QLabel("00:00")
        self.duration_label.setFixedWidth(50)
        slider_layout.addWidget(self.duration_label)
        panel_layout.addLayout(slider_layout)

        # Контейнер для всех элементов управления
        main_controls_layout = QHBoxLayout()

        # Блок скорости
        speed_block = QHBoxLayout()
        speed_label = QLabel("Скорость:")
        speed_label.setFixedWidth(60)
        speed_block.addWidget(speed_label)

        self.speed_slider = QSlider(Qt.Horizontal)
        self.speed_slider.setRange(50, 200)
        #self.speed_slider.setValue(100)
        # self.speed_slider.valueChanged.connect(self.speed_value_changed)
        speed_block.addWidget(self.speed_slider)

        self.speed_value_label = QLabel("1.0x")
        self.speed_value_label.setFixedWidth(40)
        speed_block.addWidget(self.speed_value_label)

        # блок скорости в главный layout
        speed_container = QWidget()
        speed_container.setLayout(speed_block)
        main_controls_layout.addWidget(speed_container, 4)  # 4 части из 10 = 40%

        # Блок кнопок
        button_block = QHBoxLayout()
        button_block.setAlignment(Qt.AlignCenter)

        self.button_prev_audio = self.create_but("|<|")
        #self.button_prev_audio.clicked.connect(self.play_prev_audio)
        button_block.addWidget(self.button_prev_audio)

        self.button_pause = self.create_but("||")
        # self.button_pause.clicked.connect(self.change_icon_on_play)
        button_block.addWidget(self.button_pause)

        self.button_next_audio = self.create_but("|>|")
        # self.button_next_audio.clicked.connect(self.play_next_audio)
        button_block.addWidget(self.button_next_audio)

        # блок кнопок в главный layout
        button_container = QWidget()
        button_container.setLayout(button_block)
        main_controls_layout.addWidget(button_container, 2)  # 2 части из 10 = 20%

        # Блок громкости
        volume_block = QHBoxLayout()
        volume_label = QLabel("Громкость")
        volume_label.setFixedWidth(60)
        volume_block.addWidget(volume_label)

        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setRange(0, 100)
        #self.volume_slider.setValue(10)
        # self.volume_slider.valueChanged.connect(self.volume_value_changed)
        volume_block.addWidget(self.volume_slider)

        self.volume_value_label = QLabel("10%")
        self.volume_value_label.setFixedWidth(40)
        volume_block.addWidget(self.volume_value_label)

        # блок громкости в главный layout
        volume_container = QWidget()
        volume_container.setLayout(volume_block)
        main_controls_layout.addWidget(volume_container, 4)  # 4 части из 10 = 40%

        # главный layout с элементами управления на панель
        controls_container = QWidget()
        controls_container.setLayout(main_controls_layout)
        panel_layout.addWidget(controls_container)

    def set_speed_value(self, speed):
        self.speed_slider.setValue(speed)

    def set_volume_value(self, volume):
        self.volume_slider.setValue(volume)

    def speed_value_changed(self, value):

        speed_multiplier = value / 100.0
        self.speed_value_label.setText(f"{speed_multiplier:.1f}x")

        return speed_multiplier

    def volume_value_changed(self, value):

        volume_level = value / 100.0
        self.volume_value_label.setText(f"{value}%")

        return volume_level

    def create_but(self, but_text: str):#шаблон кнопки

        button = QPushButton(but_text)
        button.setFixedSize(30, 30)
        button.setStyleSheet("""
            QPushButton {
                background-color: white;
                border-radius: 15px;
                padding-top: -3px;
                color: black;
                font-weight: bold;
                border: 2px solid black;
            }""")

        return button

    def set_connect(self, connect_instance, connect_signal, connect_method):

        instance = getattr(self, connect_instance)
        signal = getattr(instance, connect_signal)
        signal.connect(connect_method)
        #self.timer.timeout.connect(self.update_slider_position)

    def change_icon_on_play(self, isPlay: bool):

        if isPlay:
            self.button_pause.setText("|>")
        else:
            self.button_pause.setText("||")

    def start_timer(self):#таймер обновления ползунка
        self.timer.start(UPDATE_SLIDER_MS)

    def stop_timer(self):
        self.timer.stop()

    def slider_pressed(self):#нажатие на ползунок
        self.is_slider_pressed = True
        self.timer.stop()

    def slider_released(self):#ползунок отпустили
        self.is_slider_pressed = False
        self.timer.start(UPDATE_SLIDER_MS)

    def slider_value_changed(self, value, duration):#изменение значение ползунка

        if self.is_slider_pressed:

            if duration > 0:

                position = int(duration * value / 100)

                current_minutes = position // MILLISECS_TO_MINS #position // 60000
                current_seconds = (position // MILLISECS_TO_SECS) % SECS_TO_MINS #(position // 1000) % 60
                self.time_label.setText(f"{current_minutes:02d}:{current_seconds:02d}")

    def get_position_slider(self):
        return self.position_slider.value()

    def update_slider_position(self, audio_status, audio_position, audio_duration):

        if (audio_status == QMediaPlayer.PlayingState and not self.is_slider_pressed):

            if audio_duration > 0:
                progress = int((audio_position / audio_duration) * 100)
                self.position_slider.setValue(progress)

                current_minutes = audio_position // MILLISECS_TO_MINS #audio_position // 60000
                current_seconds = (audio_position // MILLISECS_TO_SECS) % SECS_TO_MINS #(audio_position // 1000) % 60
                self.time_label.setText(f"{current_minutes:02d}:{current_seconds:02d}")

                total_minutes = audio_duration // MILLISECS_TO_MINS #audio_duration // 60000
                total_seconds = (audio_duration // MILLISECS_TO_SECS) % SECS_TO_MINS #(audio_duration // 1000) % 60
                self.duration_label.setText(f"{total_minutes:02d}:{total_seconds:02d}")

    def set_track_name_label(self, audio_name: str):
        self.track_name_label.setText(audio_name)
