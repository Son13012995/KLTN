"""Editable paired-score plot for Table 4.6 of the thesis."""

from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Pt


PX = 9525
INK, BLUE, TEAL = '192D40', '335E7C', '367C79'
MUTED, LINE = '506579', 'D7E0E8'


def mark(sl, kind, x, y, width, height, fill):
    shape = sl.shapes.add_shape(kind, *(round(v * PX) for v in (x, y, width, height)))
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor.from_string(fill)
    shape.line.fill.background()
    return shape


def label(sl, value, x, y, width, height, size=24, color=INK, bold=False, center=False):
    shape = sl.shapes.add_textbox(*(round(v * PX) for v in (x, y, width, height)))
    frame = shape.text_frame
    frame.margin_top = frame.margin_bottom = frame.margin_left = frame.margin_right = 0
    frame.word_wrap = False
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    paragraph = frame.paragraphs[0]
    paragraph.text = value
    paragraph.font.name = 'Arial'
    paragraph.font.size = Pt(size * 0.75)
    paragraph.font.bold = bold
    paragraph.font.color.rgb = RGBColor.from_string(color)
    paragraph.alignment = PP_ALIGN.CENTER if center else PP_ALIGN.LEFT


def build(sl):
    """Compare the two final partitions on the same 493 labeled observations."""
    square, dot = MSO_SHAPE.RECTANGLE, MSO_SHAPE.OVAL
    mark(sl, dot, 54, 157, 18, 18, BLUE)
    label(sl, 'TSSC', 84, 143, 130, 46, 25, BLUE, True)
    mark(sl, square, 223, 157, 17, 17, TEAL)
    label(sl, 'TriG-LDA (ρ = 1)', 254, 143, 290, 46, 25, TEAL, True)
    label(sl, 'Điểm trung bình trên 493 clip, năm lần chạy', 660, 145, 570, 42, 23, MUTED)

    origin, width = 343, 833
    row_y = [270, 363, 456]
    for index in range(5):
        x = origin + index * width / 4
        mark(sl, square, x, 208, 1.2, 292, LINE)
        tick = f'{0.60 + 0.05 * index:.2f}'.replace('.', ',')
        label(sl, tick, x - 40, 504, 80, 35, 20, MUTED, center=True)

    rows = [
        ('Tính đồng nhất (h)', 0.72682, 0.66609),
        ('Tính đầy đủ (c)', 0.69914, 0.75567),
        ('V-measure', 0.71271, 0.70806),
    ]
    for (name, first, second), y in zip(rows, row_y):
        label(sl, name, 48, y - 25, 286, 50, 26, INK, True)
        xa, xb = (origin + (v - 0.60) * width / 0.20 for v in (first, second))
        mark(sl, square, min(xa, xb), y - 2, abs(xb - xa), 4, 'A7B8C5')
        for x, value, kind, color, offset in (
            (xa, first, dot, BLUE, -44),
            (xb, second, square, TEAL, 8),
        ):
            mark(sl, kind, x - 8, y - 8, 16, 16, color)
            label(sl, f'{value:.5f}'.replace('.', ','), x - 63, y + offset, 126,
                  32, 23, color, True, True)

    mark(sl, square, 48, 553, 1177, 1.5, LINE)
    label(sl, 'Các cụm của TSSC ít trộn lẫn các lớp hành vi hơn.', 48, 566, 1175, 34, 25, INK, True)
    label(sl, 'Với TriG-LDA, các clip thuộc cùng một lớp ít bị phân tán sang nhiều cụm hơn.', 48, 605, 1175, 34, 24, MUTED)
