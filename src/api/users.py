from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session

from src.database import get_db
from src.models import User
from src.schemas import EnergyPlanOut, ErrorOut, UserCreate, UserOut, UserUpdate
from src.services.nutrition import build_energy_plan

router = APIRouter(prefix="/api/users", tags=["users"])

# SQLite 64 bitten büyük tam sayıda OverflowError verir; sınır olmazsa yanıt 500 olur.
MAX_ID = 2**63 - 1

DbSession = Annotated[Session, Depends(get_db)]
UserId = Annotated[int, Path(ge=1, le=MAX_ID)]

BAD_REQUEST: dict[int | str, dict[str, Any]] = {
    400: {"model": ErrorOut, "description": "Geçersiz girdi"}
}
NOT_FOUND: dict[int | str, dict[str, Any]] = {
    404: {"model": ErrorOut, "description": "Kullanıcı bulunamadı"}
}


def _get_user_or_404(db: Session, user_id: int) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı.")
    return user


@router.post("", status_code=201, response_model=UserOut, responses=BAD_REQUEST)
def create_user(payload: UserCreate, db: DbSession) -> User:
    user = User(**payload.model_dump())
    db.add(user)
    db.commit()
    return user


@router.get("/{user_id}", response_model=UserOut, responses=BAD_REQUEST | NOT_FOUND)
def get_user(user_id: UserId, db: DbSession) -> User:
    return _get_user_or_404(db, user_id)


@router.put("/{user_id}", response_model=UserOut, responses=BAD_REQUEST | NOT_FOUND)
def update_user(user_id: UserId, payload: UserUpdate, db: DbSession) -> User:
    user = _get_user_or_404(db, user_id)
    for field, value in payload.model_dump().items():
        setattr(user, field, value)
    db.commit()
    return user


@router.get(
    "/{user_id}/energy-plan",
    response_model=EnergyPlanOut,
    responses=BAD_REQUEST | NOT_FOUND,
)
def get_energy_plan(user_id: UserId, db: DbSession) -> dict[str, float]:
    user = _get_user_or_404(db, user_id)
    try:
        return build_energy_plan(
            weight_kg=user.weight_kg,
            height_cm=user.height_cm,
            age=user.age,
            sex=user.sex,
            activity_level=user.activity_level,
            goal=user.goal,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail="Bu profil için enerji planı hesaplanamadı. "
            "Lütfen profil bilgilerini ve hedefi kontrol edin.",
        ) from exc
