"""FastAPI ToDo app using SQLite for simple CRUD operations."""

from typing import Generator, List, Optional

from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import Boolean, Column, Integer, String, create_engine
from sqlalchemy.exc import NoResultFound
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Session, sessionmaker

# Database setup
DATABASE_URL = "sqlite:///./todos.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# ORM model for Todo items
class Todo(Base):
    __tablename__ = "todos"

    todo_id: int = Column(Integer, primary_key=True, index=True)
    content: str = Column(String, nullable=False)
    completed: bool = Column(Boolean, default=False, nullable=False)


# Pydantic schemas for request/response models
class TodoBase(BaseModel):
    content: str = Field(..., min_length=1, max_length=255, description="Todo description")
    completed: Optional[bool] = Field(False, description="Completion status")


class TodoCreate(TodoBase):
    pass


class TodoUpdate(BaseModel):
    content: Optional[str] = Field(None, min_length=1, max_length=255, description="Updated description")
    completed: Optional[bool] = Field(None, description="Updated completion status")


class TodoRead(TodoBase):
    todo_id: int

    class Config:
        orm_mode = True


# FastAPI instance
app = FastAPI(title="FastAPI ToDo", description="Simple ToDo CRUD API with SQLite", version="1.0.0")


def init_db() -> None:
    """Create database tables."""
    Base.metadata.create_all(bind=engine)


def get_db() -> Generator[Session, None, None]:
    """Yield database session and ensure close."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.on_event("startup")
def on_startup() -> None:
    """Ensure DB is initialized on startup."""
    init_db()


@app.get("/", summary="Welcome message")
def read_root() -> dict:
    """Root route with a friendly greeting."""
    return {"message": "Welcome to the FastAPI ToDo app!"}


@app.get("/todos", response_model=List[TodoRead], summary="List all todos")
def read_todos(db: Session = Depends(get_db)) -> List[Todo]:
    """Retrieve all todo items."""
    return db.query(Todo).all()


@app.get("/todos/{todo_id}", response_model=TodoRead, summary="Get todo by ID")
def read_todo(todo_id: int, db: Session = Depends(get_db)) -> Todo:
    """Retrieve a single todo by ID."""
    todo = db.query(Todo).filter(Todo.todo_id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    return todo


@app.post("/todos", response_model=TodoRead, status_code=status.HTTP_201_CREATED, summary="Create a todo")
def create_todo(todo_in: TodoCreate, db: Session = Depends(get_db)) -> Todo:
    """Create a new todo item."""
    todo = Todo(content=todo_in.content, completed=todo_in.completed or False)
    db.add(todo)
    db.commit()
    db.refresh(todo)
    return todo


@app.put("/todos/{todo_id}", response_model=TodoRead, summary="Update a todo")
def update_todo(todo_id: int, todo_in: TodoUpdate, db: Session = Depends(get_db)) -> Todo:
    """Update an existing todo item."""
    todo = db.query(Todo).filter(Todo.todo_id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")

    if todo_in.content is not None:
        todo.content = todo_in.content
    if todo_in.completed is not None:
        todo.completed = todo_in.completed

    db.commit()
    db.refresh(todo)
    return todo


@app.delete("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a todo")
def delete_todo(todo_id: int, db: Session = Depends(get_db)) -> None:
    """Delete a todo item."""
    try:
        todo = db.query(Todo).filter(Todo.todo_id == todo_id).one()
    except NoResultFound:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")

    db.delete(todo)
    db.commit()
    return None
