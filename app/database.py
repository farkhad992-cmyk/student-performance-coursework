"""Подключение к базе данных SQLite и схема хранения."""

from __future__ import annotations

import sqlite3
from pathlib import Path

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS groups (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    year     INTEGER NOT NULL,
    number   TEXT    NOT NULL,
    subgroup INTEGER NOT NULL DEFAULT 1,
    UNIQUE (year, number, subgroup)
);

CREATE TABLE IF NOT EXISTS students (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name  TEXT    NOT NULL,
    group_id   INTEGER NOT NULL REFERENCES groups (id) ON DELETE CASCADE,
    study_form TEXT    NOT NULL DEFAULT 'заочная',
    vk_url     TEXT    NOT NULL DEFAULT '',
    git_url    TEXT    NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS works (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT    NOT NULL,
    description TEXT    NOT NULL DEFAULT '',
    max_points  INTEGER NOT NULL DEFAULT 100
);

CREATE TABLE IF NOT EXISTS grades (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    work_id    INTEGER NOT NULL REFERENCES works (id) ON DELETE CASCADE,
    student_id INTEGER NOT NULL REFERENCES students (id) ON DELETE CASCADE,
    score      INTEGER NOT NULL CHECK (score BETWEEN 0 AND 100),
    date       TEXT    NOT NULL,
    UNIQUE (work_id, student_id)
);

CREATE TABLE IF NOT EXISTS achievements (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL REFERENCES students (id) ON DELETE CASCADE,
    title      TEXT    NOT NULL,
    points     INTEGER NOT NULL DEFAULT 0,
    date       TEXT    NOT NULL DEFAULT ''
);

CREATE INDEX IF NOT EXISTS idx_students_group ON students (group_id);
CREATE INDEX IF NOT EXISTS idx_grades_student ON grades (student_id);
CREATE INDEX IF NOT EXISTS idx_grades_work ON grades (work_id);
CREATE INDEX IF NOT EXISTS idx_achievements_student
    ON achievements (student_id);
"""


class Database:
    """Обёртка над соединением SQLite."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON")

    def init_schema(self) -> None:
        """Создать таблицы, если они ещё не созданы."""
        self.connection.executescript(SCHEMA)
        self.connection.commit()

    def close(self) -> None:
        self.connection.close()
