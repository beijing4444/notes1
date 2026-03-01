import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from starlette.responses import FileResponse
from typing import List
import json
import os

engine = create_async_engine('sqlite+aiosqlite:///notes.db')
new_session = async_sessionmaker(engine, expire_on_commit=False)

app = FastAPI()

name = "notes.json"

class Note:
    def __init__(self, title, content):
        self.title = title
        self.content = content

def read_js():
    if os.path.exists(name):
        return []

    with open(name, "r", encoding="utf-8") as f:
        try:
            return json.loads(f.read())
        except json.decoder.JSONDecodeError:
            return []

def write_js(notes: List[dict]):
    with open(name, "w", encoding="utf-8") as f:
        json.dump(notes, f, ensure_ascii=False, indent=4)




@app.get("/")
async def main():
    return FileResponse("index.html")

@app.get("/allnotes")
async def main():
    return FileResponse("index.html")


async def get_session():
    async with new_session() as session:
        yield session

class Base(DeclarativeBase):
    pass

class NoteModel(Base):
    __tablename__ = "notes"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    content: Mapped[str]

@app.post("/setup_database")
async def setup_database():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    return {"message": "Database setup successful"}


# @app.post("/notes")
# def create_note(notes: Notes):
#     notes = read_js()


notes = [
    {
        "id": 1,
        "title": "Азбука",
        "content": "Развивающий",
    },
    {
        "id": 2,
        "title": "AAA",
        "content": "123",
    }
]



@app.get(
    "/notes",
    tags=["Заметки"],
    summary="Список заметок",
    description="Название книг и их описание",

)
def read_notes():
    return notes

@app.get(
    "/notes/{id}",
    tags=["Выбор заметок"],
    summary="Напишите 'id' вашей книге",
)
def read_notes(id: int):
    for note in notes:
        if note["id"] == id:
            return note
    raise HTTPException(status_code=404, detail="note not found")

class Newnote(BaseModel):
    title: str
    content: str


@app.post(
    "/notes",
    tags=["Добавить в заметки"],
)
def create_note(note: Newnote):
    notes.append(
        {
            "id": len(notes) + 1,
            "title": note.title,
            "content": note.content,
        }
    )
    return {"success": True}


if __name__ == "__main__":
    uvicorn.run("main:app",reload=True)