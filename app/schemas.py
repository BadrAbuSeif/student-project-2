from typing import Optional
from pydantic import BaseModel


class PostUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    image: Optional[str] = None
    file: Optional[str] = None


class PostResponse(BaseModel):
    id: str
    title: str
    content: str
    image: Optional[str] = None
    file: Optional[str] = None