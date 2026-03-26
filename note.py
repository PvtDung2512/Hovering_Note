from dataclasses import dataclass
from typing import Optional


@dataclass
class Note:
    id: Optional[int]
    title: str
    content: str
    x: int
    y: int
    width: int
    height: int
    app_context: str
    is_overlay: bool = True