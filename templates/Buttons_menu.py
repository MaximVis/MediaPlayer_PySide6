from PySide6.QtWidgets import (QPushButton, QWidget, QHBoxLayout)

class Buttons_menu(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)

        self.path_button = QPushButton("Выбрать путь")

        self.import_audio_playlist = QPushButton("Импорт списка")

        self.export_audio_playlist = QPushButton("Экспорт списка")

        self.layout.addWidget(self.path_button)
        self.layout.addWidget(self.import_audio_playlist)
        self.layout.addWidget(self.export_audio_playlist)