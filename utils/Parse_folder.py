import os
from datetime import datetime
from PySide6.QtCore import QUrl, QEventLoop, QThread, Signal, QObject, QTimer
from PySide6.QtMultimedia import QMediaPlayer
from utils.config import MILLISECS_TO_SECS, SECS_TO_MINS, AUDIO_EXTENSIONS


class Parse_thread(QObject):
    file_parsed = Signal(dict)
    parsing_finished = Signal(list)
    parsing_error = Signal(str)

    def __init__(self):
        super().__init__()
        self.duration_player = QMediaPlayer()
        self._is_running = True

    def parse_name_audio(self, path_folder: str):
        audio_list = []

        try:
            if not os.path.exists(path_folder):
                self.parsing_error.emit(f"Папка не существует: {path_folder}")
                return

            path_to_folder = path_folder

            for filename in os.listdir(path_to_folder):
                if not self._is_running:
                    self.parsing_finished.emit(audio_list)
                    return

                file_path = os.path.join(path_to_folder, filename)

                if os.path.isfile(file_path):
                    _, ext = os.path.splitext(filename)

                    if ext.lower() not in AUDIO_EXTENSIONS:
                        continue

                    try:
                        abs_path = os.path.abspath(file_path)
                        file_name = filename

                        creation_time = os.path.getctime(file_path)
                        creation_date = datetime.fromtimestamp(creation_time).strftime('%d.%m.%Y %H:%M')

                        duration = self._get_audio_duration(file_path)

                        audio_row = {
                            "name": file_name,
                            "date": creation_date,
                            "duration": duration,
                            "path": abs_path
                        }
                        audio_list.append(audio_row)
                        self.file_parsed.emit(audio_row)

                    except Exception as e:
                        print(f"Ошибка обработки файла {filename}: {e}")

            self.parsing_finished.emit(audio_list)

        except Exception as e:
            error_msg = f"Ошибка парсинга папки: {str(e)}"
            print(error_msg)
            self.parsing_error.emit(error_msg)

    def _get_audio_duration(self, file_path: str) -> str:
        try:
            loop = QEventLoop()
            timeout_timer = QTimer()
            timeout_timer.setSingleShot(True)
            timeout_timer.timeout.connect(loop.quit)

            def on_duration_changed(dur):
                if dur > 0:
                    timeout_timer.stop()
                    loop.quit()

            self.duration_player.durationChanged.connect(on_duration_changed)
            self.duration_player.setSource(QUrl.fromLocalFile(file_path))

            timeout_timer.start(5000)
            loop.exec()

            duration_ms = self.duration_player.duration()

            self.duration_player.durationChanged.disconnect(on_duration_changed)

            if duration_ms <= 0:
                return "--:--"

            total_seconds = duration_ms // MILLISECS_TO_SECS
            minutes = total_seconds // SECS_TO_MINS
            seconds = total_seconds % SECS_TO_MINS

            return f"{minutes:02d}:{seconds:02d}"

        except Exception as e:
            print(f"Ошибка при получении длительности {file_path}: {e}")
            return "--:--"
        finally:
            try:
                self.duration_player.stop()
                self.duration_player.setSource(QUrl())
            except:
                pass

    def stop(self):
        self._is_running = False
        try:
            if self.duration_player.playbackState() == QMediaPlayer.PlayingState:
                self.duration_player.stop()
        except:
            pass

    def __del__(self):
        try:
            self.duration_player.deleteLater()
        except:
            pass


class Parse_folder(QObject):
    file_parsed = Signal(dict)
    parsing_started = Signal()
    parsing_finished = Signal(list)
    parsing_error = Signal(str)

    def __init__(self):
        super().__init__()
        self.thread = None
        self.parse_thread = None
        self.is_running = False

    def parse_name_audio(self, path_folder: str):

        if self.is_running:
            self.stop_parsing()

        if self.thread and self.thread.isRunning():
            self.thread.quit()
            self.thread.wait(1000)

        self.is_running = True

        self.thread = QThread()
        self.parse_thread = Parse_thread()
        self.parse_thread.moveToThread(self.thread)

        self.parse_thread.file_parsed.connect(self.file_parsed)
        self.parse_thread.parsing_finished.connect(self._on_parsing_finished)
        self.parse_thread.parsing_error.connect(self.parsing_error)

        self.thread.started.connect(lambda: self.parse_thread.parse_name_audio(path_folder))
        self.parse_thread.parsing_finished.connect(self.thread.quit)
        self.parse_thread.parsing_finished.connect(self.parse_thread.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)
        self.thread.finished.connect(self._on_thread_finished)

        self.thread.start()
        self.parsing_started.emit()

    def _on_parsing_finished(self, audio_list):
        self.parsing_finished.emit(audio_list)

    def _on_thread_finished(self):
        self.is_running = False
        self.thread = None
        self.parse_thread = None

    def stop_parsing(self):
        if self.parse_thread:
            try:
                self.parse_thread.stop()
            except:
                pass

        if self.thread and self.thread.isRunning():
            try:
                self.thread.quit()
                self.thread.wait(1000)
            except:
                pass

        self._on_thread_finished()