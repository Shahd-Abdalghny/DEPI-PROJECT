import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import API_PREFIX, FRONTEND_ORIGINS
from app.database.connection import get_connection
from app.database.models import create_tables
from app.routes import analytics, auth, chat, health, products

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


@asynccontextmanager
async def lifespan(app):
    # Runs once when the server starts. Makes sure all tables exist.
    connection = get_connection()
    try:
        create_tables(connection)
    finally:
        connection.close()
    yield


app = FastAPI(title="SouqSmart API", version="1.0.0", lifespan=lifespan)

# Lets the React app (running on another port) call this API from the browser.
app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix=API_PREFIX)
app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(products.router, prefix=API_PREFIX)
app.include_router(chat.router, prefix=API_PREFIX)
app.include_router(analytics.router, prefix=API_PREFIX)
