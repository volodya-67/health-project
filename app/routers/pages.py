from datetime import datetime
from fastapi import APIRouter, Depends, Form, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import HealthRecord, User
from app.security import create_access_token, hash_password, verify_password, decode_access_token

router = APIRouter(tags=["Страницы"])
templates = Jinja2Templates(directory="app/templates")

def _get_user_from_cookie(request: Request, db: Session):
    token = request.cookies.get("access_token")
    if not token: return None
    payload = decode_access_token(token)
    if not payload: return None
    return db.query(User).filter(User.email == payload.get("sub")).first()

@router.get("/", response_class=HTMLResponse)
def page_index(request: Request, db: Session = Depends(get_db)):
    user = _get_user_from_cookie(request, db)
    if not user: return RedirectResponse(url="/login-page", status_code=status.HTTP_303_SEE_OTHER)
    last_record = db.query(HealthRecord).filter(HealthRecord.user_id == user.id).order_by(HealthRecord.date.desc()).first()
    return templates.TemplateResponse("index.html", {"request": request, "user": user, "last_record": last_record})

@router.post("/add-health")
def page_add_health(
    request: Request, weight: float = Form(...), height: float = Form(...),
    blood_pressure: str = Form(None), steps: int = Form(0), water_ml: int = Form(0),
    db: Session = Depends(get_db)
):
    user = _get_user_from_cookie(request, db)
    if not user: return RedirectResponse(url="/login-page", status_code=status.HTTP_303_SEE_OTHER)
    height_m = height / 100.0
    bmi = round(weight / (height_m * height_m), 2)
    record = HealthRecord(
        user_id=user.id, date=datetime.now().strftime("%Y-%m-%d %H:%M"), 
        weight=weight, height=height, bmi=bmi, blood_pressure=blood_pressure, 
        steps=steps, water_ml=water_ml
    )
    db.add(record)
    db.commit()
    return RedirectResponse(url="/profile", status_code=status.HTTP_303_SEE_OTHER)

@router.get("/delete-health/{record_id}")
def page_delete_health(record_id: int, request: Request, db: Session = Depends(get_db)):
    user = _get_user_from_cookie(request, db)
    if user:
        record = db.query(HealthRecord).filter(HealthRecord.id == record_id, HealthRecord.user_id == user.id).first()
        if record:
            db.delete(record)
            db.commit()
    return RedirectResponse(url="/profile", status_code=status.HTTP_303_SEE_OTHER)

@router.post("/set-goal")
def set_goal(request: Request, target_weight: float = Form(...), db: Session = Depends(get_db)):
    user = _get_user_from_cookie(request, db)
    if user:
        user.target_weight = target_weight
        db.commit()
    return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)

@router.get("/profile", response_class=HTMLResponse)
def page_profile(request: Request, db: Session = Depends(get_db)):
    user = _get_user_from_cookie(request, db)
    if not user: return RedirectResponse(url="/login-page", status_code=status.HTTP_303_SEE_OTHER)
    records = db.query(HealthRecord).filter(HealthRecord.user_id == user.id).order_by(HealthRecord.date.asc()).all()
    chart_data = [{"date": str(r.date), "weight": float(r.weight)} for r in records]
    bmr = 0
    if records:
        last = records[-1]
        bmr = int((10 * float(last.weight) + 6.25 * float(last.height) - 5 * 25 + 5) * 1.2)
    return templates.TemplateResponse("profile.html", {
        "request": request, "user": user, "records": list(reversed(records)), "chart_data": chart_data, "bmr": bmr
    })

@router.get("/login-page", response_class=HTMLResponse)
def page_login_get(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@router.post("/login-page")
def page_login_post(request: Request, email: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(password, user.hashed_password):
        return templates.TemplateResponse("login.html", {"request": request, "error": "Неверный email или пароль"}, status_code=400)
    token = create_access_token({"sub": user.email, "role": user.role})
    response = RedirectResponse(url="/profile", status_code=status.HTTP_303_SEE_OTHER)
    response.set_cookie("access_token", token, httponly=True, max_age=3600)
    return response

@router.get("/register-page", response_class=HTMLResponse)
def page_register_get(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})

@router.post("/register-page")
def page_register_post(request: Request, full_name: str = Form(...), email: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == email).first():
        return templates.TemplateResponse("register.html", {"request": request, "error": "Email уже существует"}, status_code=400)
    user = User(email=email, hashed_password=hash_password(password), full_name=full_name, role="buyer")
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token({"sub": user.email, "role": user.role})
    response = RedirectResponse(url="/profile", status_code=status.HTTP_303_SEE_OTHER)
    response.set_cookie("access_token", token, httponly=True, max_age=3600)
    return response

@router.get("/logout")
def page_logout():
    response = RedirectResponse(url="/login-page", status_code=status.HTTP_303_SEE_OTHER)
    response.delete_cookie("access_token")
    return response