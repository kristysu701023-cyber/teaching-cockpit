"""《夢的N次方》學習單 情3-1至3-2 兩頁現代版（學生版＋教師解答版）

沿用 build_emotion_v1.py 的版面工具（現代版範本、外粗內細雙線表頭、14pt 前言框、底部紙膠帶）。
題目與網站 units/g6-dream-power 一致，Kristy 2026-12-11 要求：學生少寫字，
改用勾選、填代號、連連看、填空比較表與短句型。
"""
import copy
import os
import shutil
import sys

import win32com.client
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import parse_xml
from docx.shared import Cm, Pt
from docx.table import Table

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_emotion_v1 as B  # noqa: E402

ICON = os.path.join(HERE, "dream_icon.png")  # Canva 免費元素：三顆氣球
UNIT = "夢的N次方"
TITLE = "夢的Ｎ次方"  # 標題用全形Ｎ，字寬才會一致

EMU_CHAR = 775000            # 與《情緒解方》四字標題相同的每字寬度
TITLE_CX = EMU_CHAR * 5
ICON_CY = 840000             # 約 2.3 cm 高
ICON_CX = int(ICON_CY * 300 / 500)
ICON_X = TITLE_CX + 200000   # 緊接在標題右側


def _resize(el, cx, cy=None, pos_x=None, pos_y=None):
    """調整 DrawingML 物件的寬高與位置（沿用 build_emotion_v1 的畫法，只改尺寸）"""
    WP = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"
    A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    for n in el.iter(WP + "extent", A + "ext"):
        n.set("cx", str(cx))
        if cy is not None:
            n.set("cy", str(cy))
    if pos_x is not None:
        el.find(f".//{WP}positionH/{WP}posOffset").text = str(pos_x)
    if pos_y is not None:
        el.find(f".//{WP}positionV/{WP}posOffset").text = str(pos_y)
    return el


def blank(n):
    return "＿" * n


def opt_grid(doc, rows, teacher, right=()):
    """選項表：□ 選項，教師版把正確選項改成紅色 ■"""
    cols = len(rows[0])
    w = B.FULL_W_CM / cols
    t = B.make_table(doc, len(rows), cols, [w] * cols, borders=True, sz=6, pad_v=22)
    k = 0
    for ri, r in enumerate(rows):
        B.row_height(t.rows[ri], 0.62)
        for ci, txt in enumerate(r):
            hit = teacher and k in right
            B.cell_text(t.cell(ri, ci), [("■ " if hit else "□ ", {"red": hit, "b": hit}), (txt, {"red": hit})], size=12, line=1.12)
            B.vcenter(t.cell(ri, ci))
            k += 1
    return t


def label_rows(doc, rows, teacher, label_w=4.6, h=0.82):
    """左邊標籤、右邊作答格（教師版填紅色參考答案）"""
    t = B.make_table(doc, len(rows), 2, [label_w, B.FULL_W_CM - label_w], borders=True, sz=8, pad_v=22, pad_h=80)
    for ri, (lb, sample) in enumerate(rows):
        B.row_height(t.rows[ri], h)
        B.set_cell_shading(t.cell(ri, 0), "FFF9EC")
        B.cell_text(t.cell(ri, 0), [(lb, {"b": True})], size=12, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.12)
        B.vcenter(t.cell(ri, 0))
        B.cell_text(t.cell(ri, 1), [(sample, {"red": True})] if teacher else "", size=12, line=1.12)
        B.vcenter(t.cell(ri, 1))
    return t


