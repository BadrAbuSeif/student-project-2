import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app import routes

os.makedirs("uploads", exist_ok=True)

app = FastAPI(title="Posts API", version="0.1.0")
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
app.include_router(routes.router)