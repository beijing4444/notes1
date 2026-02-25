import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

engine = create_async_engine('sqlite+aiosqlite:///note.db')
new_session = async_sessionmaker(engine, expire_on_commit=False)

app = FastAPI()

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

@app.get("/notes", tags=["Заметки"])
def read_all_notes():
    return notes

@app.get("/notes/{id}", tags=["Выбор заметок"])
def read_note(id: int):
    for note in notes:
        if note["id"] == id:
            return note
    raise HTTPException(status_code=404, detail="Note not found")

class NewNote(BaseModel):
    title: str
    content: str

@app.post("/notes", tags=["Добавить в заметки"])
def create_note(note: NewNote):
    notes.append(
        {
            "id": len(notes) + 1,
            "title": note.title,
            "content": note.content,
        }
    )
    return {"success": True}

if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)