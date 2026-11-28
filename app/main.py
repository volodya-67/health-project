from fastapi import FastAPI

from app.database import Base, engine
from app import models  # noqa: F401 — важно: импорт регистрирует модели в Base

app = FastAPI(
    title="Система контроля массы тела и показателей здоровья",
    description="Интернет-магазин товаров и программ для здорового образа жизни с дневником показателей",
    version="0.1.0",
)

# Создаём таблицы при старте приложения
Base.metadata.create_all(bind=engine)


@app.get("/")
def root():
    return {
        "message": "Health Shop API",
        "docs": "/docs",
        "redoc": "/redoc",
    }


@app.get("/health-check")
def health_check():
    return {"status": "ok"}