#!/usr/bin/env python3
"""Build the branded Core 8 PDF report from results.json.

Usage: python3 build_pdf.py results.json "Core 8 Report - Name.pdf"
"""
import json, sys, math, pathlib
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
                                Table, TableStyle, PageBreak, KeepTogether, NextPageTemplate)
from reportlab.graphics.shapes import Drawing, Polygon, Line, String, Circle, Rect

HERE = pathlib.Path(__file__).resolve().parent
BRAND = json.loads((HERE.parent / "assets" / "brand.json").read_text())
C = {k: colors.HexColor(v) for k, v in BRAND.items() if isinstance(v, str) and v.startswith("#")}
BAND = {k: colors.HexColor(v) for k, v in BRAND["band_colors"].items()}
W, H = letter

ss = {
    "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=22, leading=26, textColor=C["primary"], spaceAfter=6),
    "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=15, leading=19, textColor=C["primary"], spaceAfter=4),
    "eyebrow": ParagraphStyle("eb", fontName="Helvetica-Bold", fontSize=8.5, leading=11, textColor=C["accent"], spaceAfter=2),
    "body": ParagraphStyle("b", fontName="Helvetica", fontSize=10.5, leading=14.5, textColor=C["text"]),
    "muted": ParagraphStyle("m", fontName="Helvetica", fontSize=9, leading=12, textColor=C["muted"]),
    "quote": ParagraphStyle("q", fontName="Helvetica-Oblique", fontSize=10, leading=14, textColor=C["text"],
                            leftIndent=8, rightIndent=8, spaceBefore=8, spaceAfter=4,
                            borderPadding=(6, 8, 6, 8), backColor=C["light"]),
    "mit": ParagraphStyle("mit", fontName="Helvetica-Bold", fontSize=11, leading=14.5, textColor=C["primary"]),
    "num": ParagraphStyle("num", fontName="Helvetica-Bold", fontSize=20, leading=22, textColor=C["accent"]),
}


def p(text, style="body"):
    return Paragraph(escape(text).replace("\n", "<br/>"), ss[style])


def radar(areas, size=300):
    d = Drawing(size + 160, size + 40)
    cx, cy, r = (size + 160) / 2, (size + 40) / 2, size / 2 - 10
    n = len(areas)
    ang = [math.pi / 2 - 2 * math.pi * i / n for i in range(n)]
    for lvl in (2, 4, 6, 8, 10):
        pts = []
        for a in ang:
            pts += [cx + r * lvl / 10 * math.cos(a), cy + r * lvl / 10 * math.sin(a)]
        d.add(Polygon(pts, fillColor=None, strokeColor=colors.HexColor("#D9D6CF"), strokeWidth=0.6))
    for i, a in enumerate(ang):
        d.add(Line(cx, cy, cx + r * math.cos(a), cy + r * math.sin(a), strokeColor=colors.HexColor("#D9D6CF"), strokeWidth=0.6))
        lx, ly = cx + (r + 14) * math.cos(a), cy + (r + 14) * math.sin(a)
        anchor = "middle" if abs(math.cos(a)) < 0.3 else ("start" if math.cos(a) > 0 else "end")
        d.add(String(lx, ly - 3, areas[i]["name"], fontName="Helvetica-Bold", fontSize=8.5,
                     fillColor=C["primary"], textAnchor=anchor))
    pts = []
    for a, ar in zip(ang, areas):
        pts += [cx + r * ar["score"] / 10 * math.cos(a), cy + r * ar["score"] / 10 * math.sin(a)]
    fill = colors.Color(C["accent"].red, C["accent"].green, C["accent"].blue, alpha=0.30)
    d.add(Polygon(pts, fillColor=fill, strokeColor=C["accent"], strokeWidth=2))
    for i in range(n):
        d.add(Circle(pts[2 * i], pts[2 * i + 1], 3, fillColor=C["primary"], strokeColor=C["accent"], strokeWidth=1))
    return d


