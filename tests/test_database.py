"""Тесты схемы базы данных SQLite."""

from __future__ import annotations

import sqlite3
import tempfile
import unittest
from pathlib import Path

from app.database import Database


class DatabaseTests(unittest.TestCase):
    """Проверка создания схемы и ограничений целостности."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Database(Path(self.tmp.name) / "schema.db")
        self.db.init_schema()

    def tearDown(self) -> None:
        self.db.close()
        self.tmp.cleanup()

    def test_tables_created(self) -> None:
        rows = self.db.connection.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
        ).fetchall()
        names = {row["name"] for row in rows}
        self.assertEqual(
            names,
            {"groups", "students", "works", "grades", "achievements"},
        )

    def test_foreign_keys_enabled(self) -> None:
        value = self.db.connection.execute(
            "PRAGMA foreign_keys"
        ).fetchone()[0]
        self.assertEqual(value, 1)

    def test_group_unique_constraint(self) -> None:
        self.db.connection.execute(
            "INSERT INTO groups (year, number, subgroup) "
            "VALUES (2024, 'ЗКИ24-16Б', 1)"
        )
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.connection.execute(
                "INSERT INTO groups (year, number, subgroup) "
                "VALUES (2024, 'ЗКИ24-16Б', 1)"
            )

    def test_grade_score_check(self) -> None:
        self.db.connection.execute(
            "INSERT INTO groups (year, number, subgroup) "
            "VALUES (2024, 'Г-1', 1)"
        )
        self.db.connection.execute(
            "INSERT INTO students (full_name, group_id) VALUES ('Тест', 1)"
        )
        self.db.connection.execute(
            "INSERT INTO works (title) VALUES ('Работа')"
        )
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.connection.execute(
                "INSERT INTO grades (work_id, student_id, score, date) "
                "VALUES (1, 1, 150, '2026-10-01')"
            )


if __name__ == "__main__":
    unittest.main()
