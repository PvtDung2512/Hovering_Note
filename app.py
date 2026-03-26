import sys

from PySide6.QtWidgets import QApplication

from config import APP_NAME, APP_ORG
from db.schema import init_db
from services.note_service import NoteService
from ui.main_window import MainWindow
from ui.theme import get_light_theme   # 👈 add this

from PySide6.QtWidgets import QApplication
import sys


def build_app() -> QApplication:
    app = QApplication.instance()  # 👈 IMPORTANT

    if app is None:
        app = QApplication(sys.argv)

    return app


def run() -> int:
    init_db()
    qt_app = build_app()


    qt_app.setStyleSheet(get_light_theme())
    qt_app = build_app()
    note_service = NoteService()
    window = MainWindow(note_service)
    window.show()

    return qt_app.exec()