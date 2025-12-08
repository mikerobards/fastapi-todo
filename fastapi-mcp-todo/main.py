from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

fake_bd = []

class Item(BaseModel):
    name: str
    price: float
    in_stock: bool = True

@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.get("/weather")
async def get_weather():
    return {
        "location": "Atlanta",
        "weather": "Sunny",
        "temperature": 22,
        "description": "Sunny all day"
     }

@app.get("/items")
async def get_items():
    return fake_bd

@app.post("/items")
async def create_item(item: Item):
    fake_bd.append(item)
    return {"message": "Item created successfully", "item": item}