# -*- coding: utf-8 -*-
"""
Генерация исполнительных схем (3 листа А3) в формате DXF по оформлению ГОСТ.

Исходные данные: три рукописных эскиза «Исполнительная схема 1/2/3» (PDF-сканы).
Расшифровка геометрии и размеров выполнена по эскизам и сверена с ранее
загруженными в репозиторий файлами:

  Лист 1 — План кровли 84,5 x 16,5 м, вент. шахты 1,8x2,4 м (12 шт),
           выход на кровлю, кровельный пирог (7 слоёв).
  Лист 2 — Разрез крыльца: ступени 3x(150x300), ж/б плита t=250,
           кровельный пирог (10/3/5/40/20/0,8/керамзит) + план крыльца.
  Лист 3 — План помещения (кабинет) 13,7 x 4,0 м, S = 54,8 м2, высота 4400 мм.

!!! ЭЛЕМЕНТЫ, НЕРАЗБОРЧИВЫЕ НА ЭСКИЗАХ (помечены "НРАЗБ") — не угадываются,
    а фиксируются примечаниями на чертеже и в комментариях:
  * толщина слоя керамзита (лист 1, слой 6) — на эскизе не читается;
  * толщина существующего утеплителя из пенополистирола (лист 1, слой 5) — не читается;
  * расход/толщина битумного праймера (лист 1, слой 3) — не читается;
  * габарит "900" на эскизе листа 2 не сходится со ступенями 3x150=450 — опущен;
  * контур выхода на кровлю (лист 1) — без размеров, на эскизе размеры не проставлены.

Оформление по ГОСТ:
  - формат А3 (420x297), рамка: поле слева 20 мм, остальные 5 мм (ГОСТ 2.301);
  - рамка и основная надпись 185x55 — точная копия рамки образца
    «ВК армирование.sv_ — Лист1.pdf» (см. докстринг draw_frame);
  - сплошная основная линия — 0,6 мм; размерные/выносные — сплошные тонкие 0,2 мм;
  - осевые линии — штрихпунктирные тонкие;
  - шрифт текстов и размеров — isocpeur (ГОСТ 2.304 / ISO 3098);
  - размеры проставлены настоящими DIMENSION-примитивами (линейные и угловые).

Запуск:  python3 generate_gost_dxf.py
Результат: 3 файла DXF рядом со скриптом.
"""

import os

import ezdxf
from ezdxf.enums import TextEntityAlignment

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# Параметры оформления (ГОСТ)
# ---------------------------------------------------------------------------
# Формат и поля взяты из образца «ВК армирование.sv_ — Лист1.pdf»:
# лист А3 альбомный 420x297 мм, рамка с полями: слева 20 мм, остальные 5 мм.
A3_W, A3_H = 420.0, 297.0
FRAME_L, FRAME_M = 20.0, 5.0
LW_MAIN = 60                       # 0,6 мм  (в 1/100 мм) — сплошная основная
LW_THIN = 20                       # 0,2 мм  — сплошная тонкая
FONT = "isocpeur.ttf"              # чертёжный шрифт

# Слои
L_OSNOV = "OSNOVNAYA"      # сплошная основная, 0,6 мм
L_TONK = "TONKAYA"         # сплошная тонкая, 0,2 мм (в т.ч. выносные)
L_RAZM = "RAZMERNAYA"      # размерные линии, 0,2 мм
L_OSEV = "OSEVAYA"         # осевые, штрихпунктирная тонкая
L_RAMKA = "RAMKA"          # рамка и основная надпись, 0,6 мм
L_SHTRIH = "SHTRIH"        # штриховка разрезов, 0,2 мм


