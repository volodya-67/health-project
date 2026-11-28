from app.database import SessionLocal
from app.models import User
from app.security import hash_password

db = SessionLocal()
email = "admin@shop.kz"

# Удаляем старого, если он был
old = db.query(User).filter(User.email == email).first()
if old:
    db.delete(old)
    db.commit()

# Создаем нового
user = User(
    email=email,
    hashed_password=hash_password("admin123"),
    full_name="Администратор",
    role="admin"
)
db.add(user)
db.commit()
print("✅ Админ успешно создан!")
print("Логин: admin@shop.kz")
print("Пароль: admin123")
db.close()