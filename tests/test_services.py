"""Модульные тесты бизнес-логики учёта успеваемости."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from app.database import Database
from app.services import PerformanceService


class PerformanceServiceTests(unittest.TestCase):
    """Проверка основных операций сервиса."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Database(Path(self.tmp.name) / "test.db")
        self.db.init_schema()
        self.service = PerformanceService(self.db)

        self.group_id = self.service.add_group(2024, "ЗКИ24-16Б", 1)
        self.student_id = self.service.add_student(
            "Иванов Иван Иванович", self.group_id,
        )
        self.work1 = self.service.add_work("Практическая работа 1", "", 100)
        self.work2 = self.service.add_work("Практическая работа 2", "", 100)

    def tearDown(self) -> None:
        self.db.close()
        self.tmp.cleanup()

    def test_add_group_validation(self) -> None:
        with self.assertRaises(ValueError):
            self.service.add_group(1999, "X", 1)
        with self.assertRaises(ValueError):
            self.service.add_group(2024, "  ", 1)

    def test_add_student_requires_group(self) -> None:
        with self.assertRaises(ValueError):
            self.service.add_student("Тест Тестович", 9999)

    def test_add_grade_and_average(self) -> None:
        self.service.add_grade(self.student_id, self.work1, 80, "2026-10-01")
        self.service.add_grade(self.student_id, self.work2, 100, "2026-11-01")
        self.assertEqual(self.service.average_score(self.student_id), 90.0)

    def test_grade_validation(self) -> None:
        with self.assertRaises(ValueError):
            self.service.add_grade(self.student_id, self.work1, 101,
                                   "2026-10-01")
        with self.assertRaises(ValueError):
            self.service.add_grade(self.student_id, self.work1, -1,
                                   "2026-10-01")

    def test_upsert_grade_replaces_old(self) -> None:
        self.service.add_grade(self.student_id, self.work1, 60, "2026-10-01")
        self.service.add_grade(self.student_id, self.work1, 95, "2026-10-02")
        rows = self.service.grade_rows()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["score"], 95)

    def test_summary_sorting_and_values(self) -> None:
        student2 = self.service.add_student("Петров Петр Петрович",
                                            self.group_id)
        self.service.add_grade(self.student_id, self.work1, 70, "2026-10-01")
        self.service.add_grade(student2, self.work1, 95, "2026-10-01")
        self.service.add_achievement(student2, "Олимпиада", 10, "2026-10-05")

        by_name = self.service.summary(sort_by="name")
        self.assertEqual(by_name[0]["full_name"], "Иванов Иван Иванович")

        by_avg = self.service.summary(sort_by="average")
        self.assertEqual(by_avg[0]["full_name"], "Петров Петр Петрович")
        self.assertEqual(by_avg[0]["achievements_count"], 1)
        self.assertEqual(int(by_avg[0]["course_result"]), 95)

    def test_group_statistics(self) -> None:
        student2 = self.service.add_student("Петров Петр Петрович",
                                            self.group_id)
        self.service.add_grade(self.student_id, self.work1, 80, "2026-10-01")
        self.service.add_grade(student2, self.work1, 100, "2026-10-01")
        stats = self.service.group_statistics(self.group_id)
        self.assertEqual(stats["students"], 2)
        self.assertEqual(stats["average"], 90.0)
        self.assertEqual(stats["best_result"], 100)


if __name__ == "__main__":
    unittest.main()
