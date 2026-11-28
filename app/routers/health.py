from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import HealthRecord, User
from app.schemas import HealthRecordCreate, HealthRecordUpdate, HealthRecordRead

router = APIRouter(prefix="/health", tags=["Дневник здоровья"])


def _calc_bmi(weight: Decimal, height_cm: Decimal) -> Decimal:
    height_m = height_cm / Decimal("100")
    return (weight / (height_m * height_m)).quantize(Decimal("0.01"))


@router.get("/", response_model=list[HealthRecordRead])
def list_records(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Все записи дневника текущего пользователя."""
    return (
        db.query(HealthRecord)
        .filter(HealthRecord.user_id == current_user.id)
        .order_by(HealthRecord.date.desc())
        .all()
    )


@router.post("/", response_model=HealthRecordRead, status_code=status.HTTP_201_CREATED)
def create_record(
    payload: HealthRecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Добавить запись (ИМТ рассчитывается автоматически)."""
    record = HealthRecord(
        user_id=current_user.id,
        date=payload.date,
        weight=payload.weight,
        height=payload.height,
        bmi=_calc_bmi(payload.weight, payload.height),
        blood_pressure=payload.blood_pressure,
        steps=payload.steps,
        notes=payload.notes,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@router.get("/{record_id}", response_model=HealthRecordRead)
def get_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Одна запись (только своя)."""
    record = (
        db.query(HealthRecord)
        .filter(HealthRecord.id == record_id, HealthRecord.user_id == current_user.id)
        .first()
    )
    if not record:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    return record


@router.put("/{record_id}", response_model=HealthRecordRead)
def update_record(
    record_id: int,
    payload: HealthRecordUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Изменить запись (только свою)."""
    record = (
        db.query(HealthRecord)
        .filter(HealthRecord.id == record_id, HealthRecord.user_id == current_user.id)
        .first()
    )
    if not record:
        raise HTTPException(status_code=404, detail="Запись не найдена")

    data = payload.model_dump(exclude_unset=True)
    for field, value in data.items():
        setattr(record, field, value)

    record.bmi = _calc_bmi(record.weight, record.height)
    db.commit()
    db.refresh(record)
    return record


@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Удалить запись (только свою)."""
    record = (
        db.query(HealthRecord)
        .filter(HealthRecord.id == record_id, HealthRecord.user_id == current_user.id)
        .first()
    )
    if not record:
        raise HTTPException(status_code=404, detail="Запись не найдена")

    db.delete(record)
    db.commit()
    return None