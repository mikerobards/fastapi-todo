from fastapi import FastAPI

app = FastAPI()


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