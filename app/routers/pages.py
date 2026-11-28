from fastapi import APIRouter, Depends, Form, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import CartItem, Category, HealthRecord, Order, Product, User
from app.security import create_access_token, hash_password, verify_password

router = APIRouter(tags=["Страницы"])

templates = Jinja2Templates(directory="app/templates")


def _get_user_from_cookie(request: Request, db: Session):
    token = request.cookies.get("access_token")
    if not token:
        return None
    from app.security import decode_access_token

    payload = decode_access_token(token)
    if not payload:
        return None
    return db.query(User).filter(User.email == payload.get("sub")).first()


@router.get("/", response_class=HTMLResponse)
def page_index(request: Request, db: Session = Depends(get_db)):
    # Получаем пользователя из куки
    user = _get_user_from_cookie(request, db)
    last_record = None
    if user:
        # Ищем его последнюю запись
        last_record = (
            db.query(HealthRecord)
            .filter(HealthRecord.user_id == user.id)
            .order_by(HealthRecord.date.desc())
            .first()
        )

    return templates.TemplateResponse(
        "index.html", {"request": request, "user": user, "last_record": last_record}
    )


@router.post("/add-health")
def page_add_health(
    request: Request,
    weight: float = Form(...),
    height: float = Form(...),
    blood_pressure: str = Form(None),
    steps: int = Form(0),
    db: Session = Depends(get_db),
):
    user = _get_user_from_cookie(request, db)
    if not user:
        return RedirectResponse(url="/login-page", status_code=303)

    # Считаем ИМТ (вес / рост в квадрате)
    height_m = height / 100.0
    bmi = round(weight / (height_m * height_m), 2)

    from datetime import date

    record = HealthRecord(
        user_id=user.id,
        date=date.today(),
        weight=weight,
        height=height,
        bmi=bmi,
        blood_pressure=blood_pressure,
        steps=steps,
    )
    db.add(record)
    db.commit()

    return RedirectResponse(url="/", status_code=303)


@router.get("/catalog", response_class=HTMLResponse)
def page_catalog(
    request: Request,
    db: Session = Depends(get_db),
    page: int = 1,
    size: int = 9,
    search: str = "",
    min_price: float = None,
    max_price: float = None,
):
    query = db.query(Product)
    if search:
        query = query.filter(Product.name.ilike(f"%{search}%"))
    if min_price is not None:
        query = query.filter(Product.price >= min_price)
    if max_price is not None:
        query = query.filter(Product.price <= max_price)

    products = query.offset((page - 1) * size).limit(size).all()
    return templates.TemplateResponse(
        "catalog.html",
        {
            "request": request,
            "products": products,
            "page": page,
            "size": size,
            "search": search,
            "min_price": min_price,
            "max_price": max_price,
        },
    )


@router.get("/product/{product_id}", response_class=HTMLResponse)
def page_product(product_id: int, request: Request, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        return HTMLResponse("<h1>Товар не найден</h1>", status_code=404)
    return templates.TemplateResponse(
        "product.html", {"request": request, "product": product}
    )


@router.get("/login-page", response_class=HTMLResponse)
def page_login_get(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@router.post("/login-page")
def page_login_post(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(password, user.hashed_password):
        return templates.TemplateResponse(
            "login.html",
            {"request": request, "error": "Неверный email или пароль"},
            status_code=400,
        )
    token = create_access_token({"sub": user.email, "role": user.role})
    response = RedirectResponse(url="/profile", status_code=303)
    response.set_cookie("access_token", token, httponly=True, max_age=3600)
    return response


@router.get("/register-page", response_class=HTMLResponse)
def page_register_get(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})


@router.post("/register-page")
def page_register_post(
    request: Request,
    full_name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    if db.query(User).filter(User.email == email).first():
        return templates.TemplateResponse(
            "register.html",
            {"request": request, "error": "Пользователь с таким email уже существует"},
            status_code=400,
        )
    user = User(
        email=email,
        hashed_password=hash_password(password),
        full_name=full_name,
        role="buyer",
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token({"sub": user.email, "role": user.role})
    response = RedirectResponse(url="/profile", status_code=303)
    response.set_cookie("access_token", token, httponly=True, max_age=3600)
    return response


@router.get("/profile", response_class=HTMLResponse)
def page_profile(request: Request, db: Session = Depends(get_db)):
    user = _get_user_from_cookie(request, db)
    if not user:
        return RedirectResponse(url="/login-page", status_code=303)

    orders = (
        db.query(Order)
        .filter(Order.user_id == user.id)
        .order_by(Order.created_at.desc())
        .all()
    )
    records = (
        db.query(HealthRecord)
        .filter(HealthRecord.user_id == user.id)
        .order_by(HealthRecord.date.desc())
        .all()
    )

    # Преобразуем данные для графика (чтобы не было ошибки Decimal)
    chart_data = [{"date": str(r.date), "weight": float(r.weight)} for r in records]
    chart_data.reverse()  # переворачиваем, чтобы график шел слева направо

    return templates.TemplateResponse(
        "profile.html",
        {
            "request": request,
            "user": user,
            "orders": orders,
            "records": records,
            "chart_data": chart_data,  # <-- передаем подготовленные данные
        },
    )


@router.get("/logout")
def page_logout():
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie("access_token")
    return response