def build_doc(teacher=False):
    doc = Document(B.MODERN_TPL)
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(1.60)
    sec.top_margin, sec.bottom_margin = Cm(1.08), Cm(1.20)

    body = doc.element.body
    els = list(body.iterchildren())
    sect = els[-1]
    hdr_proto = copy.deepcopy(els[0])
    B.fix_header_double_borders(hdr_proto)
    for el in els[:-1]:
        body.remove(el)

    def header(page_no, code_str):
        hdr_el = copy.deepcopy(hdr_proto)
        sect.addprevious(hdr_el)
        ht = Table(hdr_el, doc)
        ht.alignment = WD_TABLE_ALIGNMENT.CENTER
        B.set_header_cell_str(ht.cell(0, 0), "學習領域")
        B.set_header_cell_str(ht.cell(0, 1), "情意發展")
        B.set_header_cell_str(ht.cell(0, 3), UNIT)
        B.set_header_cell_str(ht.cell(0, 5), code_str)
        B.set_header_cell_str(ht.cell(1, 0), "資優班")
        B.set_header_cell_str(ht.cell(2, 5), "")
        if teacher:
            p_t = ht.cell(2, 5).paragraphs[0]
            p_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
            B.add_runs(p_t, [("教師解答版", {"b": True, "red": True})], 12)
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.left_indent = pf.right_indent = Cm(0)
        pf.space_before = pf.space_after = Pt(0)
        pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        pf.line_spacing = Pt(74)
        p._element.get_or_add_pPr().append(parse_xml('<w:snapToGrid xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:val="0"/>'))
        r = p.add_run()
        r._r.append(_resize(B.make_modern_wordart_drawing(500 + page_no, TITLE), TITLE_CX))
        r._r.append(_resize(B.make_spot_icon_drawing(doc, 700 + page_no, ICON), ICON_CX, ICON_CY, pos_x=ICON_X, pos_y=0))
        r._r.append(B.make_washi_drawing(doc, 600 + page_no, top_pt=806.0))

    def intro(text, pad=28):
        box = B.make_table(doc, 1, 1, [B.FULL_W_CM], borders=True, sz=6, pad_v=pad)
        B.set_cell_shading(box.cell(0, 0), "FFF9EC")
        B.cell_text(box.cell(0, 0), text, size=B.INTRO_BOX_PT, line=1.18)

    H = lambda text, before=5: B.heading(doc, text, size=12.5, before=before, after=1.5)  # noqa: E731
    P = lambda parts, **kw: B.para(doc, parts, size=12, **kw)  # noqa: E731
    red = lambda s: (s, {"red": True, "b": True})  # noqa: E731

    # ===================== 第 1 頁（情 3-1）：菜市場裡的大夢想 =====================
    header(1, "情 3-1")
    intro("「夢的N次方」：一個夢想如果幫助了別人，被幫助的人又去幫助更多人，善的力量就會一次又一次相乘！"
          "臺東的陳樹菊阿嬤在市場賣菜，小時候家裡很窮，十三歲就賣菜養家；弟弟生病時，母校仁愛國小的師生募款幫助她們。"
          "長大後，她對自己很節省，卻把賣菜存下的錢捐出來幫助孩子。她相信「行善不能等」，想到就立刻行動。")

    H("一、阿嬤為什麼會想幫助需要幫忙的孩子？從她小時候的經歷勾選 2 個原因。")
    opt_grid(doc, [["她想上電視，讓大家都認識她", "小時候家裡很窮，吃過很多苦"],
                   ["弟弟生病時，母校的師生募款幫助她們", "她家裡很有錢，錢多到花不完"]], teacher, right=(1, 2))

    H("二、阿嬤發願做了哪些事？把代號填進對應年份的（　）裡。")
    P("Ⓐ 颱風吹壞圖書館，再捐 30 萬元重建", after=0.5)
    P("Ⓑ 捐 100 萬元給仁愛國小，成立急難救助金", after=0.5)
    P("Ⓒ 捐 450 萬元蓋的「陳樹菊圖書館」落成", after=2)
    yt = B.make_table(doc, 1, 3, [B.FULL_W_CM / 3] * 3, borders=True, sz=6, pad_v=26)
    B.row_height(yt.rows[0], 0.8)
    for ci, (yr, a) in enumerate([("1997 年", "Ⓑ"), ("2005 年", "Ⓒ"), ("2016 年", "Ⓐ")]):
        B.cell_text(yt.cell(0, ci), [(yr + "（", {"b": True}), red(a) if teacher else ("　　", {}), ("）", {"b": True})],
                    size=12.5, align=WD_ALIGN_PARAGRAPH.CENTER)
        B.vcenter(yt.cell(0, ci))

    H("三、阿嬤的故事裡，哪一件事最讓你感動？勾一件，再寫一句理由。")
    opt_grid(doc, [["只有幾張板凳，卻把賣菜的錢都捐出去", "長大後捐錢回報曾經幫過她的母校"],
                   ["圖書館被颱風吹壞，很多人一起幫忙重建", "說到做到：「行善不能等」"]], teacher)
    P([("因為", {"b": True}),
       red("（依學生勾選）例：她自己過得很辛苦，還是把錢留給需要的孩子。") if teacher else (blank(34), {})],
      before=6, after=0, line=1.6)
    if not teacher:
        P(blank(37), before=0, after=2, line=1.6)
    else:
        P("", before=0, after=2, line=1.6)

    H("四、阿嬤相信「行善不能等」。你有沒有一件想幫助別人、卻一直還沒開始的事？")
    P([("我想（勾一個）：", {"b": True})], after=1)
    opt_grid(doc, [["把看完的書送給需要的人", "教同學我拿手的功課"],
                   ["幫忙照顧班上的植物或小動物", "其他：＿＿＿＿＿＿＿＿＿＿"]], teacher)
    B.para(doc, "", size=6, after=0)
    label_rows(doc, [
        ("我可以先做的一小步是", "例：這個週末先挑出五本書，帶到班上的圖書角"),
    ], teacher, label_w=5.2, h=1.5)

    # ===================== 第 2 頁（情 3-2）：一枝筆、一雙耳朵、一座風車 =====================
    B.page_break(doc)
    header(2, "情 3-2")
    intro("馬拉拉在塔利班關閉女校時寫部落格發聲，被槍擊後仍替女孩爭取上學。"
          "黃裕翔從小看不見，靠耳朵和記憶練琴，成為鋼琴家。"
          "威廉因饑荒輟學，到圖書館看圖自學，用廢料做出風車點亮家鄉。", pad=20)

    H("一、馬拉拉的夢想是什麼？勾選一個。", before=3)
    opt_grid(doc, [["成為很有名的部落客", "得到諾貝爾和平獎"],
                   ["讓每個孩子，尤其是女孩，都能安心上學", "搬到英國過安全的生活"]], teacher, right=(2,))

    H("二、黃裕翔遇到的困難和他的做法：連連看。", before=3)
    lt = B.make_table(doc, 4, 3, [7.0, 3.8, 7.0], borders=False, pad_v=18)
    left = ["看不見五線譜", "一個人到臺北求學，想放棄", "被同學嘲笑", "第一次演戲"]
    right = ["選擇樂觀面對", "靠記憶練琴", "勇敢嘗試，入圍金馬獎", "在家人朋友鼓勵下堅持"]
    match = {0: "靠記憶練琴", 1: "在家人朋友鼓勵下堅持", 2: "選擇樂觀面對", 3: "勇敢嘗試，入圍金馬獎"}
    for ri in range(4):
        B.row_height(lt.rows[ri], 0.56)
        B.cell_text(lt.cell(ri, 0), left[ri] + "　●", size=12, align=WD_ALIGN_PARAGRAPH.RIGHT)
        B.cell_text(lt.cell(ri, 1), [red("→ " + match[ri])] if teacher else "", size=9, align=WD_ALIGN_PARAGRAPH.CENTER)
        B.cell_text(lt.cell(ri, 2), "●　" + right[ri], size=12)
        for ci in range(3):
            B.vcenter(lt.cell(ri, ci))

    H("三、馬拉拉與馭風男孩威廉：下面是誰的經歷？在正確的格子打 ✔。", before=3)
    cw = 2.5
    ct = B.make_table(doc, 9, 4, [B.FULL_W_CM - 3 * cw, cw, cw, cw], borders=True, sz=6, pad_v=10)
    items = [("住在非洲的馬拉威", 1), ("曾經沒辦法上學", 3), ("塔利班不准女生讀書", 0), ("因為饑荒繳不起學費而輟學", 1),
             ("用一枝筆替女孩發聲", 0), ("用廢料做出一座風車", 1), ("沒有放棄學習，讓很多人的生活變好", 3), ("得到諾貝爾和平獎", 0)]
    for ci, s in enumerate(("經歷", "馬拉拉", "威廉", "兩人都是")):
        B.set_cell_shading(ct.cell(0, ci), "F2EFE9")
        B.cell_text(ct.cell(0, ci), [(s, {"b": True})], size=12, align=WD_ALIGN_PARAGRAPH.CENTER)
        B.vcenter(ct.cell(0, ci))
    B.row_height(ct.rows[0], 0.52)
    for ri, (txt, ans) in enumerate(items, start=1):
        B.row_height(ct.rows[ri], 0.55)
        B.cell_text(ct.cell(ri, 0), txt, size=12, line=1.1)
        B.vcenter(ct.cell(ri, 0))
        col = {0: 1, 1: 2, 3: 3}[ans]
        for ci in (1, 2, 3):
            B.cell_text(ct.cell(ri, ci), [red("✔")] if (teacher and ci == col) else "", size=12, align=WD_ALIGN_PARAGRAPH.CENTER)
            B.vcenter(ct.cell(ri, ci))
    H("四、★ 我的夢的N次方：把句子填完整。", before=3)
    label_rows(doc, [
        ("我的夢想是", "例：成為獸醫"),
        ("它可以幫助", "例：受傷生病的動物，還有擔心牠們的主人"),
        ("可能遇到的困難是", "例：要讀很多書，也會怕看到動物受傷"),
        ("我可以先跨出的第一步是", "例：每天讀一篇動物相關的文章，照顧好家裡的寵物"),
    ], teacher, label_w=5.2, h=0.72)

    return doc


def export_all(out_dir, desktop=None):
    os.makedirs(out_dir, exist_ok=True)
    jobs = []
    for is_t, suffix in [(False, "學生版"), (True, "教師解答版")]:
        name = f"情3-1至3-2_{UNIT}_{suffix}"
        docx_p = os.path.join(out_dir, name + ".docx")
        build_doc(teacher=is_t).save(docx_p)
        jobs.append((suffix, docx_p, os.path.join(out_dir, name + ".pdf")))
    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    try:
        for suffix, docx_p, pdf_p in jobs:
            d = word.Documents.Open(os.path.abspath(docx_p))
            d.Save()
            d.Repaginate()
            print(f"[{suffix}] Pages = {d.ComputeStatistics(2)} | {docx_p}")
            d.ExportAsFixedFormat(os.path.abspath(pdf_p), 17)
            d.Close(False)
    finally:
        word.Quit()
    if desktop:
        for _, docx_p, pdf_p in jobs:
            for f in (docx_p, pdf_p):
                shutil.copy2(f, desktop)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "_preview_dream")
    export_all(out, sys.argv[2] if len(sys.argv) > 2 else None)
