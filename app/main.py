from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.routes import auth, subscriptions, posts
from app.db.mongo import mongodb

@asynccontextmanager
async def lifespan(app: FastAPI):
    mongodb.connect()
    yield
    mongodb.disconnect()

app = FastAPI(title="Privacy Scraper API", version="0.1.0", lifespan=lifespan)

app.include_router(auth.router)
app.include_router(subscriptions.router)
app.include_router(posts.router)

@app.get("/status")
async def health():
    return {"status": "ok"}