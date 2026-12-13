from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "СР_5.1_Реляційна_алгебра.pdf"
FONT = Path(r"C:\Windows\Fonts\times.ttf")
FONT_BOLD = Path(r"C:\Windows\Fonts\timesbd.ttf")
FONT_MONO = Path(r"C:\Windows\Fonts\cour.ttf")
pdfmetrics.registerFont(TTFont("Times", str(FONT)))
pdfmetrics.registerFont(TTFont("Times-Bold", str(FONT_BOLD)))
pdfmetrics.registerFont(TTFont("CourierNew", str(FONT_MONO)))

doc = SimpleDocTemplate(
    str(OUT), pagesize=A4, rightMargin=2.0 * cm, leftMargin=3.0 * cm,
    topMargin=2.0 * cm, bottomMargin=2.0 * cm,
    title="СР 5.1. Реляційна алгебра як формальна основа реляційних баз даних",
    author="Греца М.О.",
)
styles = getSampleStyleSheet()
body = ParagraphStyle(
    "BodyUA", fontName="Times", fontSize=14, leading=21,
    alignment=TA_JUSTIFY, firstLineIndent=1.25 * cm,
    textColor=colors.black, spaceAfter=6,
)
plain = ParagraphStyle("PlainUA", parent=body, firstLineIndent=0, alignment=TA_LEFT)
center = ParagraphStyle("CenterUA", parent=plain, alignment=TA_CENTER, leading=21)
title = ParagraphStyle("TitleUA", parent=center, fontName="Times-Bold", fontSize=14, leading=21)
heading = ParagraphStyle("HeadingUA", parent=plain, fontName="Times-Bold", fontSize=14, leading=21, spaceBefore=8, spaceAfter=5)
code = ParagraphStyle("CodeUA", parent=plain, fontName="CourierNew", fontSize=12, leading=15, leftIndent=0, rightIndent=0)
caption = ParagraphStyle("CaptionUA", parent=center, fontName="Times", fontSize=14, leading=21, spaceBefore=4, textColor=colors.black)

story = []
story.extend([Spacer(1, 1.3 * cm), Paragraph("ДЕРЖАВНИЙ УНІВЕРСИТЕТ<br/>ІНФОРМАЦІЙНО-КОМУНІКАЦІЙНИХ ТЕХНОЛОГІЙ", center), Spacer(1, 0.4 * cm), Paragraph("Курс: «Технології проектування та адміністрування баз даних та сховищ даних»", center), Spacer(1, 3.3 * cm), Paragraph("ЗВІТ", title), Paragraph("до самостійної роботи 5.1", title), Spacer(1, 0.4 * cm), Paragraph("«Реляційна алгебра як формальна основа<br/>реляційних баз даних»", title), Spacer(1, 3.2 * cm), Paragraph("Виконав: студент групи ТЦР-31<br/>Греца М.О.", center), Spacer(1, 0.5 * cm), Paragraph("Перевірила: Гордієнко Катерина Олександрівна", center), Spacer(1, 3 * cm), Paragraph("2026", center), PageBreak()])

story += [Paragraph("Мета роботи", heading), Paragraph("Розглянути основні операції реляційної алгебри та зіставити їх із конструкціями SQL на прикладах запитів до навчальної реляційної бази даних.", body), Paragraph("Хід роботи", heading), Paragraph("Реляційна алгебра — процедурна система операцій над відношеннями. Результатом кожної операції є нове відношення. Для демонстрації створено таблиці Learners, Courses, Enrollment, RequiredCourses, ExamA та ExamB. Запити виконуються над локальною БД SQLite.", body)]

