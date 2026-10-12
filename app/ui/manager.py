"""Окно справочников: группы, студенты, работы, оценки, достижения."""

from __future__ import annotations

import tkinter as tk
from dataclasses import dataclass, field as dataclass_field
from datetime import date
from tkinter import messagebox, ttk

from app.services import PerformanceService


@dataclass
class Field:
    """Описание поля формы добавления."""

    key: str
    label: str
    kind: str = "entry"
    values: list[str] = dataclass_field(default_factory=list)
    width: int = 18
    default: str = ""
    minimum: int = 0
    maximum: int = 100


class CrudTab(ttk.Frame):
    """Вкладка с таблицей и формой добавления записи."""

    def __init__(
        self,
        parent: tk.Misc,
        fields: list[Field],
        columns: tuple[str, ...],
        headings: dict[str, tuple[str, int]],
        loader,
        on_add,
        hint: str = "",
    ) -> None:
        super().__init__(parent, padding=12)
        self.fields = fields
        self.columns = columns
        self.headings = headings
        self.loader = loader
        self.on_add = on_add
        self.hint = hint
        self.vars: dict[str, tk.StringVar] = {}
        self.combos: dict[str, ttk.Combobox] = {}
        self._build_form()
        self._build_table()

    def _build_form(self) -> None:
        form = ttk.Frame(self, style="Card.TFrame", padding=12)
        form.pack(fill="x", pady=(0, 10))

        for index, item in enumerate(self.fields):
            column = index * 2
            ttk.Label(form, text=item.label, style="Card.TLabel").grid(
                row=0, column=column, sticky="w", padx=(0, 8),
            )
            var = tk.StringVar(value=item.default)
            self.vars[item.key] = var
            if item.kind == "combo":
                widget = ttk.Combobox(form, textvariable=var, width=item.width,
                                      state="readonly",
                                      values=item.values)
                self.combos[item.key] = widget
            elif item.kind == "spin":
                widget = ttk.Spinbox(form, textvariable=var,
                                     from_=item.minimum, to=item.maximum,
                                     width=item.width)
            else:
                widget = ttk.Entry(form, textvariable=var, width=item.width)
            widget.grid(row=1, column=column, sticky="w", padx=(0, 12),
                        pady=(2, 4))

        ttk.Button(form, text="Добавить", style="Accent.TButton",
                   command=self._submit).grid(
            row=1, column=len(self.fields) * 2, padx=(8, 0), sticky="e",
        )
        if self.hint:
            ttk.Label(form, text=self.hint, style="Muted.Card.TLabel").grid(
                row=2, column=0, columnspan=len(self.fields) * 2,
                sticky="w", pady=(6, 0),
            )

    def _build_table(self) -> None:
        card = ttk.Frame(self, style="Card.TFrame", padding=1)
        card.pack(fill="both", expand=True)
        tree = ttk.Treeview(card, columns=self.columns, show="headings")
        for key in self.columns:
            title, width = self.headings[key]
            tree.heading(key, text=title)
            tree.column(key, width=width, anchor="w",
                        stretch=(key == self.columns[0]))
        scrollbar = ttk.Scrollbar(card, orient="vertical",
                                  command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side="left", fill="both", expand=True, padx=(8, 0),
                  pady=8)
        scrollbar.pack(side="right", fill="y", padx=(0, 8), pady=8)
        self.tree = tree

    def refresh_options(self) -> None:
        """Обновить списки значений в выпадающих списках."""
        for item in self.fields:
            if item.kind == "combo" and item.key in self.combos:
                self.combos[item.key].configure(values=item.values)

    def reload(self) -> None:
        for row in self.tree.get_children():
            self.tree.delete(row)
        for row in self.loader():
            self.tree.insert("", "end", values=row)

    def _submit(self) -> None:
        values = {key: var.get().strip() for key, var in self.vars.items()}
        try:
            self.on_add(values)
        except ValueError as error:
            messagebox.showerror("Проверка данных", str(error), parent=self)
            return
        self.reload()