def score_bar(score, width=4.6 * inch):
    d = Drawing(width, 14)
    d.add(Rect(0, 3, width, 8, fillColor=colors.HexColor("#E7E4DC"), strokeColor=None))
    d.add(Rect(0, 3, width * score / 10, 8, fillColor=BAND[band_of(score)], strokeColor=None))
    return d


def band_of(s):
    return "Focus" if s < 5 else ("Building" if s < 8 else "Strength")


def cover(canv, doc, R):
    canv.saveState()
    canv.setFillColor(C["primary"]); canv.rect(0, 0, W, H, fill=1, stroke=0)
    canv.setFillColor(C["accent"]); canv.rect(0.9 * inch, H - 1.55 * inch, 0.6 * inch, 4, fill=1, stroke=0)
    canv.setFont("Helvetica-Bold", 13); canv.drawString(0.9 * inch, H - 1.3 * inch, BRAND["business"].upper())
    canv.setFillColor(colors.white); canv.setFont("Helvetica-Bold", 44)
    canv.drawString(0.9 * inch, H - 3.6 * inch, "Core 8")
    canv.drawString(0.9 * inch, H - 4.25 * inch, "Assessment")
    canv.setFont("Helvetica", 14); canv.setFillColor(colors.HexColor("#BDBAB3"))
    canv.drawString(0.9 * inch, H - 4.85 * inch, "Your top 3 Most Important Things (MITs) in 8 areas of success")
    canv.setFillColor(C["accent"]); canv.setFont("Helvetica-Bold", 72)
    canv.drawString(0.9 * inch, 2.3 * inch, f"{R['overall']}")
    canv.setFont("Helvetica", 12); canv.setFillColor(colors.white)
    canv.drawString(0.9 * inch, 1.95 * inch, "Overall score out of 10")
    canv.setFont("Helvetica-Bold", 14); canv.drawString(0.9 * inch, 1.2 * inch, R["name"])
    canv.setFont("Helvetica", 11); canv.setFillColor(colors.HexColor("#BDBAB3"))
    canv.drawString(0.9 * inch, 0.95 * inch, R["date"])
    canv.restoreState()


def later(canv, doc):
    canv.saveState()
    canv.setFillColor(C["primary"]); canv.rect(0, H - 0.45 * inch, W, 0.45 * inch, fill=1, stroke=0)
    canv.setFillColor(C["accent"]); canv.setFont("Helvetica-Bold", 9)
    canv.drawString(0.75 * inch, H - 0.29 * inch, BRAND["business"].upper())
    canv.setFillColor(colors.white); canv.setFont("Helvetica", 9)
    canv.drawRightString(W - 0.75 * inch, H - 0.29 * inch, "Core 8 Assessment")
    canv.setFillColor(C["muted"]); canv.setFont("Helvetica", 8)
    canv.drawString(0.75 * inch, 0.45 * inch, f"{BRAND['business']}  |  Core 8 Assessment")
    canv.drawRightString(W - 0.75 * inch, 0.45 * inch, f"Page {doc.page}")
    canv.restoreState()


def area_block(a, rank_label=None):
    out = []
    head = Table([[p(a["name"], "h2"),
                   Paragraph(f'<font color="{BAND[a["band"]].hexval().replace("0x", "#")}"><b>{a["band"].upper()}</b></font>'
                             f'&nbsp;&nbsp;<font size="15"><b>{a["score"]}</b></font><font color="#6B6B70"> / 10</font>',
                             ParagraphStyle("r", fontName="Helvetica", fontSize=10, alignment=2, leading=18))]],
                 colWidths=[4.2 * inch, 2.8 * inch])
    head.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "BOTTOM"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                              ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    out += [head, score_bar(a["score"], 7 * inch), Spacer(1, 6)]
    if a.get("coach_note"):
        out += [p(a["coach_note"]), Spacer(1, 6)]
    if a.get("reflection"):
        out += [p(a["reflection_q"].upper(), "eyebrow"), p(f"\u201c{a['reflection']}\u201d", "quote"), Spacer(1, 8)]
    out.append(p("YOUR TOP 3 MITS", "eyebrow"))
    rows = []
    for i, m in enumerate(a["mits"], 1):
        cell = [p(m["action"], "mit")]
        if m.get("why"):
            cell.append(p(m["why"]))
        cell.append(p(f"From: \u201c{m['statement']}\u201d  \u2022  scored {m['item_score']}/10", "muted"))
        rows.append([p(str(i), "num"), cell])
    t = Table(rows, colWidths=[0.45 * inch, 6.55 * inch])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                           ("LINEBELOW", (0, 0), (-1, -2), 0.5, colors.HexColor("#E7E4DC"))]))
    out.append(t)
    return out


