PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS RequiredCourses;
DROP TABLE IF EXISTS ExamA;
DROP TABLE IF EXISTS ExamB;
DROP TABLE IF EXISTS Enrollment;
DROP TABLE IF EXISTS Courses;
DROP TABLE IF EXISTS Learners;

CREATE TABLE Learners (
    learner_id INTEGER PRIMARY KEY,
    full_name TEXT NOT NULL,
    cohort TEXT NOT NULL
);

CREATE TABLE Courses (
    course_id INTEGER PRIMARY KEY,
    title TEXT NOT NULL
);

CREATE TABLE Enrollment (
    learner_id INTEGER NOT NULL REFERENCES Learners(learner_id),
    course_id INTEGER NOT NULL REFERENCES Courses(course_id),
    grade INTEGER NOT NULL CHECK (grade BETWEEN 0 AND 100),
    PRIMARY KEY (learner_id, course_id)
);

CREATE TABLE RequiredCourses (
    course_id INTEGER PRIMARY KEY REFERENCES Courses(course_id)
);

CREATE TABLE ExamA (
    learner_id INTEGER PRIMARY KEY,
    full_name TEXT NOT NULL
);

CREATE TABLE ExamB (
    learner_id INTEGER PRIMARY KEY,
    full_name TEXT NOT NULL
);

INSERT INTO Learners (learner_id, full_name, cohort) VALUES
    (101, 'Олена Коваль', 'ТЦР-31'),
    (102, 'Ігор Мельник', 'ТЦР-31'),
    (103, 'Марія Шевченко', 'ТЦР-32'),
    (104, 'Данило Бондар', 'ТЦР-31'),
    (105, 'Анна Лисенко', 'ТЦР-32');

INSERT INTO Courses (course_id, title) VALUES
    (1, 'Реляційна алгебра'),
    (2, 'SQL'),
    (3, 'Проєктування БД');

INSERT INTO Enrollment (learner_id, course_id, grade) VALUES
    (101, 1, 91), (101, 2, 88), (101, 3, 95),
    (102, 1, 78), (102, 2, 84),
    (103, 1, 89), (103, 3, 90),
    (104, 2, 73),
    (105, 1, 86), (105, 2, 82);

INSERT INTO RequiredCourses (course_id) VALUES (1), (2);

INSERT INTO ExamA (learner_id, full_name) VALUES
    (101, 'Олена Коваль'), (102, 'Ігор Мельник'), (103, 'Марія Шевченко');

INSERT INTO ExamB (learner_id, full_name) VALUES
    (102, 'Ігор Мельник'), (103, 'Марія Шевченко'), (104, 'Данило Бондар');
