from pydantic import BaseModel


class Fortune(BaseModel):
    fortune: str
    file: str
    index: int
    length: int
    language: str
    text_hash: str
