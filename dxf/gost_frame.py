# -*- coding: utf-8 -*-
"""
ОТДЕЛЬНЫЙ ФАЙЛ РАМКИ ЛИСТА (ГОСТ, А3).

Содержит всё оформление листа, взятое из образца
«ВК армирование.sv_ — Лист1.pdf»:

  * параметры оформления (слои, веса линий, шрифт isocpeur);
  * new_document() — создание документа R2010 со слоями, типами линий,
    текстовыми стилями GOST (ISOCPEUR) и GOST-ITALIC (ISOCPEUR Italic)
    и размерным стилем GOST;
  * text() / rect() — базовые построения;
  * draw_frame() — рамка листа: внутренняя рамка (поля 20/5 мм),
    основная надпись 185x55 и надписи серии «Исполнительная схема №N».

Геометрия листов (планы, разрезы, размеры) — в generate_gost_dxf.py,
который импортирует этот модуль.

Запуск:  python3 generate_gost_dxf.py
"""

import ezdxf
from ezdxf.enums import TextEntityAlignment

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
