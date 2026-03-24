from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from .database import SessionLocal, engine, Base
from . import models, crud

Base.metadata.create_all(bind=engine)

app = FastAPI()

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def home():
    return {
        "message": "Use /get/{id}, /post, /put/{id}"
    }

@app.get("/get/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    return crud.get_user(db, user_id)

@app.post("/post")
def create_user(user: dict, db: Session = Depends(get_db)):
    return crud.create_user(db, user)

@app.put("/put/{user_id}")
def update_user(user_id: int, user: dict, db: Session = Depends(get_db)):
    return crud.update_user(db, user_id, user)