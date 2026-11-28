"""
Зависимости FastAPI для проверки прав.

⚠️ ВРЕМЕННАЯ ЗАГЛУШКА: на Шаге 10 будет заменено на реальную проверку JWT.
Пока get_current_admin пропускает всех — это позволяет тестировать CRUD
до реализации аутентификации.
"""
from fastapi import Depends, HTTPException, status


def get_current_admin():
    """TODO: Шаг 10 — заменить на проверку JWT и роли admin."""
    # Временно: разрешаем всё
    return {"role": "admin", "email": "stub@example.com"}