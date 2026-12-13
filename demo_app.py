"""Інтерактивна демонстрація реляційної алгебри на SQLite."""

from __future__ import annotations

import sqlite3
import sys
import tkinter as tk
from pathlib import Path
from tkinter import ttk


ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "relational_algebra.db"

QUERIES: dict[str, tuple[str, str]] = {
    "Вибірка": (
        "σ cohort='ТЦР-31' (Learners)",
        "SELECT learner_id, full_name, cohort\n"
        "FROM Learners\nWHERE cohort = 'ТЦР-31'\nORDER BY learner_id;",
    ),
    "Проєкція": (
        "π cohort (Learners)",
        "SELECT DISTINCT cohort\nFROM Learners\nORDER BY cohort;",
    ),
    "Перейменування": (
        "ρ student_code, student_name (Learners)",
        "SELECT learner_id AS student_code, full_name AS student_name\n"
        "FROM Learners\nORDER BY learner_id;",
    ),
    "Об'єднання": (
        "ExamA ∪ ExamB",
        "SELECT learner_id, full_name FROM ExamA\nUNION\n"
        "SELECT learner_id, full_name FROM ExamB\nORDER BY learner_id;",
    ),
    "Перетин": (
        "ExamA ∩ ExamB",
        "SELECT learner_id, full_name FROM ExamA\nINTERSECT\n"
        "SELECT learner_id, full_name FROM ExamB\nORDER BY learner_id;",
    ),
    "Різниця": (
        "ExamA − ExamB",
        "SELECT learner_id, full_name FROM ExamA\nEXCEPT\n"
        "SELECT learner_id, full_name FROM ExamB\nORDER BY learner_id;",
    ),
    "Декартів добуток": (
        "Learners × Courses (перші 6 із 15)",
        "SELECT l.learner_id, l.full_name, c.course_id, c.title\n"
        "FROM Learners AS l CROSS JOIN Courses AS c\n"
        "ORDER BY l.learner_id, c.course_id LIMIT 6;",
    ),
    "З'єднання": (
        "Learners ⋈ Enrollment ⋈ Courses",
        "SELECT l.full_name, c.title, e.grade\nFROM Enrollment AS e\n"
        "JOIN Learners AS l ON l.learner_id = e.learner_id\n"
        "JOIN Courses AS c ON c.course_id = e.course_id\n"
        "ORDER BY l.learner_id, c.course_id;",
    ),
    "Ділення": (
        "Enrollment ÷ RequiredCourses",
        "SELECT l.learner_id, l.full_name\nFROM Learners AS l\n"
        "WHERE NOT EXISTS (\n  SELECT 1 FROM RequiredCourses AS r\n"
        "  WHERE NOT EXISTS (\n    SELECT 1 FROM Enrollment AS e\n"
        "    WHERE e.learner_id = l.learner_id\n"
        "      AND e.course_id = r.course_id\n  )\n)\n"
        "ORDER BY l.learner_id;",
    ),
}


def initialize_database() -> None:
    connection = sqlite3.connect(DB_PATH)
    try:
        connection.executescript((ROOT / "schema.sql").read_text(encoding="utf-8"))
        connection.commit()
    finally:
        connection.close()


class RelationalAlgebraDemo:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("СР 5.1 — реляційна алгебра та SQL")
        self.root.geometry("1160x760")
        self.root.minsize(960, 640)
        self.root.configure(bg="#ffffff")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#ffffff")
        style.configure("TLabel", background="#ffffff", foreground="#000000", font=("Segoe UI", 11))
        style.configure("Title.TLabel", font=("Segoe UI", 17, "bold"))
        style.configure("TButton", font=("Segoe UI", 10), padding=(10, 7))
        style.configure("Treeview", font=("Consolas", 10), rowheight=27)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

        outer = ttk.Frame(root, padding=18)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="Операції реляційної алгебри", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            outer,
            text="Виберіть операцію. Запит виконується над локальною тестовою БД SQLite.",
        ).pack(anchor="w", pady=(4, 14))

        buttons = ttk.Frame(outer)
        buttons.pack(fill="x", pady=(0, 12))
        for index, name in enumerate(QUERIES):
            ttk.Button(buttons, text=name, command=lambda n=name: self.run_query(n)).grid(
                row=index // 5, column=index % 5, sticky="ew", padx=(0, 8), pady=(0, 7)
            )
        for col in range(5):
            buttons.columnconfigure(col, weight=1)

        self.expression = ttk.Label(outer, text="Оберіть операцію", font=("Segoe UI", 12, "bold"))
        self.expression.pack(anchor="w", pady=(0, 7))

        sql_box = ttk.LabelFrame(outer, text="SQL-запит", padding=8)
        sql_box.pack(fill="x", pady=(0, 12))
        self.sql_text = tk.Text(sql_box, height=6, font=("Consolas", 10), wrap="none", bg="#ffffff", fg="#000000")
        self.sql_text.pack(fill="x")
        self.sql_text.configure(state="disabled")

        result_box = ttk.LabelFrame(outer, text="Результат виконання", padding=8)
        result_box.pack(fill="both", expand=True)
        self.table = ttk.Treeview(result_box, show="headings")
        y_scroll = ttk.Scrollbar(result_box, orient="vertical", command=self.table.yview)
        x_scroll = ttk.Scrollbar(result_box, orient="horizontal", command=self.table.xview)
        self.table.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)
        self.table.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")
        result_box.rowconfigure(0, weight=1)
        result_box.columnconfigure(0, weight=1)
        self.status = ttk.Label(outer, text="База: relational_algebra.db", font=("Segoe UI", 9))
        self.status.pack(anchor="w", pady=(8, 0))
        ttk.Label(
            outer,
            text="Множинна модель RA: SELECT DISTINCT та оператори UNION / INTERSECT / EXCEPT усувають дублікати.",
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(3, 0))

        self.run_query("Вибірка")
        if "--presentation" in sys.argv:
            self.root.after(3800, self.run_presentation, list(QUERIES), 0)

    def run_presentation(self, names: list[str], index: int) -> None:
        if index >= len(names):
            return
        self.run_query(names[index])
        self.root.after(4800, self.run_presentation, names, index + 1)

    def run_query(self, name: str) -> None:
        expression, query = QUERIES[name]
        connection = sqlite3.connect(DB_PATH)
        try:
            cursor = connection.execute(query)
            rows = cursor.fetchall()
            columns = [description[0] for description in cursor.description or []]
        except sqlite3.Error as error:
            self.status.configure(text=f"Помилка SQL: {error}")
            return
        finally:
            connection.close()

        self.expression.configure(text=f"Реляційний вираз: {expression}")
        self.sql_text.configure(state="normal")
        self.sql_text.delete("1.0", "end")
        self.sql_text.insert("1.0", query)
        self.sql_text.configure(state="disabled")

        self.table.delete(*self.table.get_children())
        self.table["columns"] = columns
        for column in columns:
            self.table.heading(column, text=column)
            self.table.column(column, width=170, minwidth=100, stretch=True, anchor="w")
        for row in rows:
            self.table.insert("", "end", values=row)
        self.status.configure(text=f"Результат: {len(rows)} рядків | База: relational_algebra.db")


def main() -> None:
    initialize_database()
    root = tk.Tk()
    RelationalAlgebraDemo(root)
    root.mainloop()


if __name__ == "__main__":
    main()
