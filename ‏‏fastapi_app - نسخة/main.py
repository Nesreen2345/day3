from fastapi import Depends, FastAPI, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from cors import setup_cors
from db import Base, engine, get_db
from models import TestItem

Base.metadata.create_all(bind=engine)

app = FastAPI(title="FastAPI + PostgreSQL Test")
setup_cors(app)


class ItemCreate(BaseModel):
    name: str


class ItemOut(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


@app.post("/items", response_model=ItemOut, status_code=status.HTTP_201_CREATED)
def create_item(payload: ItemCreate, db: Session = Depends(get_db)):
    item = TestItem(name=payload.name)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@app.get("/items", response_model=list[ItemOut])
def list_items(db: Session = Depends(get_db)):
    return db.query(TestItem).all()