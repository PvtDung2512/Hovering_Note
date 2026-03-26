from typing import List, Optional

from config import DEFAULT_NOTE_HEIGHT, DEFAULT_NOTE_WIDTH
from db.notes_repo import NotesRepository
from models.note import Note


class NoteService:
    def __init__(self) -> None:
        self.repo = NotesRepository()

    def create_note(self, app_context: str = "General") -> Note:
        note = Note(
            id=None,
            title="Untitled Note",
            content="",
            x=220,
            y=220,
            width=DEFAULT_NOTE_WIDTH,
            height=DEFAULT_NOTE_HEIGHT,
            app_context=app_context,
            is_overlay=True,
        )
        note_id = self.repo.create_note(note)
        created = self.repo.get_note(note_id)
        if created is None:
            raise RuntimeError("Failed to load newly created note")
        return created

    def save_note(self, note: Note) -> None:
        self.repo.update_note(note)

    def delete_note(self, note_id: int) -> None:
        self.repo.delete_note(note_id)

    def get_note(self, note_id: int) -> Optional[Note]:
        return self.repo.get_note(note_id)

    def list_notes(self) -> List[Note]:
        return self.repo.list_notes()