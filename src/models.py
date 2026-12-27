import datetime as dt

from sqlalchemy import ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    age: Mapped[int]
    sex: Mapped[str]
    weight_kg: Mapped[float]
    height_cm: Mapped[float]
    activity_level: Mapped[str]
    goal: Mapped[str]
    created_at: Mapped[dt.datetime] = mapped_column(server_default=func.now())

    meal_entries: Mapped[list["MealEntry"]] = relationship(back_populates="user")


class Food(Base):
    """Besin değerleri 100 g içindir."""

    __tablename__ = "foods"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)
    kcal: Mapped[float]
    protein_g: Mapped[float]
    carbs_g: Mapped[float]
    fat_g: Mapped[float]

    meal_entries: Mapped[list["MealEntry"]] = relationship(back_populates="food")


class MealEntry(Base):
    __tablename__ = "meal_entries"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    food_id: Mapped[int] = mapped_column(ForeignKey("foods.id"))
    grams: Mapped[float]
    meal_type: Mapped[str]
    date: Mapped[dt.date]

    user: Mapped["User"] = relationship(back_populates="meal_entries")
    food: Mapped["Food"] = relationship(back_populates="meal_entries")