# ---------------------------------------------------------------------------
# Вспомогательные построения
# ---------------------------------------------------------------------------
def new_document():
    """Создание документа R2010 с базовой настройкой (типы линий, стили)."""
    doc = ezdxf.new("R2010", setup=True)
    doc.header["$INSUNITS"] = 4          # единицы чертежа — миллиметры
    doc.header["$LWDISPLAY"] = 1         # показывать веса линий
    doc.header["$TEXTSIZE"] = 3.5
    doc.header["$LTSCALE"] = 1.0

    # Слои; веса линий задаются в сотых долях мм
    doc.layers.add(L_OSNOV, color=7, lineweight=LW_MAIN)
    doc.layers.add(L_TONK, color=7, lineweight=LW_THIN)
    doc.layers.add(L_RAZM, color=7, lineweight=LW_THIN)
    doc.layers.add(L_OSEV, color=7, lineweight=LW_THIN)
    doc.layers.add(L_RAMKA, color=7, lineweight=LW_MAIN)
    doc.layers.add(L_SHTRIH, color=8, lineweight=LW_THIN)

    # Штрихпунктирная (осевая) линия: штрих 20, пробел 5, штрих 5, пробел 5
    if "OSEV" not in doc.linetypes:
        doc.linetypes.add("OSEV", pattern=[35.0, 20.0, -5.0, 5.0, -5.0])
    doc.layers.get(L_OSEV).dxf.linetype = "OSEV"

    # Текстовые стили — шрифт по образцу «ВК армирование» (PDF):
    # основной текст — ISOCPEUR, заголовки — ISOCPEUR Italic.
    style = doc.styles.add("GOST", font=FONT)
    style.set_extended_font_data("ISOCPEUR")
    style_i = doc.styles.add("GOST-ITALIC", font=FONT)
    style_i.set_extended_font_data("ISOCPEUR", italic=True)

    # Размерный стиль по ГОСТ: текст 3,5 над линией, стрелка 2,5,
    # вынос за размерную линию 1,3, зазор текста 0,8, без дробной части.
    ds = doc.dimstyles.new("GOST")
    ds.dxf.dimtxsty = "GOST"
    ds.dxf.dimtxt = 3.5
    ds.dxf.dimasz = 2.5
    ds.dxf.dimexe = 1.3
    ds.dxf.dimexo = 0.0
    ds.dxf.dimgap = 0.8
    ds.dxf.dimdec = 0
    ds.dxf.dimtad = 1
    ds.dxf.dimtih = 0
    ds.dxf.dimtoh = 0
    ds.dxf.dimclrd = 7
    ds.dxf.dimclre = 7
    ds.dxf.dimclrt = 7
    return doc


def lin_dim(msp, p1, p2, base, fac=1.0, angle=0.0, text=None):
    """Линейный размер (DIMENSION). fac — множитель масштаба:
    измеренная длина * fac = фактический размер в мм натуры."""
    dim = msp.add_linear_dim(
        base=base, p1=p1, p2=p2, angle=angle,
        text=text if text is not None else "<>",
        dimstyle="GOST", override={"dimlfac": fac},
        dxfattribs={"layer": L_RAZM},
    )
    dim.render()


def ang_dim(msp, vertex, dir1, dir2, base, location):
    """Угловой размер между двумя направлениями из вершины (в градусах)."""
    p1 = (vertex[0] + dir1[0], vertex[1] + dir1[1])
    p2 = (vertex[0] + dir2[0], vertex[1] + dir2[1])
    dim = msp.add_angular_dim_2l(
        base=base, line1=(vertex, p1), line2=(vertex, p2),
        location=location, dimstyle="GOST",
        override={"dimlfac": 1.0},
        dxfattribs={"layer": L_RAZM},
    )
    dim.render()


def axis_line(msp, p1, p2):
    """Осевая линия — штрихпунктирная тонкая."""
    msp.add_line(p1, p2, dxfattribs={"layer": L_OSEV})


def text(msp, s, x, y, h=2.5, align=TextEntityAlignment.LEFT, layer=L_TONK,
         style="GOST"):
    """Текст; для заголовков передаётся style=\"GOST-ITALIC\" (ISOCPEUR Italic,
    как в образце)."""
    t = msp.add_text(s, dxfattribs={"style": style, "height": h, "layer": layer})
    t.set_placement((x, y), align=align)
    return t


def rect(msp, x1, y1, x2, y2, layer=L_OSNOV):
    """Замкнутый контур прямоугольника (основной линией по умолчанию)."""
    msp.add_lwpolyline(
        [(x1, y1), (x2, y1), (x2, y2), (x1, y2)],
        close=True, dxfattribs={"layer": layer},
    )


def hatch(msp, pts, pattern, scale=1.0):
    """Штриховка замкнутого контура (для разрезов)."""
    h = msp.add_hatch(dxfattribs={"layer": L_SHTRIH})
    h.set_pattern_fill(pattern, scale=scale)
    h.paths.add_polyline_path(pts, is_closed=True)


def leader(msp, p_from, p_to, layer=L_TONK):
    """Выносочная линия (тонкая)."""
    msp.add_line(p_from, p_to, dxfattribs={"layer": layer})


def break_line(msp, x, y1, y2, layer=L_OSNOV):
    """Линия обрыва (зигзаг) — для укороченного изображения длинной плиты."""
    n = 6
    step = (y2 - y1) / n
    pts = [(x, y1)]
    for i in range(n):
        dx = 2.0 if i % 2 == 0 else -2.0
        pts.append((x + dx, y1 + step * (i + 0.5)))
    pts.append((x, y2))
    msp.add_lwpolyline(pts, dxfattribs={"layer": layer})


