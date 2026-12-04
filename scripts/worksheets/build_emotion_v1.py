"""《情緒解方》學習單 情4-1至4-2 兩頁雙面現代版（學生版＋教師解答版）

規格：
- 採用原生現代 Word 2016+ (.docx) 架構（無相容模式，Word 編輯存檔標題絕不跑位或消失）
- 表頭外框四邊統一雙線（外粗內細：top/left/right=thinThickSmallGap, bottom=thickThinSmallGap），下方以一般段落承載標題與插圖（避免相鄰表格合併吃掉底線）
- 左右邊界 1.60 cm，內文每一行文字、所有表格與底部紙膠帶花邊皆與上方表頭（17.80 cm = 10092 dxa）100% 齊平
- 教材編號：第 1 頁「情 4-1」、第 2 頁「情 4-2」
- 大標題：華康POP1體W5(P)（不加粗體、細緻黑外框 0.6pt＋淡灰陰影），右側緊鄰 Kristy 指定之三色情緒表情點選插圖
- 前言說明框（FFF9EC 框框內說明文字）：放大為 14pt 標楷體（Kristy 規範：以後學習單框框內的說明文字要大一點）
"""
import copy
import os
import pathlib
import shutil

import win32com.client
from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import parse_xml
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from docx.table import Table
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
MODERN_TPL = os.path.join(HERE, "_cache", "性別平等_modern_template.docx")
ICON_KRISTY = os.path.join(HERE, "emotion_icon_kristy.png") if os.path.exists(os.path.join(HERE, "emotion_icon_kristy.png")) else os.path.join(HERE, "emotion_icon_kristy.jpg")
WASHI_PATH = os.path.join(HERE, "border_washi.jpg")

# 與現代版表頭 tblGrid (10092 dxa = 17.80 cm, 左右頁邊界各 1.60 cm) 100% 齊平
FULL_W_DXA = 10092
FULL_W_CM = FULL_W_DXA / 567.0
FULL_W_EMU = int(round(FULL_W_DXA * 635))  # 1 dxa = 635 EMU

FONT = "標楷體"
TITLE_FONT = "華康POP1體W5(P)"
INTRO_BOX_PT = 14  # 框框內說明文字統一放大為 14pt
RED = RGBColor(0xC0, 0x00, 0x00)


def style_run(run, size=12, bold=False, color=None):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = parse_xml('<w:rFonts xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>')
        rpr.insert(0, rfonts)
    for k in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(k), FONT)
    if color is not None:
        run.font.color.rgb = color


def fmt_par(p, before=0, after=2, line=1.20, align=None):
    pf = p.paragraph_format
    pf.left_indent = Cm(0)
    pf.right_indent = Cm(0)
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    if align is not None:
        p.alignment = align
    ppr = p._element.get_or_add_pPr()
    ppr.append(parse_xml('<w:snapToGrid xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:val="0"/>'))


def add_runs(p, parts, size=12):
    if isinstance(parts, str):
        parts = [(parts, {})]
    for text, opt in parts:
        style_run(p.add_run(text), size=size, bold=opt.get("b", False), color=RED if opt.get("red") else None)


def para(doc, parts, size=12, **kw):
    p = doc.add_paragraph()
    fmt_par(p, **kw)
    add_runs(p, parts, size)
    return p


def heading(doc, text, size=12.5, before=3.5, after=1.5):
    return para(doc, [(text, {"b": True})], size=size, before=before, after=after)


def set_borders(tbl, show=True, sz=6, color="000000"):
    v = "single" if show else "nil"
    xml = ('<w:tblBorders xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
           + "".join(f'<w:{e} w:val="{v}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
                     for e in ("top", "left", "bottom", "right", "insideH", "insideV"))
           + "</w:tblBorders>")
    tblPr = tbl._tbl.tblPr
    old = tblPr.find(qn("w:tblBorders"))
    if old is not None:
        tblPr.remove(old)
    tblPr.append(parse_xml(xml))