class ManagerWindow(tk.Toplevel):
    """Окно со справочниками и формами добавления."""

    TAB_INDEX = {
        "groups": 0,
        "students": 1,
        "works": 2,
        "achievements": 3,
        "grades": 4,
    }

    def __init__(self, master: tk.Misc, service: PerformanceService,
                 on_change, tab: str = "groups") -> None:
        super().__init__(master)
        self.service = service
        self.on_change = on_change
        self.group_map: dict[str, int] = {}
        self.student_map: dict[str, int] = {}
        self.work_map: dict[str, int] = {}

        self.title("Справочники и данные")
        self.geometry("1040x660")
        self.minsize(900, 560)
        self.configure(bg="#F2F5F9")
        self.transient(master)
        self.geometry(f"+{master.winfo_rootx() + 40}"
                      f"+{master.winfo_rooty() + 30}")

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=12, pady=12)

        self.tabs: dict[str, CrudTab] = {}
        self._build_tabs()
        self.refresh_maps()
        for view in self.tabs.values():
            view.refresh_options()
            view.reload()
        self.select_tab(tab)
        self.protocol("WM_DELETE_WINDOW", self._close)
        self.grab_set()

    # ------------------------------------------------------------------
    def _build_tabs(self) -> None:
        today = date.today().isoformat()

        self.tabs["groups"] = CrudTab(
            self.notebook,
            fields=[
                Field("year", "Год набора", "spin", width=8, default="2024",
                      minimum=2000, maximum=2100),
                Field("number", "Номер группы", width=18,
                      default="ЗКИ24-"),
                Field("subgroup", "Подгруппа", "spin", width=6, default="1",
                      minimum=1, maximum=10),
            ],
            columns=("year", "number", "subgroup"),
            headings={
                "year": ("Год набора", 140),
                "number": ("Номер группы", 320),
                "subgroup": ("Подгруппа", 140),
            },
            loader=lambda: [
                (g["year"], g["number"], g["subgroup"])
                for g in self.service.group_choices()
            ],
            on_add=self._add_group,
            hint="Группа однозначно определяется годом набора, номером "
                 "и подгруппой.",
        )

        self.tabs["students"] = CrudTab(
            self.notebook,
            fields=[
                Field("name", "ФИО студента", width=30),
                Field("group", "Группа", "combo", width=22),
                Field("form", "Форма обучения", "combo", width=13,
                      values=["заочная", "очная"], default="заочная"),
                Field("vk", "Ссылка ВК", width=24),
                Field("git", "Ссылка Git", width=24),
            ],
            columns=("name", "group", "form", "vk", "git"),
            headings={
                "name": ("ФИО", 300),
                "group": ("Группа", 140),
                "form": ("Форма обучения", 120),
                "vk": ("ВКонтакте", 180),
                "git": ("Git", 180),
            },
            loader=lambda: [
                (s["full_name"], s["group_number"], s["study_form"],
                 s["vk_url"], s["git_url"])
                for s in self.service.student_choices()
            ],
            on_add=self._add_student,
            hint="Студент добавляется в выбранную группу.",
        )

        self.tabs["works"] = CrudTab(
            self.notebook,
            fields=[
                Field("title", "Название работы", width=38),
                Field("description", "Описание", width=38),
                Field("max", "Макс. балл", "spin", width=8, default="100",
                      minimum=1, maximum=1000),
            ],
            columns=("title", "description", "max"),
            headings={
                "title": ("Название", 380),
                "description": ("Описание", 360),
                "max": ("Макс. балл", 110),
            },
            loader=lambda: [
                (w["title"], w["description"], w["max_points"])
                for w in self.service.work_choices()
            ],
            on_add=self._add_work,
            hint="На курсе предусмотрено пять практических работ.",
        )

        self.tabs["achievements"] = CrudTab(
            self.notebook,
            fields=[
                Field("student", "Студент", "combo", width=30),
                Field("title", "Достижение", width=34),
                Field("points", "Баллы", "spin", width=8, default="0",
                      minimum=0, maximum=100),
                Field("date", "Дата", width=12, default=today),
            ],
            columns=("student", "title", "points", "date"),
            headings={
                "student": ("Студент", 300),
                "title": ("Достижение", 320),
                "points": ("Баллы", 90),
                "date": ("Дата", 110),
            },
            loader=lambda: [
                (a["full_name"], a["title"], a["points"], a["date"])
                for a in self.service.achievement_rows()
            ],
            on_add=self._add_achievement,
            hint="Достижения учитываются при сортировке ведомости.",
        )

        self.tabs["grades"] = CrudTab(
            self.notebook,
            fields=[
                Field("student", "Студент", "combo", width=28),
                Field("work", "Работа", "combo", width=30),
                Field("score", "Оценка", "spin", width=8, default="0",
                      minimum=0, maximum=100),
                Field("date", "Дата", width=12, default=today),
            ],
            columns=("student", "work", "score", "date"),
            headings={
                "student": ("Студент", 280),
                "work": ("Работа", 330),
                "score": ("Оценка", 90),
                "date": ("Дата", 110),
            },
            loader=lambda: [
                (g["full_name"], g["work_title"], g["score"], g["date"])
                for g in self.service.grade_rows()
            ],
            on_add=self._add_grade,
            hint="Повторная оценка за ту же работу заменяет предыдущую.",
        )

        self.notebook.add(self.tabs["groups"], text="Группы")
        self.notebook.add(self.tabs["students"], text="Студенты")
        self.notebook.add(self.tabs["works"], text="Работы")
        self.notebook.add(self.tabs["achievements"], text="Достижения")
        self.notebook.add(self.tabs["grades"], text="Оценки")

    # ------------------------------------------------------------------
    # Справочники значений
    # ------------------------------------------------------------------
    def refresh_maps(self) -> None:
        groups = self.service.group_choices()
        students = self.service.student_choices()
        works = self.service.work_choices()
        self.group_map = {
            f"{g['number']} ({g['year']})": g["id"] for g in groups
        }
        self.student_map = {
            f"{s['full_name']} — {s['group_number']}": s["id"]
            for s in students
        }
        self.work_map = {w["title"]: w["id"] for w in works}

        self._set_options("students", "group", list(self.group_map))
        self._set_options("achievements", "student", list(self.student_map))
        self._set_options("grades", "student", list(self.student_map))
        self._set_options("grades", "work", list(self.work_map))

    def _set_options(self, tab: str, key: str, values: list[str]) -> None:
        for item in self.tabs[tab].fields:
            if item.key == key:
                item.values = values
                break

    def _after_add(self) -> None:
        self.refresh_maps()
        for view in self.tabs.values():
            view.refresh_options()
            view.reload()
        self.on_change()

    # ------------------------------------------------------------------
    # Обработчики добавления
    # ------------------------------------------------------------------
    def _add_group(self, values: dict[str, str]) -> None:
        self.service.add_group(int(values["year"]), values["number"],
                               int(values["subgroup"]))
        self._after_add()

    def _add_student(self, values: dict[str, str]) -> None:
        group_id = self.group_map.get(values["group"])
        if group_id is None:
            raise ValueError("Выберите группу.")
        self.service.add_student(values["name"], group_id, values["form"],
                                 values["vk"], values["git"])
        self._after_add()

    def _add_work(self, values: dict[str, str]) -> None:
        self.service.add_work(values["title"], values["description"],
                              int(values["max"]))
        self._after_add()

    def _add_achievement(self, values: dict[str, str]) -> None:
        student_id = self.student_map.get(values["student"])
        if student_id is None:
            raise ValueError("Выберите студента.")
        self.service.add_achievement(student_id, values["title"],
                                     int(values["points"]), values["date"])
        self._after_add()

    def _add_grade(self, values: dict[str, str]) -> None:
        student_id = self.student_map.get(values["student"])
        work_id = self.work_map.get(values["work"])
        if student_id is None:
            raise ValueError("Выберите студента.")
        if work_id is None:
            raise ValueError("Выберите работу.")
        self.service.add_grade(student_id, work_id, int(values["score"]),
                               values["date"])
        self._after_add()

    # ------------------------------------------------------------------
    def select_tab(self, key: str) -> None:
        index = self.TAB_INDEX.get(key, 0)
        self.notebook.select(index)

    def _close(self) -> None:
        try:
            self.grab_release()
        except tk.TclError:
            pass
        self.destroy()