# ---------------------------------------------------------------------------
# Рамка А3 и основная надпись (ГОСТ 2.104, форма 1, упрощённо)
# ---------------------------------------------------------------------------
def draw_frame(msp, name_lines, org, addr, code, scale_txt, customer,
               obj_short, sheet_no=1):
    """
    Рамка листа — точная копия рамки из образца
    «ВК армирование.sv_ — Лист1.pdf» (A3 альбомный 420x297).
    Координаты линий и текстов сняты с векторной геометрии PDF и переведены
    из визуальных мм (y вниз от верха листа) в координаты DXF
    (y вверх от низа листа): y_dxf = 297 - y_vis.

    Состав рамки образца:
      * внутренняя рамка: x 20..415, y 5..292 (поля 20 мм слева, 5 мм с
        остальных сторон — измерено по образцу);
      * основная надпись 185x55 мм: x 230..415, y 5..60 (DXF);
      * надписи серии над полем чертежа справа сверху:
        «Исполнительная схема №N» (ISOCPEUR Italic ~7 мм, в образце №1) и
        строка описания (~3,5 мм) на x=160 (в образце: «Вертикальные
        конструкции на отм +4,100. Армирование»).

    НЕ копируется (содержимое чертежа образца, а не рамки):
      * сетка линий y 47.6..144.1 (vis) — сквозь неё проходят оси колонн
        образца с шагом ~30 мм, это геометрия чертежа образца;
      * левая таблица x 190.8..230.2 (vis) — ведомость армирования образца;
      * таблички/линейки над основной надписью (vis y 225..235).

    НРАЗБ / не переносится (в образце не читается однозначно или относится
    только к образцу — не угадываем):
      * шифр в верхней строке основной надписи (похоже на
        «СК220-250В2-ИИ-Км1.2В») — в ячейку записывается шифр нашего
        документа (code);
      * фирменный блок «РРЗ АР-строй»(?) в ячейке x 365..415, y 10..15 —
        ячейка оставлена пустой;
      * фамилии подписантов «Паникин А.В.», «Акимов А.А.» — принадлежат
        образцу; ячейки фамилий/подписей/дат оставлены пустыми (заполняются
        при выпуске), наименования должностей из образца сохранены;
      * ссылка «к акту №1-АВК/2 от 05.09.2026г.» — относится к образцу.
    """
    rect(msp, 0, 0, A3_W, A3_H, layer=L_TONK)      # контур листа
    fx1, fy1 = FRAME_L, FRAME_M
    fx2, fy2 = A3_W - FRAME_M, A3_H - FRAME_M
    rect(msp, fx1, fy1, fx2, fy2, layer=L_RAMKA)   # внутренняя рамка 20/5

    # ----- Надписи серии над полем чертежа (справа сверху, как в образце) --
    text(msp, "Исполнительная схема №%d" % sheet_no, 310.0, 283.0, h=6.5,
         style="GOST-ITALIC")
    text(msp, name_lines[1], 160.0, 271.0, h=3.5)

    # ----- Основная надпись 185x55: точные линии образца --------------------
    rect(msp, 230.0, 5.0, 415.0, 60.0, layer=L_RAMKA)

    def hline(x1, x2, y):
        msp.add_line((x1, y), (x2, y), dxfattribs={"layer": L_RAMKA})

    def vline(x, y1, y2):
        msp.add_line((x, y1), (x, y2), dxfattribs={"layer": L_RAMKA})

    # Левая часть (x 230..295): 11 рядов по 5 мм (измерено по образцу)
    for yy in (10.0, 15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 45.0, 50.0, 55.0):
        hline(230.0, 295.0, yy)
    # Правая часть: горизонтальные линии y 20/35/50 на всю ширину зоны
    for yy in (20.0, 35.0, 50.0):
        hline(295.0, 415.0, yy)
    hline(365.0, 415.0, 30.0)
    # Вертикали левой части: x 240/260 — только y 35..60,
    # x 250/270/285/295 — на всю высоту (по образцу)
    for xx in (240.0, 260.0):
        vline(xx, 35.0, 60.0)
    for xx in (250.0, 270.0, 285.0, 295.0):
        vline(xx, 5.0, 60.0)
    # Вертикали правой части: x 365 (y 5..35), x 380/395 (y 20..35)
    vline(365.0, 5.0, 35.0)
    for xx in (380.0, 395.0):
        vline(xx, 20.0, 35.0)

    # ----- Графы основной надписи (заполнение) ------------------------------
    # Верхняя строка (y 50..60): обозначение документа; в образце НРАЗБ
    text(msp, code, 355.0, 52.5, h=5.0,
         align=TextEntityAlignment.MIDDLE_CENTER, style="GOST-ITALIC")
    # Зона объекта (y 35..50): 3 строки, как в образце
    text(msp, org, 297.0, 46.5, h=2.8)
    text(msp, addr, 297.0, 41.5, h=2.8)
    text(msp, "Заказчик: " + customer, 297.0, 36.5, h=2.8)
    # Заголовки таблицы изменений (строка y 35..40): как в образце
    for s, cx in zip(["Изм.", "Кол.уч.", "Лист", "№ докум.", "Подпись", "Дата"],
                     [235.0, 245.0, 255.0, 265.0, 277.5, 290.0]):
        text(msp, s, cx, 36.2, h=3.5,
             align=TextEntityAlignment.MIDDLE_CENTER, style="GOST-ITALIC")
    # Блок подписей (строки y 25..35): должности из образца; фамилии,
    # подписи и даты не переносятся (НРАЗБ / принадлежат образцу)
    text(msp, "Рук. объекта", 231.0, 31.2, h=2.3, style="GOST-ITALIC")
    text(msp, "Ген. директора", 231.0, 26.0, h=3.5, style="GOST-ITALIC")
    # Графа краткого наименования объекта (ячейка x 295..365, y 20..35)
    text(msp, obj_short, 330.0, 26.0, h=4.0,
         align=TextEntityAlignment.MIDDLE_CENTER, style="GOST-ITALIC")
    # Графы Стадия / Лист / Листов (колонки x 365..380/395/415)
    for s, cx in zip(["Стадия", "Лист", "Листов"], [372.5, 387.5, 405.0]):
        text(msp, s, cx, 31.2, h=3.5,
             align=TextEntityAlignment.MIDDLE_CENTER, style="GOST-ITALIC")
    for s, cx in zip(["ИС", "1", "1"], [372.5, 387.5, 405.0]):
        text(msp, s, cx, 23.5, h=4.6,
             align=TextEntityAlignment.MIDDLE_CENTER, style="GOST-ITALIC")
    # Наименование документа (ячейка x 295..365, y 5..20): 3 строки
    for i, s in enumerate(["Исполнительная схема №%d" % sheet_no,
                           name_lines[1], "М " + scale_txt]):
        text(msp, s, 297.0, 16.5 - 5.0 * i, h=4.0, style="GOST-ITALIC")


