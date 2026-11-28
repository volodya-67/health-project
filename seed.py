"""Скрипт наполнения БД программами и планами."""
from app.database import SessionLocal
from app.models import Category, Product

db = SessionLocal()

# Категории (только про здоровье)
categories_data = [
    {"name": "Программы тренировок", "slug": "trenirovki"},
    {"name": "Планы питания", "slug": "pitanie"},
    {"name": "Челленджи", "slug": "chellendzhi"},
]

for c in categories_data:
    if not db.query(Category).filter(Category.slug == c["slug"]).first():
        db.add(Category(**c))
db.commit()

cats = {c.slug: c.id for c in db.query(Category).all()}

products_data = [
    {"name": "Программа «Стройность за 30 дней»", "description": "Комплекс кардио и силовых тренировок для снижения веса", "price": 0, "stock": 999, "category_id": cats["trenirovki"]},
    {"name": "Программа «Здоровое сердце»", "description": "Умеренные кардионагрузки для укрепления сердечно-сосудистой системы", "price": 0, "stock": 999, "category_id": cats["trenirovki"]},
    {"name": "План питания «Средиземноморский»", "description": "Сбалансированное меню на 4 недели для нормализации веса", "price": 0, "stock": 999, "category_id": cats["pitanie"]},
    {"name": "План питания «Низкоуглеводный»", "description": "Меню для контроля уровня сахара и снижения массы тела", "price": 0, "stock": 999, "category_id": cats["pitanie"]},
    {"name": "Челлендж «10 000 шагов»", "description": "Ежедневная ходьба для поддержания активности", "price": 0, "stock": 999, "category_id": cats["chellendzhi"]},
]

for p in products_data:
    if not db.query(Product).filter(Product.name == p["name"]).first():
        db.add(Product(**p))
db.commit()

print(f"Готово. Категорий: {db.query(Category).count()}, программ: {db.query(Product).count()}")
db.close()