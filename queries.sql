-- Вибірка: σ(cohort = 'ТЦР-31')(Learners)
SELECT learner_id, full_name, cohort
FROM Learners
WHERE cohort = 'ТЦР-31'
ORDER BY learner_id;

-- Проєкція на атрибут cohort: множинна семантика RA потребує DISTINCT.
SELECT DISTINCT cohort
FROM Learners
ORDER BY cohort;

-- Перейменування атрибутів у результаті запиту.
SELECT learner_id AS student_code, full_name AS student_name
FROM Learners
ORDER BY learner_id;

-- Об'єднання сумісних відношень.
SELECT learner_id, full_name FROM ExamA
UNION
SELECT learner_id, full_name FROM ExamB
ORDER BY learner_id;

-- Перетин сумісних відношень.
SELECT learner_id, full_name FROM ExamA
INTERSECT
SELECT learner_id, full_name FROM ExamB
ORDER BY learner_id;

-- Різниця сумісних відношень (SQLite EXCEPT; SQL Server також має EXCEPT,
-- Oracle використовує MINUS, MySQL зазвичай виражає різницю через NOT EXISTS).
SELECT learner_id, full_name FROM ExamA
EXCEPT
SELECT learner_id, full_name FROM ExamB
ORDER BY learner_id;

-- Декартів добуток. Показано перші шість рядків, повний результат має 15 рядків.
SELECT l.learner_id, l.full_name, c.course_id, c.title
FROM Learners AS l
CROSS JOIN Courses AS c
ORDER BY l.learner_id, c.course_id
LIMIT 6;

-- Екві-з'єднання трьох відношень.
SELECT l.full_name, c.title, e.grade
FROM Enrollment AS e
JOIN Learners AS l ON l.learner_id = e.learner_id
JOIN Courses AS c ON c.course_id = e.course_id
ORDER BY l.learner_id, c.course_id;

-- Ділення: учасники, записані на кожен курс із RequiredCourses.
SELECT l.learner_id, l.full_name
FROM Learners AS l
WHERE NOT EXISTS (
    SELECT 1
    FROM RequiredCourses AS r
    WHERE NOT EXISTS (
        SELECT 1
        FROM Enrollment AS e
        WHERE e.learner_id = l.learner_id
          AND e.course_id = r.course_id
    )
)
ORDER BY l.learner_id;
