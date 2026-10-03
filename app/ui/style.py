"""Единое оформление интерфейса приложения."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

FONT = ("Segoe UI", 10)
FONT_SEMIBOLD = ("Segoe UI Semibold", 10)
FONT_TITLE = ("Segoe UI Semibold", 20)
FONT_SUBTITLE = ("Segoe UI", 10)

COLORS = {
    "bg": "#F2F5F9",
    "card": "#FFFFFF",
    "primary": "#2F5D8A",
    "primary_dark": "#24496D",
    "accent": "#3E7CB1",
    "text": "#1F2933",
    "muted": "#667085",
    "border": "#D7DEE7",
    "heading": "#E7EDF4",
    "selected": "#D6E4F0",
}


def configure_style(root: tk.Misc) -> None:
    """Настроить ttk-стили и общие параметры окна."""
    root.configure(bg=COLORS["bg"])
    root.option_add("*Font", FONT)
    root.option_add("*TCombobox*Listbox.font", FONT)

    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    style.configure(".", font=FONT, background=COLORS["bg"],
                    foreground=COLORS["text"])
    style.configure("TFrame", background=COLORS["bg"])
    style.configure("Card.TFrame", background=COLORS["card"])
    style.configure("TLabel", background=COLORS["bg"],
                    foreground=COLORS["text"])
    style.configure("Card.TLabel", background=COLORS["card"],
                    foreground=COLORS["text"])
    style.configure("Muted.Card.TLabel", background=COLORS["card"],
                    foreground=COLORS["muted"], font=("Segoe UI", 9))
    style.configure("Title.TLabel", background=COLORS["bg"],
                    foreground=COLORS["text"], font=FONT_TITLE)
    style.configure("Subtitle.TLabel", background=COLORS["bg"],
                    foreground=COLORS["muted"], font=FONT_SUBTITLE)
    style.configure("Stat.TLabel", background=COLORS["card"],
                    foreground=COLORS["text"], font=FONT_SEMIBOLD)
    style.configure("StatMuted.TLabel", background=COLORS["card"],
                    foreground=COLORS["muted"], font=("Segoe UI", 9))
    style.configure("Status.TLabel", background=COLORS["bg"],
                    foreground=COLORS["muted"], font=("Segoe UI", 9))

    style.configure("TButton", padding=(12, 6), font=FONT)
    style.configure("Accent.TButton", background=COLORS["primary"],
                    foreground="#FFFFFF", font=FONT_SEMIBOLD,
                    borderwidth=0)
    style.map("Accent.TButton",
              background=[("active", COLORS["primary_dark"]),
                          ("pressed", COLORS["primary_dark"])])
    style.configure("Secondary.TButton", background="#E4EAF2",
                    foreground=COLORS["text"], borderwidth=0)
    style.map("Secondary.TButton",
              background=[("active", "#D5DEEA")])

    style.configure("TCombobox", padding=4, arrowsize=14)
    style.configure("TSpinbox", padding=4)
    style.configure("TEntry", padding=4)

    style.configure("Treeview", background=COLORS["card"],
                    fieldbackground=COLORS["card"],
                    foreground=COLORS["text"], rowheight=28,
                    borderwidth=0)
    style.configure("Treeview.Heading", background=COLORS["heading"],
                    foreground=COLORS["text"], font=FONT_SEMIBOLD,
                    padding=(8, 8), borderwidth=0)
    style.map("Treeview.Heading",
              background=[("active", "#DCE5EF")])
    style.map("Treeview",
              background=[("selected", COLORS["selected"])],
              foreground=[("selected", COLORS["text"])])

    style.configure("TNotebook", background=COLORS["bg"], borderwidth=0)
    style.configure("TNotebook.Tab", padding=(18, 8), font=FONT,
                    background="#E4EAF2")
    style.map("TNotebook.Tab",
              background=[("selected", COLORS["card"])],
              foreground=[("selected", COLORS["primary"])])
