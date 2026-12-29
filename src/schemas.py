from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

Sex = Literal["female", "male"]
ActivityLevel = Literal["sedentary", "light", "moderate", "active", "very_active"]
Goal = Literal["lose", "maintain", "gain"]


class UserBase(BaseModel):
    age: Annotated[int, Field(ge=15, le=100)]
    sex: Sex
    weight_kg: Annotated[float, Field(ge=30, le=300, allow_inf_nan=False)]
    height_cm: Annotated[float, Field(ge=120, le=250, allow_inf_nan=False)]
    activity_level: ActivityLevel
    goal: Goal


class UserCreate(UserBase):
    pass


class UserUpdate(UserBase):
    """PUT profilin tamamını değiştirir; bu yüzden tüm alanlar zorunludur."""


class UserOut(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: int


class EnergyPlanOut(BaseModel):
    bmr: float
    tdee: float
    target_kcal: float
    protein_g: float
    carbs_g: float
    fat_g: float


class ErrorOut(BaseModel):
    detail: str