# ---------------------------------------------------------------------------
# ЛИСТ 1 — План кровли (М 1:250), узел вент. шахты (М 1:50),
#           фрагмент кровельного пирога (М 1:5)
# ---------------------------------------------------------------------------
def sheet1():
    doc = new_document()
    msp = doc.modelspace()

    draw_frame(
        msp,
        name_lines=["ИСПОЛНИТЕЛЬНАЯ СХЕМА КРОВЛИ", "ПЛАН КРОВЛИ"],
        org='ФГБНУ "НИИЭМ", г. Санкт-Петербург',
        addr="ул. Академика Павлова, д. 12, литер Д",
        code="ИС-КР-01",
        scale_txt="1:250",
        customer="ИП Гениевская О.П.",
        obj_short='ФГБНУ "НИИЭМ", СПб',
        sheet_no=1,
    )

    S = 1.0 / 250.0                 # масштаб плана М 1:250

    text(msp, "ПЛАН КРОВЛИ (М 1:250)", 25.0, 273.0, h=5.0, style="GOST-ITALIC")

    # План кровли: контур 84500x16500 мм, парапет толщиной 500 мм
    rx1, ry1 = 30.0, 150.0
    rx2 = rx1 + 84500.0 * S         # 338 мм
    ry2 = ry1 + 16500.0 * S         # 66 мм
    rect(msp, rx1, ry1, rx2, ry2)
    rect(msp, rx1 + 2.0, ry1 + 2.0, rx2 - 2.0, ry2 - 2.0)

    # Вент. шахты 1800x2400 (на эскизе показаны 2 из 12) с осевыми линиями
    sw, sh = 1800.0 * S, 2400.0 * S
    for sx in (120.0, 220.0):
        rect(msp, sx, ry2, sx + sw, ry2 + sh)
        axis_line(msp, (sx + sw / 2, ry2 - 3.0), (sx + sw / 2, ry2 + sh + 3.0))
        axis_line(msp, (sx - 3.0, ry2 + sh / 2), (sx + sw + 3.0, ry2 + sh / 2))
    text(msp, "ВЕНТ. ШАХТЫ (12 шт по кровле)", 150.0, 230.5, h=2.5)
    leader(msp, (223.6, ry2 + sh), (200.0, 231.5))

    # Выход на кровлю (НРАЗБ: размеры на эскизе не проставлены)
    rect(msp, 300.0, ry2, 308.0, ry2 + 10.0)
    text(msp, "ВЫХОД НА КРОВЛЮ*", 302.0, 230.5, h=2.5)
    leader(msp, (304.0, ry2 + 10.0), (318.0, 231.5))

    # Размеры плана: 84500 и 16500 (натурные мм)
    lin_dim(msp, (rx1, ry1), (rx2, ry1), (199.0, 142.0), fac=250.0)
    lin_dim(msp, (rx2, ry1), (rx2, ry2), (378.0, 183.0), fac=250.0, angle=90.0)

    # Узел вент. шахты М 1:50: 1800x2400 -> 36x48 мм, осевые, размеры, 90°
    nx1, ny1, nx2, ny2 = 255.0, 150.0, 291.0, 198.0
    rect(msp, nx1, ny1, nx2, ny2)
    axis_line(msp, ((nx1 + nx2) / 2, ny1 - 5.0), ((nx1 + nx2) / 2, ny2 + 5.0))
    axis_line(msp, (nx1 - 5.0, (ny1 + ny2) / 2), (nx2 + 5.0, (ny1 + ny2) / 2))
    text(msp, "УЗЕЛ ВЕНТ. ШАХТЫ (М 1:50)", 255.0, 205.0, h=3.5, style="GOST-ITALIC")
    lin_dim(msp, (nx1, ny1), (nx2, ny1), (273.0, 143.0), fac=50.0)
    lin_dim(msp, (nx2, ny1), (nx2, ny2), (297.0, 174.0), fac=50.0, angle=90.0)
    ang_dim(msp, (nx1, ny1), (12.0, 0.0), (0.0, 12.0),
            (nx1 + 5.0, ny1 + 5.0), (nx1 + 9.5, ny1 + 9.5))

    # Фрагмент кровельного пирога М 1:5 (снизу вверх)
    text(msp, "ФРАГМЕНТ КРОВЕЛЬНОГО ПИРОГА (М 1:5)", 25.0, 133.0, h=3.5,
         style="GOST-ITALIC")
    sx1, sx2 = 30.0, 150.0
    layers = [
        (38.0, 88.0, "ANSI31", "7. Ж/б плита t=250 мм"),
        (88.0, 108.0, "DOTS", "6. Керамзит (толщина НРАЗБ*)"),
        (108.0, 118.0, "ANSI37", "5. Утеплитель пенополистирол, сущ. (НРАЗБ*)"),
        (118.0, 126.0, "ANSI33", "4. Цем.-песч. стяжка 40 мм"),
        (126.0, 126.5, None, "3. Праймер битумный (НРАЗБ*)"),
        (126.5, 127.1, None, "2. Слой унифлекс ЭПП 3 мм"),
        (127.1, 128.1, None, "1. Слой изопласт ЭКП 5 мм"),
    ]
    for (ya, yb, pat, label) in layers:
        msp.add_line((sx1, ya), (sx2, ya), dxfattribs={"layer": L_OSNOV})
        msp.add_line((sx1, yb), (sx2, yb), dxfattribs={"layer": L_OSNOV})
        if pat:
            hatch(msp, [(sx1, ya), (sx2, ya), (sx2, yb), (sx1, yb)], pat,
                  scale=6.0 if pat == "ANSI31" else 2.0)
        ly = min(max((ya + yb) / 2, 60.0), 128.1)
        text(msp, label, 158.0, ly, h=2.2)
        leader(msp, (sx2, (ya + yb) / 2), (156.0, ly))
    lin_dim(msp, (sx1, 38.0), (sx1, 88.0), (25.0, 63.0), fac=5.0, angle=90.0)
    lin_dim(msp, (sx1, 118.0), (sx1, 126.0), (25.0, 122.0), fac=5.0, angle=90.0)
    text(msp, "* толщины слоёв 3, 5, 6 на эскизе не указаны/неразборчивы",
         158.0, 45.0, h=2.2)

    # Условные обозначения (с эскиза)
    text(msp, "УСЛОВНЫЕ ОБОЗНАЧЕНИЯ:", 25.0, 258.0, h=3.0, style="GOST-ITALIC")
    rect(msp, 26.0, 249.5, 30.0, 253.5, layer=L_TONK)
    text(msp, "— вент. шахта 1,8x2,4 = 4,3 м2; 12 шт = 51,6 м2", 34.0, 250.5, h=2.8)
    msp.add_line((26.0, 242.0), (30.0, 246.0), dxfattribs={"layer": L_TONK})
    msp.add_line((30.0, 242.0), (26.0, 246.0), dxfattribs={"layer": L_TONK})
    text(msp, "— выход на кровлю", 34.0, 242.5, h=2.8)
    text(msp, "S кровли = 84,5x16,5 = 1394,3 м2;  S чистой кровли = "
              "1395 - 51,6 - 60 = 1283,4 м2 (по эскизу)",
         25.0, 232.0, h=2.8)

    finish(doc, "ИС-1_План_кровли_А3_ГОСТ.dxf")
    return doc


