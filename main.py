"""Точка входа в приложение «Учёт успеваемости студентов»."""

from __future__ import annotations

import argparse
from pathlib import Path

from app.database import Database
from app.seed import seed_demo
from app.services import PerformanceService
from app.ui.main_window import MainWindow


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Приложение учёта успеваемости студентов",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="заполнить базу демонстрационными данными при первом запуске",
    )
    parser.add_argument(
        "--db",
        default=None,
        help="путь к файлу базы данных SQLite",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    base_dir = Path(__file__).resolve().parent
    if args.db:
        db_path = Path(args.db)
    else:
        db_path = base_dir / "data" / "performance.db"

    db = Database(db_path)
    db.init_schema()
    service = PerformanceService(db)

    if args.demo:
        seed_demo(service)

    app = MainWindow(service)
    try:
        app.mainloop()
    finally:
        db.close()


if __name__ == "__main__":
    main()