def main(src, dst):
    R = json.loads(pathlib.Path(src).read_text())
    areas = R["areas"]
    by_id = {a["id"]: a for a in areas}
    doc = BaseDocTemplate(dst, pagesize=letter, leftMargin=0.75 * inch, rightMargin=0.75 * inch,
                          topMargin=0.85 * inch, bottomMargin=0.8 * inch,
                          title=f"Core 8 Assessment - {R['name']}", author=BRAND["business"])
    fr = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
    doc.addPageTemplates([PageTemplate("cover", [fr], onPage=lambda c, d: cover(c, d, R)),
                          PageTemplate("body", [fr], onPage=later)])
    S = [NextPageTemplate("body"), PageBreak()]

    # Snapshot
    S += [p("YOUR SNAPSHOT", "eyebrow"), p("Where you stand in all 8 areas", "h1")]
    if R.get("summary"):
        S += [p(R["summary"]), Spacer(1, 4)]
    S.append(radar(areas))
    rows = [[p("Area", "eyebrow"), p("Score", "eyebrow"), p("Status", "eyebrow")]]
    for a in sorted(areas, key=lambda x: x["score"]):
        rows.append([p(a["name"]), p(f"{a['score']} / 10"),
                     Paragraph(f'<font color="{BAND[a["band"]].hexval().replace("0x", "#")}"><b>{a["band"]}</b></font>', ss["body"])])
    t = Table(rows, colWidths=[3.4 * inch, 1.6 * inch, 2.0 * inch])
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.5, colors.HexColor("#E7E4DC")),
                           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    S += [t, Spacer(1, 6),
          p("Focus = below 5.  Building = 5 to 7.9.  Strength = 8 and up.  Statements marked as habits to avoid are reverse scored.", "muted")]

    # First moves
    S += [PageBreak(), p("START HERE", "eyebrow"), p("Your first 3 moves", "h1"),
          p("These are the #1 MITs from your 3 lowest-scoring areas. Do these first. Then work through the rest area by area."),
          Spacer(1, 10)]
    for i, aid in enumerate(R["priority_areas"], 1):
        a = by_id[aid]; m = a["mits"][0]
        cell = [p(a["name"].upper() + f"  \u2022  {a['score']}/10", "eyebrow"), p(m["action"], "mit")]
        if m.get("why"):
            cell.append(p(m["why"]))
        box = Table([[p(str(i), "num"), cell]], colWidths=[0.5 * inch, 6.5 * inch])
        box.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), C["light"]), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                                 ("LEFTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 10),
                                 ("BOTTOMPADDING", (0, 0), (-1, -1), 10), ("LINEBEFORE", (0, 0), (0, -1), 3, C["accent"])]))
        S += [box, Spacer(1, 10)]
    strong = by_id[R["strongest_area"]]
    S += [Spacer(1, 6), p("YOUR STRONGEST AREA", "eyebrow"),
          p(f"{strong['name']} ({strong['score']}/10). Use this strength to lift the areas above.")]

    # Area pages, two per page
    S.append(PageBreak())
    S += [p("AREA BY AREA", "eyebrow"), p("Your top 3 MITs in each area", "h1"), Spacer(1, 6)]
    for a in areas:
        S.append(KeepTogether(area_block(a)))
        S.append(Spacer(1, 18))

    doc.build(S)
    print("PDF written:", dst)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