# ---------------------------------------------------------------------------
# ЛИСТ 2 — Разрез крыльца (М 1:10) + план крыльца (М 1:100) + виды работ
# ---------------------------------------------------------------------------
def sheet2():
    doc = new_document()
    msp = doc.modelspace()

    draw_frame(
        msp,
        name_lines=["ИСПОЛНИТЕЛЬНАЯ СХЕМА", "РЕМОНТ КРЫЛЬЦА. РАЗРЕЗ"],
        org='ФГБНУ "НИИЭМ", г. Санкт-Петербург',
        addr="ул. Академика Павлова, д. 12, литер Д",
        code="ИС-КР-02",
        scale_txt="1:10; 1:100",
        customer="ИП Гениевская О.П.",
        obj_short='ФГБНУ "НИИЭМ", СПб',
        sheet_no=2,
    )

    text(msp, "РАЗРЕЗ КРЫЛЬЦА (М 1:10)", 25.0, 273.0, h=5.0, style="GOST-ITALIC")

    # Грунт (тонкая линия со штрихами); вид поднят на 15 мм, чтобы не
    # пересекать основную надпись 185x55 (x 230..415, y 5..60)
    msp.add_line((50.0, 75.0), (405.0, 75.0), dxfattribs={"layer": L_TONK})
    for gx in range(55, 400, 20):
        msp.add_line((gx, 75.0), (gx + 6.0, 70.0), dxfattribs={"layer": L_TONK})
    text(msp, "ГРУНТ", 394.0, 71.0, h=2.5)

    # Ступени 3x(150x300): подъём 15 мм, проступь 30 мм (М 1:10)
    steps = [(360.0, 75.0, 390.0, 90.0), (330.0, 90.0, 360.0, 105.0),
             (300.0, 105.0, 330.0, 120.0)]
    for (x1, y1, x2, y2) in steps:
        rect(msp, x1, y1, x2, y2)
        hatch(msp, [(x1, y1), (x2, y1), (x2, y2), (x1, y2)], "ANSI31", scale=4.0)
    text(msp, "СТУПЕНИ 3x(150x300)", 340.0, 126.0, h=2.5)

    # Ж/б плита t=250 мм, длина по эскизу 7400 (изображена с обрывом)
    slab_x1, slab_x2 = 60.0, 300.0
    rect(msp, slab_x1, 95.0, 170.0, 120.0)
    rect(msp, 190.0, 95.0, slab_x2, 120.0)
    break_line(msp, 180.0, 95.0, 120.0)
    hatch(msp, [(slab_x1, 95.0), (170.0, 95.0), (170.0, 120.0), (slab_x1, 120.0)],
          "ANSI31", scale=4.0)
    hatch(msp, [(190.0, 95.0), (slab_x2, 95.0), (slab_x2, 120.0), (190.0, 120.0)],
          "ANSI31", scale=4.0)

    # Кровельный пирог по плите (снизу вверх), М 1:10
    pie = [
        (120.0, 130.0, "DOTS", "Керамзит 100 мм"),
        (130.0, 130.1, None, "Профилированный лист 0,8 мм"),
        (130.1, 132.1, "ANSI37", "Стяжка ц/п (выравнивание) 20 мм"),
        (132.1, 136.1, "ANSI33", "Стяжка ц/п (покрытие) 40 мм"),
        (136.1, 136.6, None, "Слой изопласт ЭПП 5 мм"),
        (136.6, 136.9, None, "Слой унифлекс ЭПП 3 мм"),
        (136.9, 137.9, None, "Плитка t=10 мм"),
    ]
    msp.add_line((slab_x2, 120.0), (slab_x2, 137.9), dxfattribs={"layer": L_OSNOV})
    for k, (ya, yb, pat, label) in enumerate(pie):
        for yy in (ya, yb):
            msp.add_line((slab_x1, yy), (slab_x2, yy), dxfattribs={"layer": L_OSNOV})
        if pat:
            hatch(msp, [(slab_x1, ya), (slab_x2, ya), (slab_x2, yb), (slab_x1, yb)],
                  pat, scale=2.0)
        ly = 143.0 + 6.0 * k
        text(msp, label, 332.0, ly, h=2.2)
        leader(msp, (slab_x2, (ya + yb) / 2), (330.0, ly))

    # Размеры разреза: плита 250, длина 7400 (с обрывом), ступени, пирог
    lin_dim(msp, (slab_x1, 95.0), (slab_x1, 120.0), (52.0, 107.0), fac=10.0,
            angle=90.0, text="250")
    lin_dim(msp, (slab_x1, 95.0), (slab_x2, 95.0), (180.0, 65.0), fac=10.0,
            text="7400")
    lin_dim(msp, (390.0, 75.0), (390.0, 90.0), (397.0, 82.5), fac=10.0, angle=90.0)
    lin_dim(msp, (390.0, 90.0), (390.0, 105.0), (397.0, 97.5), fac=10.0, angle=90.0)
    lin_dim(msp, (390.0, 105.0), (390.0, 120.0), (397.0, 112.5), fac=10.0, angle=90.0)
    lin_dim(msp, (300.0, 120.0), (330.0, 120.0), (315.0, 125.0), fac=10.0)
    ang_dim(msp, (390.0, 90.0), (0.0, -12.0), (-12.0, 0.0),
            (394.5, 86.0), (398.5, 83.0))
    lin_dim(msp, (slab_x2, 120.0), (slab_x2, 130.0), (308.0, 125.0), fac=10.0,
            angle=90.0)
    lin_dim(msp, (slab_x2, 130.1), (slab_x2, 132.1), (314.0, 131.1), fac=10.0,
            angle=90.0)
    lin_dim(msp, (slab_x2, 132.1), (slab_x2, 136.1), (320.0, 134.1), fac=10.0,
            angle=90.0)
    lin_dim(msp, (slab_x2, 136.9), (slab_x2, 137.9), (326.0, 137.4), fac=10.0,
            angle=90.0, text="10")
    text(msp, "* толщина керамзита (100 мм) принята условно, НРАЗБ",
         60.0, 141.0, h=2.2)

    # Виды работ (с эскиза)
    text(msp, "ВИДЫ РАБОТ:", 60.0, 178.0, h=3.5, style="GOST-ITALIC")
    for i, s in enumerate(["1. Разборка ж/б плиты t=250 мм",
                           "2. Устройство ж/б плиты t=250 мм",
                           "3. Обмазочная гидроизоляция",
                           "4. Плитка t=10 мм"]):
        text(msp, s, 60.0, 171.0 - 6.0 * i, h=2.8)

    # План крыльца М 1:100 (верхний правый угол)
    text(msp, "ПЛАН КРЫЛЬЦА (М 1:100)", 260.0, 265.0, h=3.5, style="GOST-ITALIC")
    rect(msp, 270.0, 250.0, 344.0, 252.5)             # стена 7400x250
    rect(msp, 295.0, 237.5, 320.0, 250.0)             # крыльцо 2500
    msp.add_line((295.0, 242.5), (320.0, 242.5), dxfattribs={"layer": L_OSNOV})
    axis_line(msp, (264.0, 251.25), (350.0, 251.25))  # осевая стены
    lin_dim(msp, (270.0, 250.0), (344.0, 250.0), (307.0, 257.0), fac=100.0)
    lin_dim(msp, (295.0, 237.5), (320.0, 237.5), (307.5, 232.0), fac=100.0)
    lin_dim(msp, (320.0, 237.5), (320.0, 242.5), (327.0, 240.0), fac=100.0,
            angle=90.0)
    lin_dim(msp, (344.0, 250.0), (344.0, 252.5), (351.0, 251.25), fac=100.0,
            angle=90.0, text="250")
    ang_dim(msp, (295.0, 250.0), (12.0, 0.0), (0.0, -12.0),
            (299.5, 245.5), (303.5, 243.0))

    finish(doc, "ИС-2_Разрез_крыльца_А3_ГОСТ.dxf")
    return doc


