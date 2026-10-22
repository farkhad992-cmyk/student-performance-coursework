"""Главное окно приложения: общая ведомость успеваемости."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from app.services import PerformanceService
from app.ui.manager import ManagerWindow
from app.ui.style import COLORS, configure_style


class MainWindow(tk.Tk):
    """Окно с ведомостью и фильтрами."""

    SORT_OPTIONS = {
        "ФИО (А–Я)": "name",
        "Средний балл (убывание)": "average",
        "Достижения (убывание)": "achievements",
        "Результат курса (убывание)": "result",
    }

    def __init__(self, service: PerformanceService) -> None:
        super().__init__()
        self.service = service
        self.group_map: dict[str, int | None] = {"Все группы": None}
        self._manager: ManagerWindow | None = None

        self.title("Учёт успеваемости студентов")
        self.geometry("1120x690")
        self.minsize(980, 560)
        configure_style(self)

        self.group_var = tk.StringVar(value="Все группы")
        self.sort_var = tk.StringVar(value="ФИО (А–Я)")
        self.status_var = tk.StringVar(value="")

        self._build()
        self._load_groups()
        self.refresh()

    # ------------------------------------------------------------------
    # Построение интерфейса
    # ------------------------------------------------------------------
    def _build(self) -> None:
        header = ttk.Frame(self, padding=(20, 16, 20, 8))
        header.pack(fill="x")
        ttk.Label(header, text="Учёт успеваемости студентов",
                  style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="Курсовой проект · Python + SQLite · 100-балльная шкала",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(2, 0))

        toolbar = ttk.Frame(self, padding=(20, 4, 20, 8))
        toolbar.pack(fill="x")

        ttk.Label(toolbar, text="Группа:").pack(side="left")
        self.group_box = ttk.Combobox(
            toolbar, textvariable=self.group_var, state="readonly",
            width=26,
        )
        self.group_box.pack(side="left", padx=(6, 16))
        self.group_box.bind("<<ComboboxSelected>>", lambda _e: self.refresh())

        ttk.Label(toolbar, text="Сортировка:").pack(side="left")
        self.sort_box = ttk.Combobox(
            toolbar, textvariable=self.sort_var, state="readonly",
            values=list(self.SORT_OPTIONS), width=28,
        )
        self.sort_box.pack(side="left", padx=(6, 16))
        self.sort_box.bind("<<ComboboxSelected>>", lambda _e: self.refresh())

        ttk.Button(toolbar, text="Обновить", style="Secondary.TButton",
                   command=self.refresh).pack(side="right")
        ttk.Button(toolbar, text="Добавить оценку",
                   style="Secondary.TButton",
                   command=lambda: self.open_manager("grades")).pack(
            side="right", padx=(0, 8))
        ttk.Button(toolbar, text="Добавить студента",
                   style="Accent.TButton",
                   command=lambda: self.open_manager("students")).pack(
            side="right", padx=(0, 8))
        ttk.Button(toolbar, text="Справочники", style="Secondary.TButton",
                   command=lambda: self.open_manager("groups")).pack(
            side="right", padx=(0, 8))

        card = ttk.Frame(self, style="Card.TFrame", padding=1)
        card.pack(fill="both", expand=True, padx=20, pady=(4, 10))

        columns = ("name", "group", "average", "achievements", "result")
        headings = {
            "name": ("ФИО", "name", 380, "w"),
            "group": ("Группа", None, 150, "center"),
            "average": ("Средний балл", "average", 130, "center"),
            "achievements": ("Достижения", "achievements", 120, "center"),
            "result": ("Результат курса", "result", 150, "center"),
        }
        self.tree = ttk.Treeview(card, columns=columns, show="headings",
                                 selectmode="browse")
        for key, (title, sort_key, width, anchor) in headings.items():
            if sort_key:
                self.tree.heading(
                    key, text=title,
                    command=lambda k=sort_key: self._sort_by(k),
                )
            else:
                self.tree.heading(key, text=title)
            self.tree.column(key, width=width, anchor=anchor,
                             stretch=(key == "name"))
        self.tree.tag_configure("low", foreground="#B42318")
        self.tree.tag_configure("high", foreground="#1D6B4F")

        scrollbar = ttk.Scrollbar(card, orient="vertical",
                                  command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(8, 0),
                       pady=8)
        scrollbar.pack(side="right", fill="y", pady=8, padx=(0, 8))

        footer = ttk.Frame(self, padding=(20, 0, 20, 12))
        footer.pack(fill="x")
        ttk.Label(footer, textvariable=self.status_var,
                  style="Status.TLabel").pack(side="left")

    # ------------------------------------------------------------------
    # Данные
    # ------------------------------------------------------------------
    def _load_groups(self) -> None:
        self.group_map = {"Все группы": None}
        for group in self.service.group_choices():
            title = f"{group['number']} ({group['year']})"
            self.group_map[title] = group["id"]
        self.group_box.configure(values=list(self.group_map))

    def current_group_id(self) -> int | None:
        return self.group_map.get(self.group_var.get())

    def current_sort(self) -> str:
        return self.SORT_OPTIONS.get(self.sort_var.get(), "name")

    def _sort_by(self, key: str) -> None:
        for title, value in self.SORT_OPTIONS.items():
            if value == key:
                self.sort_var.set(title)
                break
        self.refresh()

    def refresh(self) -> None:
        """Перечитать ведомость и обновить таблицу."""
        self._load_groups()
        for item in self.tree.get_children():
            self.tree.delete(item)

        group_id = self.current_group_id()
        rows = self.service.summary(group_id, self.current_sort())
        for row in rows:
            average = float(row["average_score"])
            tag = ""
            if 0 < average < 60:
                tag = "low"
            elif average >= 90:
                tag = "high"
            self.tree.insert(
                "", "end",
                values=(
                    row["full_name"],
                    row["group_number"],
                    f"{average:.1f}",
                    row["achievements_count"],
                    int(row["course_result"]),
                ),
                tags=(tag,) if tag else (),
            )

        stats = self.service.group_statistics(group_id)
        self.status_var.set(
            f"Студентов: {stats['students']}   ·   "
            f"Средний балл: {stats['average']:.1f}   ·   "
            f"Лучший результат: {stats['best_result']}   ·   "
            f"Записей в ведомости: {len(rows)}"
        )

    def open_manager(self, tab: str = "groups") -> None:
        """Открыть окно справочников на нужной вкладке."""
        if self._manager is not None and self._manager.winfo_exists():
            self._manager.select_tab(tab)
            self._manager.lift()
            return
        self._manager = ManagerWindow(self, self.service, self.refresh, tab)
