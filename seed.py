from app.database import SessionLocal
from app.models import Category, Product

db = SessionLocal()

# 1. Категории
categories = [
    {"name": "Программы тренировок", "slug": "trenirovki"},
    {"name": "Планы питания", "slug": "pitanie"},
    {"name": "Гаджеты и трекеры", "slug": "gadzhety"},
]
for c in categories:
    if not db.query(Category).filter(Category.slug == c["slug"]).first():
        db.add(Category(**c))
db.commit()

cats = {c.slug: c.id for c in db.query(Category).all()}

# 2. Товары с нормальными ценами и описаниями
products = [
    # Тренировки
    {"name": "Программа «Стройность за 30 дней»", "description": "Интенсивный курс тренировок для сжигания жира. 4 тренировки в неделю, видеоуроки и чек-листы.", "price": 4900, "stock": 999, "category_id": cats["trenirovki"]},
    {"name": "Программа «Здоровое сердце»", "description": "Умеренные кардионагрузки для укрепления сердечно-сосудистой системы. Подходит для начинающих.", "price": 3500, "stock": 999, "category_id": cats["trenirovki"]},
    
    # Питание
    {"name": "План питания «Средиземноморский»", "description": "Сбалансированное меню на 4 недели для нормализации веса и улучшения пищеварения. 50+ рецептов.", "price": 2900, "stock": 999, "category_id": cats["pitanie"]},
    {"name": "План питания «Низкоуглеводный»", "description": "Меню для контроля уровня сахара и снижения массы тела. Без сложных углеводов.", "price": 3200, "stock": 999, "category_id": cats["pitanie"]},
    
    # Гаджеты (выполняем требование методички)
    {"name": "Умные весы Xiaomi Mi Body", "description": "Измеряют вес, ИМТ, процент жира и воды. Синхронизация со смартфоном по Bluetooth.", "price": 8900, "stock": 15, "category_id": cats["gadzhety"]},
    {"name": "Фитнес-браслет Mi Band 8", "description": "Отслеживание пульса, шагов, качества сна. Автономность до 16 дней.", "price": 18500, "stock": 20, "category_id": cats["gadzhety"]},
]

for p in products:
    if not db.query(Product).filter(Product.name == p["name"]).first():
        db.add(Product(**p))
db.commit()

print(f"База наполнена! Категорий: {db.query(Category).count()}, товаров: {db.query(Product).count()}")
db.close()