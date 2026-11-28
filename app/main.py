from fastapi import FastAPI

from app.database import Base, engine
from app import models  # noqa: F401
from app.routers import auth, cart, categories, health, orders, products

app = FastAPI(
    title="Система контроля массы тела и показателей здоровья",
    description="Интернет-магазин товаров и программ для здорового образа жизни с дневником показателей",
    version="0.1.0",
)

Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(categories.router)
app.include_router(products.router)
app.include_router(cart.router)
app.include_router(orders.router)
app.include_router(health.router)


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