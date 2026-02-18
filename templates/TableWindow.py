import os

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QHeaderView,
                               QVBoxLayout, QWidget, QTableWidget, QTableWidgetItem,
                               QMessageBox)

class TableWindow(QWidget):#класс создания/взаимодействия с таблицей

    def __init__(self):#инициализация таблички, разметка

        super().__init__()

        self.table = QTableWidget(0, 5) # init table
        self.table.setHorizontalHeaderLabels([" ", "Название", "Дата", "Длительность", ""])

        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setColumnHidden(4, True)

        self.table.horizontalHeader().sectionClicked.connect(self._sort_column)

        self.layout = QVBoxLayout()
        self.layout.addWidget(self.table)
        self.setLayout(self.layout)

    def _sort_column(self, clicked_column_index: int):

        if clicked_column_index == 0 or clicked_column_index == 4:
            return

        self.table.setSortingEnabled(True)

    def add_data_row(self, audio_data: dict):

        was_sorting_enabled = self.table.isSortingEnabled()
        if was_sorting_enabled:
            self.table.setSortingEnabled(False)

        row_position = self.table.rowCount()
        self.table.insertRow(row_position)

        play_icon = QTableWidgetItem("|>")
        play_icon.setTextAlignment(Qt.AlignCenter)
        self.table.setItem(row_position, 0, play_icon)

        name_item = QTableWidgetItem(audio_data.get('name', ''))
        self.table.setItem(row_position, 1, name_item)

        date_item = QTableWidgetItem(audio_data.get('date', ''))
        date_item.setTextAlignment(Qt.AlignCenter)
        self.table.setItem(row_position, 2, date_item)

        duration_item = QTableWidgetItem(audio_data.get('duration', '--:--'))
        duration_item.setTextAlignment(Qt.AlignCenter)
        self.table.setItem(row_position, 3, duration_item)

        path_item = QTableWidgetItem(audio_data.get('path', ''))
        path_item.setFlags(path_item.flags() & ~Qt.ItemIsEnabled)
        self.table.setItem(row_position, 4, path_item)

        if was_sorting_enabled:
            self.table.setSortingEnabled(True)

    def change_icon_on_play(self, play_icon: bool, row: int):#смена иконки проигрывателя у ячейки в таблице

        icon = None

        if play_icon:
            icon = QTableWidgetItem("|>")
            icon.setTextAlignment(Qt.AlignCenter)
        else:
            icon = QTableWidgetItem("||")
            icon.setTextAlignment(Qt.AlignCenter)

        self.table.setItem(row, 0, icon)

    def get_cell_data(self, row: int, column: int):#получение информации из ячейки
        print("tapCell(row):", row)
        cell_data = self.table.item(row, column).text()

        if column == 4 and not os.path.exists(cell_data):
            QMessageBox.warning(self,"Ошибка","аудио файл не найден")
            return None

        return cell_data

    def get_row_data(self, row: int) -> dict:
        return {'name': self.table.item(row, 1).text(), 'date': self.table.item(row, 2).text(), 'duration': self.table.item(row, 3).text(), 'path': self.table.item(row, 4).text()}

    def get_row_counter(self):
        return self.table.rowCount()

    def set_widget(self, button):
        self.layout.insertWidget(0, button)

    def set_connect(self, connect_method):
        self.table.cellClicked.connect(connect_method)

    def set_row_count(self, RowCount: int):
        self.table.setRowCount(RowCount)