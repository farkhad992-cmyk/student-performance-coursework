"""Модели предметной области приложения учёта успеваемости."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class Group:
    """Учебная группа."""

    id: int | None
    year: int
    number: str
    subgroup: int = 1

    @property
    def title(self) -> str:
        """Человекочитаемое название группы."""
        return f"{self.number} (подгруппа {self.subgroup})"


@dataclass(slots=True)
class Student:
    """Студент, зачисленный на курс."""

    id: int | None
    full_name: str
    group_id: int
    study_form: str = "заочная"
    vk_url: str = ""
    git_url: str = ""


@dataclass(slots=True)
class Work:
    """Практическая работа курса."""

    id: int | None
    title: str
    description: str = ""
    max_points: int = 100


@dataclass(slots=True)
class Grade:
    """Оценка студента за практическую работу."""

    id: int | None
    work_id: int
    student_id: int
    score: int
    date: str = ""


@dataclass(slots=True)
class Achievement:
    """Достижение студента (олимпиада, конкурс, дополнительный проект)."""

    id: int | None
    student_id: int
    title: str
    points: int = 0
    date: str = ""