matrix = [
    ["Операція", "Позначення", "Відповідник SQL"],
    ["Вибірка", "σ умова (R)", "SELECT … FROM R WHERE умова"],
    ["Проєкція", "π атрибути (R)", "SELECT DISTINCT атрибути FROM R"],
    ["Перейменування", "ρ нові назви (R)", "AS для стовпця або таблиці"],
    ["Об'єднання", "R UNION S", "UNION"],
    ["Перетин", "R ∩ S", "INTERSECT"],
    ["Різниця", "R − S", "EXCEPT (у Oracle — MINUS)"],
    ["Декартів добуток", "R × S", "CROSS JOIN"],
    ["З'єднання", "R JOIN (умова) S", "JOIN … ON"],
    ["Ділення", "R ÷ S", "NOT EXISTS / GROUP BY … HAVING"],
]
table_data = [[Paragraph(f"<b>{c}</b>" if i == 0 else c, plain) for c in row] for i, row in enumerate(matrix)]
t = Table(table_data, colWidths=[3.2 * cm, 4.2 * cm, 8.0 * cm], repeatRows=1)
t.setStyle(TableStyle([
    ("FONTNAME", (0,0), (-1,-1), "Times"), ("FONTSIZE", (0,0), (-1,-1), 12),
    ("LEADING", (0,0), (-1,-1), 14), ("TEXTCOLOR", (0,0), (-1,-1), colors.black),
    ("GRID", (0,0), (-1,-1), 0.5, colors.black), ("VALIGN", (0,0), (-1,-1), "TOP"),
    ("BACKGROUND", (0,0), (-1,-1), colors.white), ("LEFTPADDING", (0,0), (-1,-1), 5),
    ("RIGHTPADDING", (0,0), (-1,-1), 5), ("TOPPADDING", (0,0), (-1,-1), 4),
    ("BOTTOMPADDING", (0,0), (-1,-1), 4),
]))
story += [t, Spacer(1, 8), Paragraph("У реляційній алгебрі відношення трактуються як множини. SQL за замовчуванням може зберігати дублікати, тому для проєкції використано DISTINCT. Оператори UNION, INTERSECT та EXCEPT застосовують множинну семантику й вимагають сумісних за кількістю та типами стовпців результатів.", body), Paragraph("Для ділення прямого оператора в стандартному SQL немає. У прикладі воно реалізоване подвійним NOT EXISTS: вибираються студенти, для яких не існує обов'язкового курсу без відповідного запису в Enrollment.", body), Paragraph("Перевірка запитів", heading), Paragraph("Файл verify_demo.py виконує кожен запит і порівнює кількість отриманих рядків із контрольними значеннями. Інтерфейс demo_app.py показує реляційний вираз, текст SQL і таблицю результату.", body), Paragraph("SQL-приклад: вибірка та проєкція", heading), Paragraph("SELECT learner_id, full_name, cohort<br/>FROM Learners<br/>WHERE cohort = 'ТЦР-31';<br/><br/>SELECT DISTINCT cohort<br/>FROM Learners;", code), Paragraph("SQL-приклад: реляційне ділення", heading), Paragraph("SELECT l.learner_id, l.full_name<br/>FROM Learners AS l<br/>WHERE NOT EXISTS (<br/>&nbsp;&nbsp;SELECT 1 FROM RequiredCourses AS r<br/>&nbsp;&nbsp;WHERE NOT EXISTS (<br/>&nbsp;&nbsp;&nbsp;&nbsp;SELECT 1 FROM Enrollment AS e<br/>&nbsp;&nbsp;&nbsp;&nbsp;WHERE e.learner_id = l.learner_id<br/>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;AND e.course_id = r.course_id<br/>&nbsp;&nbsp;)<br/>) ORDER BY l.learner_id;", code), PageBreak()]

names = ["selection", "projection", "rename", "union", "intersection", "difference", "product", "join", "division"]
captions = ["Вибірка рядків за умовою належності до групи ТЦР-31.", "Проєкція стовпця cohort із видаленням повторів через DISTINCT.", "Перейменування атрибутів результату за допомогою AS.", "Об'єднання сумісних результатів ExamA та ExamB оператором UNION.", "Перетин наборів ExamA та ExamB оператором INTERSECT.", "Різниця ExamA − ExamB за допомогою EXCEPT.", "Декартів добуток Learners × Courses, у вікні показано перші шість рядків.", "З'єднання записів Enrollment із таблицями студентів і дисциплін.", "Ділення Enrollment на RequiredCourses, реалізоване вкладеним NOT EXISTS."]
for i, name in enumerate(names):
    image_path = ROOT / "screenshots" / f"{name}.png"
    if image_path.exists():
        img = Image(str(image_path), width=15.3*cm, height=10.45*cm)
        story.append(KeepTogether([img, Paragraph(f"Рисунок {i+1} – {captions[i]}", caption)]))
        if i < len(names) - 1:
            story.append(PageBreak())

story += [PageBreak(), Paragraph("Висновки", heading), Paragraph("Для дев'яти операцій реляційної алгебри зіставлено SQL-конструкції та виконано демонстраційні запити в SQLite. Перевірка підтвердила очікувані результати: вибірка — 3 рядки, проєкція — 2, перейменування — 5, об'єднання — 4, перетин — 2, різниця — 1, обмежений декартів добуток — 6, з'єднання — 10, ділення — 3. Для операцій множин використано DISTINCT/UNION/INTERSECT/EXCEPT, для ділення — подвійний NOT EXISTS.", body), Paragraph("Використані матеріали", heading), Paragraph("1. Конспект лекцій з дисципліни «Технології проектування та адміністрування баз даних та сховищ даних», матеріали курсу Google Classroom.<br/>2. Навчальні матеріали за посиланнями, доданими до завдання в Google Classroom.<br/>3. SQLite Documentation: SELECT та compound SELECT statements.", plain)]

def footer(canvas, document):
    canvas.saveState()
    canvas.setFont("Times", 14)
    canvas.setFillColor(colors.black)
    canvas.drawCentredString(A4[0] / 2, 1.1 * cm, str(document.page))
    canvas.restoreState()

doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUT)