def set_cell_shading(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:fill="{hex_color}"/>'))


def set_cell_margins(tbl, top=36, bottom=36, left=95, right=95):
    tblPr = tbl._tbl.tblPr
    old = tblPr.find(qn("w:tblCellMar"))
    if old is not None:
        tblPr.remove(old)
    tblPr.append(parse_xml(
        f'<w:tblCellMar xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f'<w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tblCellMar>'
    ))


def make_table(doc, rows, cols, widths_cm, borders=True, sz=6, pad_v=34, pad_h=95):
    t = doc.add_table(rows=rows, cols=cols)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblPr = t._tbl.tblPr
    old_w = tblPr.find(qn("w:tblW"))
    if old_w is not None:
        tblPr.remove(old_w)
    tblPr.append(parse_xml(f'<w:tblW xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:w="{FULL_W_DXA}" w:type="dxa"/>'))
    set_borders(t, borders, sz=sz)
    set_cell_margins(t, top=pad_v, bottom=pad_v, left=pad_h, right=pad_h)

    dxa_list = [int(round(w * 567)) for w in widths_cm]
    dxa_list[-1] += FULL_W_DXA - sum(dxa_list)

    old_grid = t._tbl.tblGrid
    if old_grid is not None:
        t._tbl.remove(old_grid)
    grid_xml = ('<w:tblGrid xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                + "".join(f'<w:gridCol w:w="{dx}"/>' for dx in dxa_list)
                + "</w:tblGrid>")
    t._tbl.insert(1, parse_xml(grid_xml))

    for row in t.rows:
        for i, c in enumerate(row.cells):
            tcPr = c._tc.get_or_add_tcPr()
            old_tcw = tcPr.find(qn("w:tcW"))
            if old_tcw is not None:
                tcPr.remove(old_tcw)
            tcPr.append(parse_xml(f'<w:tcW xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:w="{dxa_list[i]}" w:type="dxa"/>'))
    return t


def cell_text(cell, parts, size=12, align=None, line=1.18, after=0):
    p = cell.paragraphs[0]
    fmt_par(p, after=after, line=line, align=align)
    add_runs(p, parts, size)
    return p


def row_height(row, cm, rule="atLeast"):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(parse_xml(
        f'<w:trHeight xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:val="{int(cm * 567)}" w:hRule="{rule}"/>'))


def vcenter(cell):
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER


def page_break(doc):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = pf.space_after = Pt(0)
    pf.line_spacing = Pt(1)
    r = p.add_run()
    r.font.size = Pt(1)
    r.add_break(WD_BREAK.PAGE)


def ans(teacher, text, blank="　　　　"):
    return (text, {"red": True, "b": True}) if teacher else (blank, {})


def set_header_cell_str(cell, s):
    for p in cell.paragraphs:
        for r in p.runs:
            r.text = ""
    p0 = cell.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if p0.runs:
        p0.runs[0].text = s
        style_run(p0.runs[0], size=12)
    else:
        style_run(p0.add_run(s), size=12)


def make_modern_wordart_drawing(doc_id, title_str):
    """建立原生現代 Word DrawingML 鏤空標題（不加粗體、細黑外框 0.6pt、靠左對齊表頭左緣、絕不跑位）"""
    cx = 3100000  # ~8.61 cm 寬
    cy = 640000   # ~1.78 cm 高
    rpr_inner = (
        f'<w:rFonts w:ascii="{TITLE_FONT}" w:eastAsia="{TITLE_FONT}" w:hAnsi="{TITLE_FONT}"/>'
        f'<w:color w:val="000000"/>'
        f'<w:sz w:val="74"/><w:szCs w:val="74"/>'
        f'<w14:shadow w14:blurRad="0" w14:dist="26000" w14:dir="2700000" w14:sx="100000" w14:sy="100000" w14:kx="0" w14:ky="0" w14:algn="ctr">'
        f'<w14:srgbClr w14:val="808080"><w14:alpha w14:val="18000"/></w14:srgbClr></w14:shadow>'
        f'<w14:textOutline w14:w="7620" w14:cap="flat" w14:cmpd="sng" w14:algn="ctr">'
        f'<w14:solidFill><w14:srgbClr w14:val="1A1A1A"/></w14:solidFill><w14:prstDash w14:val="solid"/><w14:round/></w14:textOutline>'
        f'<w14:textFill><w14:solidFill><w14:srgbClr w14:val="FFFFFF"/></w14:solidFill></w14:textFill>'
    )
    xml = f'''<w:drawing
      xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
      xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
      xmlns:wp14="http://schemas.microsoft.com/office/word/2010/wordprocessingDrawing"
      xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
      xmlns:wps="http://schemas.microsoft.com/office/word/2010/wordprocessingShape"
      xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml">
      <wp:anchor distT="0" distB="0" distL="0" distR="0" simplePos="0" relativeHeight="251660800"
                 behindDoc="0" locked="0" layoutInCell="1" allowOverlap="1">
        <wp:simplePos x="0" y="0"/>
        <wp:positionH relativeFrom="margin"><wp:posOffset>-25400</wp:posOffset></wp:positionH>
        <wp:positionV relativeFrom="paragraph"><wp:posOffset>114300</wp:posOffset></wp:positionV>
        <wp:extent cx="{cx}" cy="{cy}"/>
        <wp:effectExtent l="25400" t="12700" r="25400" b="12700"/>
        <wp:wrapNone/>
        <wp:docPr id="{doc_id}" name="TitleBox_{doc_id}"/>
        <wp:cNvGraphicFramePr><a:graphicFrameLocks/></wp:cNvGraphicFramePr>
        <a:graphic>
          <a:graphicData uri="http://schemas.microsoft.com/office/word/2010/wordprocessingShape">
            <wps:wsp>
              <wps:cNvSpPr txBox="1"><a:spLocks noChangeArrowheads="1" noChangeShapeType="1"/></wps:cNvSpPr>
              <wps:spPr bwMode="auto">
                <a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>
                <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
                <a:noFill/>
                <a:ln><a:noFill/></a:ln>
              </wps:spPr>
              <wps:txbx>
                <w:txbxContent>
                  <w:p>
                    <w:pPr>
                      <w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/>
                      <w:jc w:val="left"/>
                      <w:rPr>{rpr_inner}</w:rPr>
                    </w:pPr>
                    <w:r>
                      <w:rPr>{rpr_inner}</w:rPr>
                      <w:t>{title_str}</w:t>
                    </w:r>
                  </w:p>
                </w:txbxContent>
              </wps:txbx>
              <wps:bodyPr wrap="square" lIns="38100" tIns="12700" rIns="25400" bIns="12700" numCol="1" anchor="ctr" fromWordArt="1">
                <a:prstTxWarp prst="textPlain"><a:avLst><a:gd name="adj" fmla="val 50000"/></a:avLst></a:prstTxWarp>
                <a:noAutofit/>
              </wps:bodyPr>
            </wps:wsp>
          </a:graphicData>
        </a:graphic>
      </wp:anchor>
    </w:drawing>'''
    return parse_xml(xml)


def make_spot_icon_drawing(doc, doc_id, icon_path):
    """建立緊鄰標題右側的 Kristy 指定插圖（保留 Kristy 調整之比例與位置，不碰觸上下雙線與說明框）"""
    irid, _ = doc.part.get_or_add_image(icon_path)
    # 依 Kristy 在學生版調整之比例 (1104900 x 916940 EMU) 微縮 6% 留出上下呼吸空間，避免碰到表頭雙底線
    cx = 1038600  # ~2.89 cm
    cy = 861900   # ~2.39 cm
    pos_x = 3280250  # 緊鄰「情緒解方」四字右側（與 Kristy 學生版水平位置一致）
    pos_y = 50800    # 距表頭雙底線留約 1.4mm 乾淨間距
    xml = f'''<w:drawing
      xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
      xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
      xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
      xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"
      xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
      <wp:anchor distT="0" distB="0" distL="114300" distR="114300" simplePos="0" relativeHeight="251662848"
                 behindDoc="0" locked="0" layoutInCell="1" allowOverlap="1">
        <wp:simplePos x="0" y="0"/>
        <wp:positionH relativeFrom="margin"><wp:posOffset>{pos_x}</wp:posOffset></wp:positionH>
        <wp:positionV relativeFrom="paragraph"><wp:posOffset>{pos_y}</wp:posOffset></wp:positionV>
        <wp:extent cx="{cx}" cy="{cy}"/>
        <wp:effectExtent l="0" t="0" r="0" b="0"/>
        <wp:wrapNone/>
        <wp:docPr id="{doc_id}" name="SpotIcon_{doc_id}"/>
        <wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>
        <a:graphic>
          <a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
            <pic:pic>
              <pic:nvPicPr>
                <pic:cNvPr id="{doc_id}" name="emotion_icon_kristy.png"/>
                <pic:cNvPicPr/>
              </pic:nvPicPr>
              <pic:blipFill>
                <a:blip r:embed="{irid}"/>
                <a:stretch><a:fillRect/></a:stretch>
              </pic:blipFill>
              <pic:spPr>
                <a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>
                <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
              </pic:spPr>
            </pic:pic>
          </a:graphicData>
        </a:graphic>
      </wp:anchor>
    </w:drawing>'''
    return parse_xml(xml)


def make_washi_drawing(doc, doc_id, top_pt=805.0):
    """建立原生 DrawingML 底部紙膠帶花邊（寬度 17.80 cm 與表頭左右 100% 對齊）"""
    wrid, _ = doc.part.get_or_add_image(WASHI_PATH)
    ww, wh = Image.open(WASHI_PATH).size
    cx = FULL_W_EMU
    cy = int(round(cx * wh / ww))
    pos_y = int(round(top_pt * 12700))
    xml = f'''<w:drawing
      xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
      xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
      xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
      xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"
      xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
      <wp:anchor distT="0" distB="0" distL="0" distR="0" simplePos="0" relativeHeight="251650000"
                 behindDoc="1" locked="0" layoutInCell="0" allowOverlap="1">
        <wp:simplePos x="0" y="0"/>
        <wp:positionH relativeFrom="margin"><wp:posOffset>0</wp:posOffset></wp:positionH>
        <wp:positionV relativeFrom="page"><wp:posOffset>{pos_y}</wp:posOffset></wp:positionV>
        <wp:extent cx="{cx}" cy="{cy}"/>
        <wp:effectExtent l="0" t="0" r="0" b="0"/>
        <wp:wrapNone/>
        <wp:docPr id="{doc_id}" name="WashiBorder_{doc_id}"/>
        <wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>
        <a:graphic>
          <a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">
            <pic:pic>
              <pic:nvPicPr>
                <pic:cNvPr id="{doc_id}" name="border_washi.jpg"/>
                <pic:cNvPicPr/>
              </pic:nvPicPr>
              <pic:blipFill>
                <a:blip r:embed="{wrid}"/>
                <a:stretch><a:fillRect/></a:stretch>
              </pic:blipFill>
              <pic:spPr>
                <a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>
                <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
              </pic:spPr>
            </pic:pic>
          </a:graphicData>
        </a:graphic>
      </wp:anchor>
    </w:drawing>'''
    return parse_xml(xml)


def fix_header_double_borders(hdr_el):
    """確保表頭四邊皆為『外粗內細』雙線：top/left=thinThickSmallGap，bottom/right=thickThinSmallGap"""
    tblPr = hdr_el.find(qn("w:tblPr"))
    b = tblPr.find(qn("w:tblBorders"))
    if b is not None:
        tblPr.remove(b)
    tblPr.append(parse_xml(
        '<w:tblBorders xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        '<w:top w:val="thinThickSmallGap" w:sz="18" w:space="0" w:color="000000"/>'
        '<w:left w:val="thinThickSmallGap" w:sz="18" w:space="0" w:color="000000"/>'
        '<w:bottom w:val="thickThinSmallGap" w:sz="18" w:space="0" w:color="000000"/>'
        '<w:right w:val="thickThinSmallGap" w:sz="18" w:space="0" w:color="000000"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '</w:tblBorders>'
    ))


def build_doc(teacher=False):
    doc = Document(MODERN_TPL)
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(1.60)
    sec.right_margin = Cm(1.60)
    sec.top_margin = Cm(1.08)
    sec.bottom_margin = Cm(1.20)

    body = doc.element.body
    els = list(body.iterchildren())
    sect = els[-1]
    hdr_proto = copy.deepcopy(els[0])
    fix_header_double_borders(hdr_proto)
    for el in els[:-1]:
        body.remove(el)

    def add_page_header_and_banner(page_no, code_str, title_str):
        # 1. 上方雙線標準表頭（四邊皆為外粗內細雙線，10092 dxa = 17.80 cm）
        hdr_el = copy.deepcopy(hdr_proto)
        sect.addprevious(hdr_el)
        hdr_tbl = Table(hdr_el, doc)
        hdr_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_header_cell_str(hdr_tbl.cell(0, 0), "學習領域")
        set_header_cell_str(hdr_tbl.cell(0, 1), "情意發展")
        set_header_cell_str(hdr_tbl.cell(0, 3), "情緒解方")
        set_header_cell_str(hdr_tbl.cell(0, 5), code_str)
        set_header_cell_str(hdr_tbl.cell(1, 0), "資優班")
        set_header_cell_str(hdr_tbl.cell(2, 5), "")
        if teacher:
            p_t = hdr_tbl.cell(2, 5).paragraphs[0]
            p_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
            add_runs(p_t, [("教師解答版", {"b": True, "red": True})], 12)

        # 2. 獨立標題與插圖錨點段落（不使用無框表格，徹底杜絕 Word 自動合併表頭導致下方雙線消失！）
        p_banner = doc.add_paragraph()
        pf = p_banner.paragraph_format
        pf.left_indent = Cm(0)
        pf.right_indent = Cm(0)
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        pf.line_spacing = Pt(74)  # 固定高度 74pt (~2.61 cm)，完整容納鏤空大標題＋Kristy 插圖＋底部紙膠帶錨點
        p_banner._element.get_or_add_pPr().append(
            parse_xml('<w:snapToGrid xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:val="0"/>')
        )
        r_b = p_banner.add_run()
        r_b._r.append(make_modern_wordart_drawing(500 + page_no, title_str))
        if os.path.exists(ICON_KRISTY):
            r_b._r.append(make_spot_icon_drawing(doc, 700 + page_no, ICON_KRISTY))
        r_b._r.append(make_washi_drawing(doc, 600 + page_no, top_pt=806.0))

    # ===================== 第 1 頁（情 4-1）：認識情緒信差與大腦主控室 =====================
    add_page_header_and_banner(1, "情 4-1", "情緒解方")

    intro_box = make_table(doc, 1, 1, [FULL_W_CM], borders=True, sz=6, pad_v=30)
    set_cell_shading(intro_box.cell(0, 0), "FFF9EC")
    cell_text(
        intro_box.cell(0, 0),
        "每種情緒都是大腦派來的「信差」，不是敵人！快樂提醒我們珍惜美好，悲傷幫我們慢下來療傷與求助，"
        "憤怒提醒界線與公平，恐懼與焦慮則幫我們提早防範危險。先聽懂信差的話、認識大腦運作，就能成為情緒調配師！",
        size=INTRO_BOX_PT, line=1.18
    )

    heading(doc, "一、大腦主控室的拔河：把正確的詞語填入（　）中", size=12.5, before=3.5, after=1)
    para(doc, "參考詞語：杏仁核　｜　前額葉　｜　18～25 歲　｜　黃金 6 秒", size=12, after=1.5)
    para(doc, [
        ("大腦深處的（", {}),
        ans(teacher, "杏仁核", "　　　　"),
        ("）是掌管情緒的警報中心，遇到威脅或被誤會時不到一秒就會拉響警報；而額頭後方的（", {}),
        ans(teacher, "前額葉", "　　　　"),
        ("）則是理智總指揮，負責冷靜思考後果與踩下衝動煞車，但它大約要到（", {}),
        ans(teacher, "18～25 歲", "　　　　"),
        ("）才會完全成熟。當情緒太激烈、快要「理智斷線」時，先按下（", {}),
        ans(teacher, "黃金 6 秒", "　　　　"),
        ("）暫停鍵，就能幫理智接回方向盤！", {}),
    ], size=12, line=1.18, after=2)

    para(doc, [("▸ 我的身體預警雷達（快要理智斷線前，我常出現的身體訊號，可複選打 ✓）：", {"b": True})], size=12, after=1)
    para(doc, (
        "□臉耳發燙　□心跳加快呼吸急　□拳頭肩膀繃緊　□語氣變衝想回嗆　□喉嚨緊不想說話"
        if not teacher else
        [("□臉耳發燙　□心跳加快呼吸急　□拳頭肩膀繃緊　□語氣變衝想回嗆　", {}),
         ("（依實際感受勾選）", {"red": True})]
    ), size=12, after=2)

    heading(doc, "二、聽懂情緒信差的悄悄話：選出表面反應背後的「精準情緒詞」與提醒", size=12.5, before=3, after=1)
    para(doc, "精準情緒詞代號：Ⓐ 委屈　　　Ⓑ 懊惱與挫折　　　Ⓒ 焦慮與擔心　　　Ⓓ 羨慕", size=12, after=1.5)
    t2 = make_table(doc, 5, 3, [7.50, 3.30, 7.00], borders=True, sz=6, pad_v=24)
    for ci, h_txt in enumerate(["日常校園情境", "精準情緒代號", "這位信差其實在提醒我什麼？"]):
        set_cell_shading(t2.cell(0, ci), "F2EFE9")
        cell_text(t2.cell(0, ci), [(h_txt, {"b": True})], size=12, align=WD_ALIGN_PARAGRAPH.CENTER)
        vcenter(t2.cell(0, ci))
    row_height(t2.rows[0], 0.62)

    rows_t2 = [
        ("1. 考卷發下來粗心錯兩題，生氣塞進書包說「我就是笨啦！」", "Ⓑ 懊惱與挫折", "我很在乎這次表現，希望能把實力發揮出來"),
        ("2. 明明有認真打掃，卻被誤會偷懶，心裡悶悶的說不出話。", "Ⓐ 委屈", "我很重視被公平對待，需要好好把事實說清楚"),
        ("3. 下週要上台發表專題，腦中一直想「萬一忘詞怎麼辦」。", "Ⓒ 焦慮與擔心", "提醒我提早準備講稿、多練習幾次會更安心"),
        ("4. 看見隔壁班同學畫的海報得獎，心裡酸酸的覺得他好厲害。", "Ⓓ 羨慕", "照出我心裡也很渴望把作品畫得那麼好"),
    ]
    for ri, (sit, code_ans, tip_ans) in enumerate(rows_t2, start=1):
        row_height(t2.rows[ri], 0.74)
        cell_text(t2.cell(ri, 0), sit, size=12, line=1.15)
        cell_text(t2.cell(ri, 1), [(code_ans, {"red": True, "b": True})] if teacher else "", size=12, align=WD_ALIGN_PARAGRAPH.CENTER)
        cell_text(t2.cell(ri, 2), [(tip_ans, {"red": True})] if teacher else "", size=12, line=1.15)
        for ci in range(3):
            vcenter(t2.cell(ri, ci))

    heading(doc, "三、情緒智慧小偵探：正確的觀念打 ○，迷思打 ✕", size=12.5, before=3, after=1.5)
    t3 = make_table(doc, 3, 2, [8.90, 8.90], borders=True, sz=6, pad_v=22)
    tf_items = [
        (("○", "精準叫出情緒的名字，能幫助前額葉上線、減緩衝動。"), ("✕", "只要出現生氣或難過，就代表我不夠成熟、抗壓性差。")),
        (("✕", "流眼淚就是愛哭鬼；其實情感眼淚無法幫身體舒緩壓力。"), ("○", "「吐氣比吸氣慢且長」的深呼吸，能幫發燙的杏仁核降溫。")),
        (("✕", "轉念就是不管遇到多傷心的事，都要逼自己笑著說太棒了。"), ("○", "用「我訊息」表達感受，既不必委屈吞忍，也不會刺傷人。")),
    ]
    for ri, pair in enumerate(tf_items):
        row_height(t3.rows[ri], 0.70)
        for ci, (mark, stmt) in enumerate(pair):
            parts = [("（", {}), (mark, {"red": True, "b": True}) if teacher else ("　", {}), ("）" + stmt, {})]
            cell_text(t3.cell(ri, ci), parts, size=12, line=1.15)
            vcenter(t3.cell(ri, ci))

    # ===================== 第 2 頁（情 4-2）：三大情緒解方實戰與專屬處方箋 =====================
    page_break(doc)
    add_page_header_and_banner(2, "情 4-2", "情緒解方")

    intro_box2 = make_table(doc, 1, 1, [FULL_W_CM], borders=True, sz=6, pad_v=26)
    set_cell_shading(intro_box2.cell(0, 0), "FFF9EC")
    cell_text(
        intro_box2.cell(0, 0),
        "情緒風暴來襲時，不用壓抑也不用自責！只要照著「先幫身體降溫 → 再幫想法轉彎 → 最後溫和表達」三步驟練習，"
        "平時替自己配好專屬的情緒急救包，遇到卡關時就能穩穩找回平靜與力量！",
        size=INTRO_BOX_PT, line=1.16
    )

    heading(doc, "一、三大情緒解方實戰演練", size=12.5, before=3, after=1)

    para(doc, [
        ("1.【身體降溫處方】", {"b": True}),
        ("當情緒衝出「身心容納之窗」時，先照顧身體！做「4-2-6 慢吐呼吸」時，記得", {}),
        ("「吐氣要比吸氣（", {}),
        ans(teacher, "慢且長", "　　　　"),
        ("）」", {}),
        ("，才能啟動放鬆神經。勾選 2 個最適合你的日常調節招式：", {}),
    ], size=12, line=1.16, after=1.5)
    t4a = make_table(doc, 2, 3, [5.93, 5.93, 5.94], borders=True, sz=6, pad_v=24)
    cool_opts = [
        ["□ 4-2-6 慢吐深呼吸", "□ 5-4-3-2-1 五感著陸法", "□ 離開現場喝口水／洗把臉"],
        ["□ 打球跑步流汗運動", "□ 聽喜歡的歌／畫畫塗鴉", "□ 披著外套安靜休息充電"],
    ]
    for ri, rvals in enumerate(cool_opts):
        row_height(t4a.rows[ri], 0.64)
        for ci, val in enumerate(rvals):
            cell_text(t4a.cell(ri, ci), val, size=12)
            vcenter(t4a.cell(ri, ci))

    para(doc, [
        ("2.【想法轉彎處方】", {"b": True}),
        ("小宇早上跟好朋友阿哲揮手，阿哲卻皺著眉頭直接走過去沒理他。小宇心裡想：「完了，阿哲一定討厭我了！」", {}),
    ], size=12, before=2.5, after=1, line=1.16)
    para(doc, (
        [("▸ 小宇掉進哪種思考陷阱？　□全有或全無　", {}),
         ("■讀心術（自己亂猜）", {"red": True, "b": True}),
         ("　□災難化（無限放大）", {})]
        if teacher else
        "▸ 小宇掉進哪種思考陷阱？　□全有或全無　□讀心術（自己亂猜）　□災難化（無限放大）"
    ), size=12, after=1.5)
    reframe_box = make_table(doc, 1, 1, [FULL_W_CM], borders=True, sz=6, pad_v=24)
    row_height(reframe_box.rows[0], 1.26)
    cell_text(
        reframe_box.cell(0, 0),
        [("幫小宇換副「彈性眼鏡」（寫出另一種可能性或新想法）：", {"b": True}),
         ("\n參考想法：阿哲可能沒戴眼鏡、肚子不舒服或正在煩作業沒注意到我；下課直接走過去溫和問一句「你早上還好嗎？」就清楚了！", {"red": True})
         if teacher else ("\n", {})],
        size=12, line=1.15
    )

    para(doc, [
        ("3.【好好說話處方】", {"b": True}),
        ("請把容易引戰的「你訊息」——", {}),
        ("「你很煩耶！每次我講話你都一直插嘴！」", {"b": True}),
        ("——改寫成溫和堅定、不傷人也不憋在心裡的「我訊息」四步驟：", {}),
    ], size=12, before=2.5, after=1.5, line=1.16)
    imsg_box = make_table(doc, 2, 2, [8.90, 8.90], borders=True, sz=6, pad_v=24)
    imsg_cells = [
        ("① 當（客觀事實）：", "我話還沒講完就被打斷的時候", "＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿"),
        ("② 我覺得（精準情緒詞）：", "有點著急，也有點不被尊重", "＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿"),
        ("③ 因為（我在乎的原因）：", "我想把完整的想法好好說清楚", "＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿"),
        ("④ 我希望（具體做法）：", "你可以先聽我說完，再換你分享", "＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿"),
    ]
    for idx, (label, t_ans, s_blank) in enumerate(imsg_cells):
        r_i, c_i = divmod(idx, 2)
        row_height(imsg_box.rows[r_i], 0.92)
        cell_text(
            imsg_box.cell(r_i, c_i),
            [(label, {"b": True}), ("\n" + t_ans, {"red": True}) if teacher else ("\n" + s_blank, {})],
            size=12, line=1.15
        )
        vcenter(imsg_box.cell(r_i, c_i))

    heading(doc, "二、★ 我的專屬《情緒解方處方箋》（平時配好急救包，風暴來時不慌張）", size=12.5, before=3, after=1.5)
    rx = make_table(doc, 4, 2, [4.65, 13.15], borders=True, sz=8, pad_v=24, pad_h=75)
    rx_rows = [
        ("最常讓我卡住的情境", 0.82, "例如：被同學或家人誤會、比賽或考試失常覺得很挫敗時"),
        ("我的身體預警訊號", 0.82, "例如：臉和耳朵發燙、胸口悶緊、語氣開始變衝（或不想講話）"),
        ("我的三步專屬解方\n（降溫→轉念→表達）", 1.76,
         "① 降溫：按 6 秒暫停鍵，做三次 4-2-6 慢吐深呼吸讓杏仁核冷靜\n"
         "② 轉念：告訴自己「一次失誤不等於全部失敗」，換副彈性眼鏡\n"
         "③ 表達：冷靜後用「我訊息」說出感受，或打球、畫畫轉換心情"),
        ("超過負荷時的求助網", 0.80, "信任的家人、導師、學校輔導室，或撥打 1925 安心專線"),
    ]
    for ri, (k_label, r_h, sample_ans) in enumerate(rx_rows):
        row_height(rx.rows[ri], r_h)
        set_cell_shading(rx.cell(ri, 0), "FFF9EC")
        cell_text(rx.cell(ri, 0), [(k_label, {"b": True})], size=12, align=WD_ALIGN_PARAGRAPH.CENTER, line=1.15)
        vcenter(rx.cell(ri, 0))
        cell_text(rx.cell(ri, 1), [(sample_ans, {"red": True})] if teacher else "", size=12, line=1.15)
        vcenter(rx.cell(ri, 1))

    return doc


def export_all(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    paths = []
    for is_t, suffix in [(False, "學生版"), (True, "教師解答版")]:
        docx_p = os.path.join(out_dir, f"情4-1至4-2_情緒解方_{suffix}.docx")
        pdf_p = os.path.join(out_dir, f"情4-1至4-2_情緒解方_{suffix}.pdf")
        doc = build_doc(teacher=is_t)
        doc.save(docx_p)
        paths.append((suffix, docx_p, pdf_p))

    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    try:
        for suffix, docx_p, pdf_p in paths:
            d = word.Documents.Open(os.path.abspath(docx_p))
            # 先由 Word 原生 Save 一次再重排與轉 PDF，確保 Word 重新開啟存檔後標題、插圖與雙線 100% 穩固不跑位！
            d.Save()
            d.Repaginate()
            pages = d.ComputeStatistics(2)
            print(f"[{suffix}] Pages = {pages} | {docx_p}")
            d.ExportAsFixedFormat(os.path.abspath(pdf_p), 17)
            d.Close(False)
    finally:
        word.Quit()


if __name__ == "__main__":
    preview_out = r"C:\Users\user\.gemini\antigravity\brain\64fb8e12-ba17-4308-9487-0791ec0a92d2\scratch\worksheets_v5"
    export_all(preview_out)
