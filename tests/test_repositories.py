"""Тесты репозиториев слоя доступа к данным."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from app.database import Database
from app.repositories import (
    AchievementRepository,
    GradeRepository,
    GroupRepository,
    StudentRepository,
    WorkRepository,
)


class RepositoryTests(unittest.TestCase):
    """Проверка основных операций репозиториев."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Database(Path(self.tmp.name) / "repo.db")
        self.db.init_schema()
        self.groups = GroupRepository(self.db)
        self.students = StudentRepository(self.db)
        self.works = WorkRepository(self.db)
        self.grades = GradeRepository(self.db)
        self.achievements = AchievementRepository(self.db)

    def tearDown(self) -> None:
        self.db.close()
        self.tmp.cleanup()

    def test_group_repository(self) -> None:
        group_id = self.groups.add(2024, "ЗКИ24-16Б", 1)
        group = self.groups.get(group_id)
        self.assertIsNotNone(group)
        self.assertEqual(group["number"], "ЗКИ24-16Б")
        self.assertEqual(len(self.groups.list()), 1)

    def test_student_repository_with_groups(self) -> None:
        group_id = self.groups.add(2024, "ЗКИ24-16Б", 1)
        self.students.add("Иванов Иван Иванович", group_id)
        rows = self.students.list_with_groups()
        self.assertEqual(rows[0]["full_name"], "Иванов Иван Иванович")
        self.assertEqual(rows[0]["group_number"], "ЗКИ24-16Б")

    def test_work_repository(self) -> None:
        work_id = self.works.add("Работа 1", "Описание", 100)
        work = self.works.get(work_id)
        self.assertEqual(work["title"], "Работа 1")
        self.assertEqual(work["max_points"], 100)

    def test_grade_upsert(self) -> None:
        group_id = self.groups.add(2024, "ЗКИ24-16Б", 1)
        student_id = self.students.add("Петров Пётр", group_id)
        work_id = self.works.add("Работа 1")
        self.grades.upsert(student_id, work_id, 80, "2026-10-01")
        self.grades.upsert(student_id, work_id, 95, "2026-10-02")
        rows = self.grades.list_detailed()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["score"], 95)

    def test_achievement_repository(self) -> None:
        group_id = self.groups.add(2024, "ЗКИ24-16Б", 1)
        student_id = self.students.add("Сидоров Павел", group_id)
        self.achievements.add(student_id, "Олимпиада", 10, "2026-10-05")
        rows = self.achievements.list_detailed()
        self.assertEqual(rows[0]["title"], "Олимпиада")
        self.assertEqual(rows[0]["full_name"], "Сидоров Павел")


if __name__ == "__main__":
    unittest.main()
