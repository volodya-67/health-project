from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.database import Base, engine
from app import models  # noqa: F401
from app.routers import auth, cart, categories, health, orders, pages, products

app = FastAPI(
    title="Система контроля массы тела и показателей здоровья",
    description="Интернет-магазин товаров и программ для здорового образа жизни с дневником показателей",
    version="0.1.0",
)

Base.metadata.create_all(bind=engine)

app.mount("/static", StaticFiles(directory="app/static"), name="static")

# HTML-страницы
app.include_router(pages.router)

# API
app.include_router(auth.router)
app.include_router(categories.router)
app.include_router(products.router)
app.include_router(cart.router)
app.include_router(orders.router)
app.include_router(health.router)