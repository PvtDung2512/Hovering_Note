from __future__ import annotations

from typing import Dict

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
)

from config import WINDOW_MIN_HEIGHT, WINDOW_MIN_WIDTH
from models.note import Note
from services.note_service import NoteService
from ui.note_window import NoteWindow


class MainWindow(QMainWindow):
    def __init__(self, note_service: NoteService) -> None:
        super().__init__()
        self.note_service = note_service
        self.note_windows: Dict[int, NoteWindow] = {}

        self.setWindowTitle("Smart Notes V2")
        self.setMinimumSize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)

        self._build_ui()
        
        self.refresh_notes()

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(14, 14, 14, 14)
        root.setSpacing(12)

        title = QLabel("Smart Notes")
        title.setObjectName("titleLabel")

        self.context_label = QLabel("Active Context: General")

        actions = QHBoxLayout()
        self.new_btn = QPushButton("New Note")
        self.open_btn = QPushButton("Open Selected")
        self.delete_btn = QPushButton("Delete Selected")
        self.refresh_btn = QPushButton("Refresh")

        self.new_btn.clicked.connect(self.create_note)
        self.open_btn.clicked.connect(self.open_selected_note)
        self.delete_btn.clicked.connect(self.delete_selected_note)
        self.refresh_btn.clicked.connect(self.refresh_notes)

        actions.addWidget(self.new_btn)
        actions.addWidget(self.open_btn)
        actions.addWidget(self.delete_btn)
        actions.addWidget(self.refresh_btn)

        self.notes_list = QListWidget()
        self.notes_list.setFocusPolicy(Qt.NoFocus)
        self.notes_list.itemDoubleClicked.connect(self._open_note_from_item)

        root.addWidget(title)
        root.addWidget(self.context_label)
        root.addLayout(actions)
        root.addWidget(self.notes_list, 1)

    def _apply_style(self) -> None:
        self.setStyleSheet(
            """
            QMainWindow, QWidget {
                background-color: #17181b;
                color: #f4f4f4;
                font-size: 13px;
            }
            QLabel#titleLabel {
                font-size: 24px;
                font-weight: 700;
                color: #ffffff;
                padding-bottom: 4px;
            }
            QListWidget {
                background-color: #202329;
                border: 1px solid #343942;
                border-radius: 10px;
                padding: 6px;
            }
            QListWidget::item {
                padding: 10px;
                border-radius: 8px;
            }
            QListWidget::item:selected {
                background-color: #313844;
            }
            QPushButton {
                background-color: #343942;
                border: 1px solid #4b5260;
                border-radius: 8px;
                padding: 8px 12px;
            }
            QPushButton:hover {
                background-color: #404754;
            }
            QTextEdit {
                font-size: 13px;
            }
            """
        )

    def refresh_notes(self) -> None:
        self.notes_list.clear()
        notes = self.note_service.list_notes()

        for note in notes:
            preview = note.content.strip().replace("\n", " ")
            if len(preview) > 60:
                preview = preview[:60] + "..."
            label = f"[#{note.id}] {note.title}  |  {note.app_context}"
            if preview:
                label += f"\n{preview}"

            item = QListWidgetItem(label)
            item.setData(Qt.UserRole, note.id)
            self.notes_list.addItem(item)

    def create_note(self) -> None:
        note = self.note_service.create_note("General")
        self.refresh_notes()
        self.open_note(note)

    def open_selected_note(self) -> None:
        item = self.notes_list.currentItem()
        if item is None:
            QMessageBox.information(self, "No Selection", "Please select a note first.")
            return
        self._open_note_from_item(item)

    def _open_note_from_item(self, item: QListWidgetItem) -> None:
        note_id = item.data(Qt.UserRole)
        note = self.note_service.get_note(note_id)
        if note is None:
            QMessageBox.warning(self, "Missing Note", "This note no longer exists.")
            self.refresh_notes()
            return
        self.open_note(note)

    def open_note(self, note: Note) -> None:
        if note.id is None:
            return

        existing = self.note_windows.get(note.id)
        if existing is not None:
            existing.show()
            existing.raise_()
            existing.activateWindow()
            return

        window = NoteWindow(note, self.note_service)
        window.note_saved.connect(self.on_note_saved)
        window.note_deleted.connect(self.on_note_deleted)
        window.destroyed.connect(lambda *_: self.note_windows.pop(note.id, None))

        self.note_windows[note.id] = window
        window.show()

    def on_note_saved(self, note_id: int) -> None:
        self.refresh_notes()

    def on_note_deleted(self, note_id: int) -> None:
        self.note_windows.pop(note_id, None)
        self.refresh_notes()

    def delete_selected_note(self) -> None:
        item = self.notes_list.currentItem()
        if item is None:
            QMessageBox.information(self, "No Selection", "Please select a note first.")
            return

        note_id = item.data(Qt.UserRole)
        result = QMessageBox.question(
            self,
            "Delete Note",
            f"Delete note #{note_id}?",
        )
        if result == QMessageBox.Yes:
            self.note_service.delete_note(note_id)
            existing = self.note_windows.pop(note_id, None)
            if existing is not None:
                existing.close()
            self.refresh_notes()