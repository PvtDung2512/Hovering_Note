from __future__ import annotations
from integrations.gemini_client import GeminiClient
from PySide6.QtCore import QTimer, Signal
from PySide6.QtWidgets import QSplitter
from PySide6.QtGui import QTextOption
from PySide6.QtWidgets import QToolButton, QMenu
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QTextEdit,
    QPushButton,
    QMessageBox,
)

from config import AUTO_SAVE_DELAY_MS
from models.note import Note
from services.note_service import NoteService


class NoteWindow(QWidget):
    note_saved = Signal(int)
    note_deleted = Signal(int)

    def __init__(self, note: Note, note_service: NoteService) -> None:
        super().__init__()
        self.note = note
        self.note_service = note_service

        self.setWindowTitle(f"Note #{self.note.id}")
        self.setGeometry(self.note.x, self.note.y, self.note.width, self.note.height)
        self.setWindowFlag(self.windowFlags() | self.windowFlags().WindowStaysOnTopHint, self.note.is_overlay)

        self.save_timer = QTimer(self)
        self.save_timer.setSingleShot(True)
        self.save_timer.timeout.connect(self.save_note)
        self.ai = GeminiClient()
        self._build_ui()
        self._load_note()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(8)

        header = QHBoxLayout()
        self.ai_btn = QToolButton()
        self.ai_btn.setText("✨ AI")
        self.ai_btn.setPopupMode(QToolButton.InstantPopup)

        menu = QMenu(self)
        menu.addAction("Summarize", self.run_ai_summary)
        menu.addAction("Extract Tasks", self.run_ai_tasks)
        menu.addAction("Rewrite Clean", self.run_ai_rewrite)

        self.ai_btn.setMenu(menu)

        self.ai_btn.setMenu(menu)
        

        header.addWidget(self.ai_btn)

        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Note title...")
        self.title_input.textChanged.connect(self.schedule_save)

        self.overlay_btn = QPushButton("Overlay: ON" if self.note.is_overlay else "Overlay: OFF")
        self.overlay_btn.clicked.connect(self.toggle_overlay)

        header.addWidget(self.title_input, 1)
        header.addWidget(self.overlay_btn)

        self.context_label = QLabel(f"Context: {self.note.app_context}")

        # self.editor = QTextEdit()
        # self.editor.setPlaceholderText("Write your note here...")
        # self.editor.setWordWrapMode(QTextOption.WrapAtWordBoundaryOrAnywhere)
        # self.editor.textChanged.connect(self.schedule_save)

        footer = QHBoxLayout()
        self.status_label = QLabel("Ready")
        self.delete_btn = QPushButton("Delete")
        self.delete_btn.clicked.connect(self.delete_note)

        footer.addWidget(self.status_label, 1)
        footer.addWidget(self.delete_btn)

        root.addLayout(header)
        root.addWidget(self.context_label)
        splitter = QSplitter(self)

# NOTE EDITOR
        self.editor = QTextEdit(self)
        self.editor.setPlaceholderText("Write your note here...")
        self.editor.textChanged.connect(self.schedule_save)

        # AI OUTPUT BOX
        self.ai_output = QTextEdit(self)
        self.ai_output.setReadOnly(True)
        self.ai_output.setPlaceholderText("AI response will appear here...")

        splitter.addWidget(self.editor)
        splitter.addWidget(self.ai_output)

        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 2)

        root.addWidget(splitter, 1)

    
    def _load_note(self) -> None:
        self.title_input.setText(self.note.title)
        self.editor.setPlainText(self.note.content)

    def schedule_save(self) -> None:
        self.status_label.setText("Saving...")
        self.save_timer.start(AUTO_SAVE_DELAY_MS)

    def save_note(self) -> None:
        self.note.title = self.title_input.text().strip() or "Untitled Note"
        self.note.content = self.editor.toPlainText()
        self.note.x = self.x()
        self.note.y = self.y()
        self.note.width = self.width()
        self.note.height = self.height()

        self.note_service.save_note(self.note)
        self.status_label.setText("Saved")
        if self.note.id is not None:
            self.note_saved.emit(self.note.id)

    def toggle_overlay(self) -> None:
        self.note.is_overlay = not self.note.is_overlay
        self.setWindowFlag(self.windowFlags().WindowStaysOnTopHint, self.note.is_overlay)
        self.overlay_btn.setText("Overlay: ON" if self.note.is_overlay else "Overlay: OFF")
        self.show()
        self.schedule_save()

    def moveEvent(self, event) -> None:
        super().moveEvent(event)
        self.schedule_save()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self.schedule_save()

    def closeEvent(self, event) -> None:
        self.save_note()
        super().closeEvent(event)

    def delete_note(self) -> None:
        if self.note.id is None:
            self.close()
            return

        result = QMessageBox.question(
            self,
            "Delete Note",
            "Are you sure you want to delete this note?",
        )
        if result == QMessageBox.Yes:
            note_id = self.note.id
            self.note_service.delete_note(note_id)
            self.note_deleted.emit(note_id)
            self.close()

    def on_ai_result(self, result):
        self.ai_output.setPlainText(result)

        self.status_label.setText("AI done")
        self.ai_btn.setEnabled(True)

    def run_ai_summary(self):
        text = self.editor.toPlainText().strip()

        if not text:
            self.status_label.setText("Nothing to summarize")
            return

        self.status_label.setText("AI thinking...")

        try:
            result = self.ai.summarize(text)
            self.ai_output.setPlainText(result)
            self.status_label.setText("AI done")
        except Exception as e:
            self.status_label.setText("AI error")
            print(e)
    
    def run_ai_tasks(self):
        text = self.editor.toPlainText().strip()

        if not text:
            self.status_label.setText("Nothing to analyze")
            return

        self.status_label.setText("AI thinking...")

        try:
            result = self.ai.extract_tasks(text)
            self.ai_output.setPlainText(result)
            self.status_label.setText("AI done")
        except Exception as e:
            self.status_label.setText("AI error")
            print(e)


    def run_ai_rewrite(self):
        text = self.editor.toPlainText().strip()

        if not text:
            self.status_label.setText("Nothing to rewrite")
            return

        self.status_label.setText("AI thinking...")

        try:
            result = self.ai.rewrite_clean(text)
            self.ai_output.setPlainText(result)
            self.status_label.setText("AI done")
        except Exception as e:
            self.status_label.setText("AI error")
            print(e)


    def run_ai_rewrite(self):
        text = self.editor.toPlainText().strip()

        if not text:
            self.status_label.setText("Nothing to rewrite")
            return

        self.status_label.setText("AI thinking...")

        try:
            result = self.ai.rewrite_clean(text)
            self.ai_output.setPlainText(result)
            self.status_label.setText("AI done")
        except Exception as e:
            self.status_label.setText("AI error")
            print(e)