# ---------------------------------------------------------------------------
# ЛИСТ 3 — План помещения «кабинет» (М 1:100)
# ---------------------------------------------------------------------------
def sheet3():
    doc = new_document()
    msp = doc.modelspace()

    draw_frame(
        msp,
        name_lines=["ИСПОЛНИТЕЛЬНАЯ СХЕМА", "ПЛАН ПОМЕЩЕНИЯ"],
        org='Институт экспериментальной медицины, ФГБНУ "НИИЭМ"',
        addr="г. Санкт-Петербург, ул. Академика Павлова, д. 12, литер Д",
        code="ИС-ПМ-03",
        scale_txt="1:100",
        customer="ИП Гениевская О.П.",
        obj_short='ФГБНУ "НИИЭМ", СПб',
        sheet_no=3,
    )

    text(msp, "ПЛАН ПОМЕЩЕНИЯ (М 1:100)", 25.0, 273.0, h=5.0, style="GOST-ITALIC")

    # Стены: внутренний габарит 13700x4000, толщина стен 200 мм
    ix1, iy1, ix2, iy2 = 40.0, 120.0, 177.0, 160.0
    t = 2.0
    # Наружный и внутренний контуры; в верхней стене — проём двери 800 мм
    msp.add_lwpolyline([(ix1 - t, iy1 - t), (ix2 + t, iy1 - t), (ix2 + t, iy2 + t),
                        (108.0, iy2 + t)], dxfattribs={"layer": L_OSNOV})
    msp.add_lwpolyline([(100.0, iy2 + t), (ix1 - t, iy2 + t), (ix1 - t, iy1 - t)],
                       close=True, dxfattribs={"layer": L_OSNOV})
    msp.add_lwpolyline([(ix1, iy1), (ix2, iy1), (ix2, iy2), (108.0, iy2)],
                       dxfattribs={"layer": L_OSNOV})
    msp.add_lwpolyline([(100.0, iy2), (ix1, iy2), (ix1, iy1)],
                       dxfattribs={"layer": L_OSNOV})

    # Дверь 800 мм: полотно и дуга открывания
    msp.add_line((100.0, iy2), (100.0, iy2 + 8.0), dxfattribs={"layer": L_TONK})
    msp.add_arc(center=(100.0, iy2), radius=8.0, start_angle=0.0, end_angle=90.0,
                dxfattribs={"layer": L_TONK})

    # Осевые линии стен (штрихпунктирные) с маркерами 1, 2
    axis_line(msp, (ix1 - t / 2, 110.0), (ix1 - t / 2, 170.0))
    axis_line(msp, (32.0, iy2 + t / 2), (190.0, iy2 + t / 2))
    msp.add_circle((ix1 - t / 2, 106.0), 4.0, dxfattribs={"layer": L_TONK})
    text(msp, "1", ix1 - t / 2, 106.0, h=2.5, align=TextEntityAlignment.MIDDLE_CENTER)
    msp.add_circle((28.0, iy2 + t / 2), 4.0, dxfattribs={"layer": L_TONK})
    text(msp, "2", 28.0, iy2 + t / 2, h=2.5, align=TextEntityAlignment.MIDDLE_CENTER)

    text(msp, "КАБИНЕТ", 108.0, 146.0, h=5.0, align=TextEntityAlignment.MIDDLE_CENTER,
         style="GOST-ITALIC")
    text(msp, "S = 54,8 м2", 108.0, 138.0, h=3.5, align=TextEntityAlignment.MIDDLE_CENTER)
    text(msp, "высота помещения 4400 мм", 108.0, 131.0, h=2.5,
         align=TextEntityAlignment.MIDDLE_CENTER)

    # Размеры: 13700, 4000, 200 (стена), 800 (дверь), угол 90°
    lin_dim(msp, (ix1, iy1), (ix2, iy1), (108.5, 112.0), fac=100.0)
    lin_dim(msp, (ix2, iy1), (ix2, iy2), (185.0, 140.0), fac=100.0, angle=90.0)
    lin_dim(msp, (ix1 - t, 130.0), (ix1, 130.0), (30.0, 136.0), fac=100.0,
            text="200")
    lin_dim(msp, (100.0, iy2 + t), (108.0, iy2 + t), (104.0, 172.0), fac=100.0)
    ang_dim(msp, (ix1, iy1), (12.0, 0.0), (0.0, 12.0),
            (ix1 + 5.0, iy1 + 5.0), (ix1 + 9.5, iy1 + 9.5))

    finish(doc, "ИС-3_План_помещения_А3_ГОСТ.dxf")
    return doc


