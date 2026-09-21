"""Слой доступа к данным. Реализует паттерн Repository."""

from __future__ import annotations

import sqlite3

from app.database import Database


class GroupRepository:
    """Операции над таблицей групп."""

    def __init__(self, db: Database) -> None:
        self.db = db

    def list(self) -> list[sqlite3.Row]:
        return self.db.connection.execute(
            "SELECT * FROM groups "
            "ORDER BY year DESC, number, subgroup"
        ).fetchall()

    def get(self, group_id: int) -> sqlite3.Row | None:
        return self.db.connection.execute(
            "SELECT * FROM groups WHERE id = ?", (group_id,)
        ).fetchone()

    def add(self, year: int, number: str, subgroup: int = 1) -> int:
        cursor = self.db.connection.execute(
            "INSERT INTO groups (year, number, subgroup) VALUES (?, ?, ?)",
            (year, number.strip(), subgroup),
        )
        self.db.connection.commit()
        return int(cursor.lastrowid)


class StudentRepository:
    """Операции над таблицей студентов."""

    def __init__(self, db: Database) -> None:
        self.db = db

    def list(self, group_id: int | None = None) -> list[sqlite3.Row]:
        if group_id is None:
            return self.db.connection.execute(
                "SELECT * FROM students ORDER BY full_name COLLATE NOCASE"
            ).fetchall()
        return self.db.connection.execute(
            "SELECT * FROM students WHERE group_id = ? "
            "ORDER BY full_name COLLATE NOCASE",
            (group_id,),
        ).fetchall()

    def list_with_groups(self) -> list[sqlite3.Row]:
        return self.db.connection.execute(
            "SELECT s.*, g.number AS group_number, g.year AS group_year, "
            "g.subgroup AS subgroup "
            "FROM students s JOIN groups g ON g.id = s.group_id "
            "ORDER BY g.number, s.full_name COLLATE NOCASE"
        ).fetchall()

    def get(self, student_id: int) -> sqlite3.Row | None:
        return self.db.connection.execute(
            "SELECT * FROM students WHERE id = ?", (student_id,)
        ).fetchone()

    def add(
        self,
        full_name: str,
        group_id: int,
        study_form: str = "заочная",
        vk_url: str = "",
        git_url: str = "",
    ) -> int:
        cursor = self.db.connection.execute(
            "INSERT INTO students "
            "(full_name, group_id, study_form, vk_url, git_url) "
            "VALUES (?, ?, ?, ?, ?)",
            (full_name.strip(), group_id, study_form, vk_url.strip(),
             git_url.strip()),
        )
        self.db.connection.commit()
        return int(cursor.lastrowid)


class WorkRepository:
    """Операции над таблицей практических работ."""

    def __init__(self, db: Database) -> None:
        self.db = db

    def list(self) -> list[sqlite3.Row]:
        return self.db.connection.execute(
            "SELECT * FROM works ORDER BY id"
        ).fetchall()

    def get(self, work_id: int) -> sqlite3.Row | None:
        return self.db.connection.execute(
            "SELECT * FROM works WHERE id = ?", (work_id,)
        ).fetchone()

    def add(self, title: str, description: str = "",
            max_points: int = 100) -> int:
        cursor = self.db.connection.execute(
            "INSERT INTO works (title, description, max_points) "
            "VALUES (?, ?, ?)",
            (title.strip(), description.strip(), max_points),
        )
        self.db.connection.commit()
        return int(cursor.lastrowid)


class GradeRepository:
    """Операции над таблицей оценок."""

    def __init__(self, db: Database) -> None:
        self.db = db

    def list(self) -> list[sqlite3.Row]:
        return self.db.connection.execute(
            "SELECT * FROM grades ORDER BY date, id"
        ).fetchall()

    def list_detailed(self) -> list[sqlite3.Row]:
        return self.db.connection.execute(
            "SELECT gr.*, s.full_name, w.title AS work_title "
            "FROM grades gr "
            "JOIN students s ON s.id = gr.student_id "
            "JOIN works w ON w.id = gr.work_id "
            "ORDER BY gr.date DESC, s.full_name COLLATE NOCASE"
        ).fetchall()

    def upsert(self, student_id: int, work_id: int, score: int,
               date: str) -> None:
        self.db.connection.execute(
            "INSERT INTO grades (student_id, work_id, score, date) "
            "VALUES (?, ?, ?, ?) "
            "ON CONFLICT (work_id, student_id) DO UPDATE SET "
            "score = excluded.score, date = excluded.date",
            (student_id, work_id, score, date),
        )
        self.db.connection.commit()


class AchievementRepository:
    """Операции над таблицей достижений."""

    def __init__(self, db: Database) -> None:
        self.db = db

    def list(self) -> list[sqlite3.Row]:
        return self.db.connection.execute(
            "SELECT * FROM achievements ORDER BY date DESC, id"
        ).fetchall()

    def list_detailed(self) -> list[sqlite3.Row]:
        return self.db.connection.execute(
            "SELECT a.*, s.full_name "
            "FROM achievements a "
            "JOIN students s ON s.id = a.student_id "
            "ORDER BY a.date DESC, s.full_name COLLATE NOCASE"
        ).fetchall()

    def add(self, student_id: int, title: str, points: int = 0,
            date: str = "") -> int:
        cursor = self.db.connection.execute(
            "INSERT INTO achievements (student_id, title, points, date) "
            "VALUES (?, ?, ?, ?)",
            (student_id, title.strip(), points, date),
        )
        self.db.connection.commit()
        return int(cursor.lastrowid)
