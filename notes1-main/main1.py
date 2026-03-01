import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


app = FastAPI()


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


@app.delete("/notes/{note_id}")
async def delete_note(note_id: int):
    if note_id not in notes:
        return {"error": "Item not found"}
    del notes[note_id]
    return {"message": "Note deleted successfully"}


if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)