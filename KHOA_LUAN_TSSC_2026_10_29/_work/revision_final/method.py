"""Editable PowerPoint illustrations for the final thesis presentation."""

from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Pt


PX = 9525
INK = '192D40'
BLUE = '335E7C'
TEAL = '367C79'
MUTED = '506579'
LIGHT = 'EDF3F8'
LINE = 'CBD7E1'
WHITE = 'FFFFFF'


def rect(sl, x, y, w, h, color):
    s = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, *(round(v * PX) for v in (x, y, w, h)))
    s.fill.solid()
    s.fill.fore_color.rgb = RGBColor.from_string(color)
    s.line.fill.background()
    return s


def label(sl, txt, x, y, w, h, size=24, color=INK, bold=False, center=False):
    s = sl.shapes.add_textbox(*(round(v * PX) for v in (x, y, w, h)))
    f = s.text_frame
    f.word_wrap = False
    f.margin_left = f.margin_right = f.margin_top = f.margin_bottom = 0
    f.vertical_anchor = MSO_ANCHOR.MIDDLE
    for i, line in enumerate(txt.split('\n')):
        p = f.paragraphs[0] if i == 0 else f.add_paragraph()
        p.text = line
        p.alignment = PP_ALIGN.CENTER if center else PP_ALIGN.LEFT
        p.font.name = 'Arial'
        p.font.size = Pt(.75 * size)
        p.font.color.rgb = RGBColor.from_string(color)
        p.font.bold = bold
        p.space_before = p.space_after = Pt(0)
    return s


def features(sl):
    label(sl, 'Mã của bốn lần xuất hiện theo thời gian', 48, 142, 680, 42, 25, BLUE, True)
    label(sl, 'Số đếm theo đoạn', 754, 142, 474, 42, 25, BLUE, True)
    label(sl, 'Trung điểm tương đối', 48, 220, 230, 32, 20, MUTED)
    for i, midpoint in enumerate(('0,125', '0,375', '0,625', '0,875')):
        label(sl, midpoint, 268 + 100*i, 220, 88, 32, 21, MUTED, center=True)
    for i, interval in enumerate(('Đầu', 'Giữa', 'Cuối')):
        x = 752 + 157*i
        label(sl, interval, x, 200, 145, 34, 23, BLUE, True, True)
        label(sl, 'A       B', x, 239, 145, 28, 21, MUTED, center=True)
    for j, (clip, words, counts) in enumerate((
        ('Clip P', 'AABB', ((1, 0), (1, 1), (0, 1))),
        ('Clip Q', 'BBAA', ((0, 1), (1, 1), (1, 0))),
    )):
        y = 280 + 86*j
        label(sl, clip, 48, y, 152, 60, 29, INK, True)
        for i, word in enumerate(words):
            x = 268 + 100*i
            rect(sl, x, y, 88, 60, BLUE if word == 'A' else TEAL)
            label(sl, word, x, y, 88, 60, 27, WHITE, True, True)
        for i, values in enumerate(counts):
            for k, value in enumerate(values):
                x = 752 + 157*i + 74*k
                rect(sl, x, y, 71, 60, LIGHT if value else 'F5F6F7')
                label(sl, str(value), x, y, 71, 60, 28, INK if value else MUTED, bool(value), True)
    rect(sl, 48, 478, 1170, 1.5, LINE)
    label(sl, 'Cả hai clip có 2 lần A và 2 lần B.', 48, 500, 1152, 40, 29, INK, True)
    label(sl, 'Sau khi chia ba đoạn, số đếm của P và Q khác nhau ở đoạn đầu và đoạn cuối.\nCác lần xuất hiện trong cùng một đoạn vẫn được cộng chung.', 48, 551, 1170, 80, 24, MUTED)


def protocol(sl):
    label(sl, 'Đối chứng trên toàn bộ 493 clip', 48, 149, 650, 48, 31, BLUE, True)
    label(sl, 'Mốc trong luận án Duckworth', 770, 149, 466, 48, 29, BLUE, True)
    rect(sl, 728, 155, 1.5, 453, LINE)
    label(sl, 'V-measure trung bình qua năm lần chạy', 48, 208, 651, 37, 24, MUTED)
    for i, (method, value) in enumerate((('Gibbs LDA tái lập', '0,61491'), ('TSSC ba phân đoạn', '0,71271'))):
        y = 280 + 82*i
        rect(sl, 48, y, 639, 66, LIGHT if i else 'F6F8FA')
        label(sl, method, 67, y, 368, 66, 25, INK, bool(i))
        label(sl, value, 468, y, 196, 66, 31, TEAL if i else INK, True, True)
    label(sl, 'Chênh lệch V-measure', 49, 486, 381, 50, 26, BLUE, True)
    label(sl, '+0,09780', 461, 478, 207, 63, 39, TEAL, True, True)
    label(sl, 'Ranh giới clip và K = 11 được cung cấp trước.', 48, 561, 640, 45, 23, MUTED)
    label(sl, 'V = 0,63', 770, 222, 450, 80, 54, INK, True)
    label(sl, '487 clip đạt ngưỡng xác suất\nchủ đề 0,3.', 770, 321, 440, 89, 27, INK)
    rect(sl, 770, 431, 440, 1.5, LINE)
    label(sl, 'Duckworth sử dụng 14 tâm vật thể\nhọc tự động. Quy tắc chọn clip khác\nvới phép đánh giá toàn tập.', 770, 461, 456, 141, 24, MUTED)


def build(sl, key):
    {'features': features, 'protocol': protocol}[key](sl)
