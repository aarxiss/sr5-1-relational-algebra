"""Перевіряє запуск SQL-виразів з прикладу на тестовій БД."""

import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
QUERIES = {
    "selection": ("SELECT learner_id, full_name, cohort FROM Learners WHERE cohort='ТЦР-31' ORDER BY learner_id", 3),
    "projection": ("SELECT DISTINCT cohort FROM Learners ORDER BY cohort", 2),
    "rename": ("SELECT learner_id AS student_code, full_name AS student_name FROM Learners ORDER BY learner_id", 5),
    "union": ("SELECT learner_id, full_name FROM ExamA UNION SELECT learner_id, full_name FROM ExamB ORDER BY learner_id", 4),
    "intersection": ("SELECT learner_id, full_name FROM ExamA INTERSECT SELECT learner_id, full_name FROM ExamB ORDER BY learner_id", 2),
    "difference": ("SELECT learner_id, full_name FROM ExamA EXCEPT SELECT learner_id, full_name FROM ExamB ORDER BY learner_id", 1),
    "product": ("SELECT learner_id, course_id FROM Learners CROSS JOIN Courses LIMIT 6", 6),
    "join": ("SELECT l.learner_id, c.course_id, e.grade FROM Enrollment e JOIN Learners l ON l.learner_id=e.learner_id JOIN Courses c ON c.course_id=e.course_id ORDER BY l.learner_id,c.course_id", 10),
    "division": ("SELECT l.learner_id FROM Learners l WHERE NOT EXISTS (SELECT 1 FROM RequiredCourses r WHERE NOT EXISTS (SELECT 1 FROM Enrollment e WHERE e.learner_id=l.learner_id AND e.course_id=r.course_id)) ORDER BY l.learner_id", 3),
}

connection = sqlite3.connect(":memory:")
connection.executescript((ROOT / "schema.sql").read_text(encoding="utf-8"))
for name, (sql, expected_count) in QUERIES.items():
    rows = connection.execute(sql).fetchall()
    if len(rows) != expected_count:
        raise SystemExit(f"{name}: очікувалося {expected_count}, отримано {len(rows)}")
    print(f"{name}: {len(rows)} рядків — OK")
print("Усі SQL-вирази виконано успішно.")
