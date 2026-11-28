"""Бриф заказчика в PDF (кнопка «Скачать бриф»).

Шрифт DejaVu Sans лежит рядом (fonts/) — в образе нет системных шрифтов,
а стандартные шрифты PDF не умеют кириллицу.
"""
from pathlib import Path

from django.utils import timezone
from fpdf import FPDF

FONTS = Path(__file__).resolve().parent / 'fonts'
INK = (17, 24, 39)
MUTED = (107, 114, 128)
LINE = (229, 231, 235)


class _BriefPDF(FPDF):
    def footer(self):
        self.set_y(-12)
        self.set_font('DejaVu', size=8)
        self.set_text_color(*MUTED)
        self.cell(0, 5, f'GeeksPro · стр. {self.page_no()} из {{nb}}', align='C')


def render_brief_pdf(project, brief, requirements_url='') -> bytes:
    pdf = _BriefPDF(format='A4')
    pdf.set_margins(18, 18, 18)
    pdf.set_auto_page_break(True, margin=18)
    pdf.add_font('DejaVu', '', str(FONTS / 'DejaVuSans.ttf'))
    pdf.add_font('DejaVu', 'B', str(FONTS / 'DejaVuSans-Bold.ttf'))
    pdf.set_title(f'Бриф — {project.name}')
    pdf.add_page()
    width = pdf.epw

    pdf.set_text_color(*INK)
    pdf.set_font('DejaVu', 'B', 17)
    pdf.multi_cell(width, 8, f'Бриф заказчика — {project.name}', align='L')
    pdf.ln(1)
    pdf.set_font('DejaVu', size=9.5)
    pdf.set_text_color(*MUTED)
    meta = []
    if getattr(project, 'client', None):
        meta.append(str(project.client))
    if brief.submitted_at:
        meta.append(f'заполнен {timezone.localtime(brief.submitted_at):%d.%m.%Y %H:%M}')
    if meta:
        pdf.multi_cell(width, 5, ' · '.join(meta), align='L')
    pdf.ln(3)

    rows = [(str(label), str(value).strip()) for label, value in brief.display_rows if value and str(value).strip()]
    if requirements_url:
        rows.append(('Готовое ТЗ / документация', requirements_url))
    for index, (label, value) in enumerate(rows):
        if index:
            pdf.ln(2)
        if pdf.get_y() > pdf.h - pdf.b_margin - 25:  # заголовок не остаётся внизу страницы без ответа
            pdf.add_page()
        pdf.set_draw_color(*LINE)
        pdf.line(pdf.l_margin, pdf.get_y(), pdf.l_margin + width, pdf.get_y())
        pdf.ln(3)
        pdf.set_font('DejaVu', 'B', 10.5)
        pdf.set_text_color(*INK)
        pdf.multi_cell(width, 5.5, label, align='L')
        pdf.ln(0.5)
        pdf.set_font('DejaVu', size=10.5)
        pdf.set_text_color(55, 65, 81)
        pdf.multi_cell(width, 5.5, value, align='L', link=value if value == requirements_url else '')
    if not rows:
        pdf.set_font('DejaVu', size=10.5)
        pdf.multi_cell(width, 5.5, 'Заказчик не заполнил ни одного поля.')
    return bytes(pdf.output())