# ---------------------------------------------------------------------------
def finish(doc, filename):
    """Запись DXF + контрольная проверка (аудит)."""
    doc.header["$EXTMIN"] = (0.0, 0.0, 0.0)
    doc.header["$EXTMAX"] = (A3_W, A3_H, 0.0)
    path = os.path.join(OUT_DIR, filename)
    doc.saveas(path)
    auditor = ezdxf.audit.Auditor(doc)
    auditor.run()
    status = "OK" if not auditor.errors and not auditor.fixes else \
        "errors=%s fixes=%s" % (auditor.errors, auditor.fixes)
    print("Сохранено: %s  (аудит: %s)" % (filename, status))


def sheet_template():
    """Шаблон листа: рамка А3 420x297 (поля 20/5 мм), основная надпись
    и стили ISOCPEUR/ISOCPEUR Italic — параметры взяты из образца
    «ВК армирование.sv_ — Лист1.pdf». Геометрия схем не наносится."""
    doc = new_document()
    msp = doc.modelspace()
    draw_frame(
        msp,
        name_lines=["ИСПОЛНИТЕЛЬНАЯ СХЕМА", "(НАИМЕНОВАНИЕ ДОКУМЕНТА)"],
        org='(ОРГАНИЗАЦИЯ)',
        addr="(АДРЕС ОБЪЕКТА)",
        code="ИС-XX-XX",
        scale_txt="1:X",
        customer="(ЗАКАЗЧИК)",
        obj_short="(ОБЪЕКТ)",
    )
    text(msp, "ШАБЛОН ЛИСТА А3 — рамка 420x297, поля 20/5 мм, шрифт ISOCPEUR",
         25.0, 273.0, h=5.0, style="GOST-ITALIC")
    finish(doc, "Шаблон_рамки_А3_ГОСТ.dxf")
    return doc


if __name__ == "__main__":
    sheet1()
    sheet2()
    sheet3()
    sheet_template()
    print("Готово: 3 листа схем + шаблон рамки (А3, ГОСТ, ISOCPEUR).")
