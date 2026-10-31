"""Бизнес-логика приложения: расчёты, сортировка и проверки."""

from __future__ import annotations

import sqlite3
from datetime import date

from app.database import Database
from app.repositories import (
    AchievementRepository,
    GradeRepository,
    GroupRepository,
    StudentRepository,
    WorkRepository,
)

SORT_FIELDS = {
    "name": "s.full_name COLLATE NOCASE ASC",
    "average": "average_score DESC, s.full_name COLLATE NOCASE",
    "achievements": "achievements_count DESC, s.full_name COLLATE NOCASE",
    "result": "course_result DESC, s.full_name COLLATE NOCASE",
}


class PerformanceService:
    """Сервис учёта успеваемости."""

    def __init__(self, db: Database) -> None:
        self.db = db
        self.groups = GroupRepository(db)
        self.students = StudentRepository(db)
        self.works = WorkRepository(db)
        self.grades = GradeRepository(db)
        self.achievements = AchievementRepository(db)

    # ------------------------------------------------------------------
    # Чтение данных
    # ------------------------------------------------------------------
    def summary(self, group_id: int | None = None,
                sort_by: str = "name") -> list[sqlite3.Row]:
        """Ведомость: студенты, средний балл, достижения, результат."""
        order = SORT_FIELDS.get(sort_by, SORT_FIELDS["name"])
        where = "WHERE s.group_id = ?" if group_id is not None else ""
        params: tuple = (group_id,) if group_id is not None else ()
        query = f"""
            SELECT
                s.id AS student_id,
                s.full_name,
                s.group_id,
                g.number AS group_number,
                g.year AS group_year,
                g.subgroup,
                COALESCE(ROUND(AVG(gr.score), 1), 0) AS average_score,
                (SELECT COUNT(*) FROM achievements a
                 WHERE a.student_id = s.id) AS achievements_count,
                COALESCE(SUM(gr.score), 0) AS course_result
            FROM students s
            JOIN groups g ON g.id = s.group_id
            LEFT JOIN grades gr ON gr.student_id = s.id
            {where}
            GROUP BY s.id
            ORDER BY {order}
        """
        return self.db.connection.execute(query, params).fetchall()

    def group_statistics(self, group_id: int | None = None) -> dict:
        """Сводные показатели по выборке."""
        rows = self.summary(group_id)
        averages = [
            row["average_score"] for row in rows if row["average_score"]
        ]
        return {
            "students": len(rows),
            "average": round(sum(averages) / len(averages), 1) if averages
            else 0.0,
            "best_result": max((row["course_result"] for row in rows),
                               default=0),
        }

    def average_score(self, student_id: int) -> float:
        row = self.db.connection.execute(
            "SELECT COALESCE(ROUND(AVG(score), 1), 0) AS value "
            "FROM grades WHERE student_id = ?",
            (student_id,),
        ).fetchone()
        return float(row["value"])

    def group_choices(self) -> list[sqlite3.Row]:
        return self.groups.list()

    def student_choices(self) -> list[sqlite3.Row]:
        return self.students.list_with_groups()

    def work_choices(self) -> list[sqlite3.Row]:
        return self.works.list()

    def achievement_rows(self) -> list[sqlite3.Row]:
        return self.achievements.list_detailed()

    def grade_rows(self) -> list[sqlite3.Row]:
        return self.grades.list_detailed()

    # ------------------------------------------------------------------
    # Изменение данных (с проверками)
    # ------------------------------------------------------------------
    def add_group(self, year: int, number: str, subgroup: int = 1) -> int:
        if not 2000 <= int(year) <= 2100:
            raise ValueError("Год набора должен быть в диапазоне 2000–2100.")
        if not number.strip():
            raise ValueError("Укажите номер группы.")
        if int(subgroup) < 1:
            raise ValueError("Номер подгруппы должен быть положительным.")
        return self.groups.add(int(year), number, int(subgroup))

    def add_student(self, full_name: str, group_id: int,
                    study_form: str = "заочная", vk_url: str = "",
                    git_url: str = "") -> int:
        if not full_name.strip():
            raise ValueError("Укажите ФИО студента.")
        if self.groups.get(group_id) is None:
            raise ValueError("Выбранная группа не найдена.")
        return self.students.add(full_name, group_id, study_form,
                                 vk_url, git_url)

    def add_work(self, title: str, description: str = "",
                 max_points: int = 100) -> int:
        if not title.strip():
            raise ValueError("Укажите название работы.")
        if not 1 <= int(max_points) <= 1000:
            raise ValueError("Максимальный балл должен быть от 1 до 1000.")
        return self.works.add(title, description, int(max_points))

    def add_achievement(self, student_id: int, title: str,
                        points: int = 0, happened: str = "") -> int:
        if not title.strip():
            raise ValueError("Укажите название достижения.")
        if self.students.get(student_id) is None:
            raise ValueError("Выбранный студент не найден.")
        if int(points) < 0:
            raise ValueError(
                "Баллы за достижение не могут быть отрицательными."
            )
        return self.achievements.add(student_id, title, int(points),
                                     happened or date.today().isoformat())

    def add_grade(self, student_id: int, work_id: int, score: int,
                  happened: str = "") -> None:
        if self.students.get(student_id) is None:
            raise ValueError("Выбранный студент не найден.")
        work = self.works.get(work_id)
        if work is None:
            raise ValueError("Выбранная работа не найдена.")
        if not 0 <= int(score) <= int(work["max_points"]):
            raise ValueError(
                f"Оценка должна быть от 0 до {work['max_points']}."
            )
        self.grades.upsert(student_id, work_id, int(score),
                           happened or date.today().isoformat())
