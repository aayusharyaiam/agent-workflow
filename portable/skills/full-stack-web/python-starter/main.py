from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()


class Health(BaseModel):
    status: str


@app.get("/health", response_model=Health)
async def get_health() -> Health:
    return Health(status="ok")
