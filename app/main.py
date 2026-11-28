from fastapi import FastAPI

app = FastAPI(
    title="Система контроля массы тела и показателей здоровья",
    description="Интернет-магазин товаров и программ для здорового образа жизни с дневником показателей",
    version="0.1.0",
)


@app.get("/")
def root():
    """Корневой эндпоинт — проверка, что сервер работает."""
    return {
        "message": "Health Shop API",
        "docs": "/docs",
        "redoc": "/redoc",
    }


@app.get("/health-check")
def health_check():
    """Технический эндпоинт для проверки живости приложения."""
    return {"status": "ok"}