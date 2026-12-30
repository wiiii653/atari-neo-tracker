"""Render docs/MANUAL.md using its two-column tables and Orbit screenshots.

Run from the repository root. Each H2 starts a page. Standalone bold
headings introduce side notes after screenshots and callouts elsewhere.
"""

from pathlib import Path
import html
import re
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle

for n, f in [
    ("L", "lato/Lato-Regular"),
    ("B", "lato/Lato-Bold"),
    ("H", "lato/Lato-Heavy"),
    ("M", "dejavu/DejaVuSansMono"),
    ("MB", "dejavu/DejaVuSansMono-Bold"),
]:
    fm.registerFont(TTFont(n, "/usr/share/fonts/truetype/" + f + ".ttf"))
fm.registerFontFamily("L", normal="L", bold="B")
dest = Path("docs/Atari-Neo-Tracker-V042-Manual.pdf")
c = Canvas(str(dest), pagesize=A4, invariant=1)
c.setTitle("Atari Neo Tracker V042 | User manual and Orbit lesson")
c.setAuthor("Atari Neo Tracker")
W, H = A4
x = 42
w = W - 2 * x
ink = "#172634"
mid = "#42606b"
sea = "#006961"
mint = "#e0f3ee"
gold = "#ffb449"
pale = "#f0f4f4"
paper = "#ffffff"

page = 0


def rect(a, b, d, e, color):
    c.setFillColor(HexColor(color))
    c.rect(a, H - b - e, d, e, stroke=0, fill=1)


def text(a, b, t, f="L", s=11, col=ink, right=False):
    c.setFont(f, s)
    c.setFillColor(HexColor(col))
    (c.drawRightString if right else c.drawString)(a, H - b, t)


def logo(a, b):
    for i, hh in enumerate((5, 11, 17, 11, 6, 14)):
        rect(a + i * 4.4, b + 17 - hh, 3.2, hh, sea if i < 3 else "#e79329")


def para(t, a, b, d, sz=11.6, lead=16.5, col=ink, f="L", draw=True):
    t = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", html.escape(t))
    t = re.sub(r"`(.*?)`", r'<font name="MB" size="10">\1</font>', t)
    ob = Paragraph(
        t,
        ParagraphStyle(
            "p", fontName=f, fontSize=sz, leading=lead, textColor=HexColor(col)
        ),
    )
    _, h = ob.wrap(d, 800)
    if draw:
        ob.drawOn(c, a, H - b - h)
    return h


def end():
    if y > 790:
        raise ValueError(f"Page {page} overflows at {y}")
    rect(x, 792, w, 0.7, "#c8d7d8")
    text(x, 811, "ATARI NEO TRACKER    /    V042", "MB", 8.4, sea)
    text(W - x, 811, f"USER MANUAL     {page:02d} / {len(layout):02d}", "M", 8.4, mid, True)
    c.showPage()


def begin(kicker, title):
    global page, y
    if page:
        end()
    page += 1
    c.bookmarkPage("p" + str(page))
    c.addOutlineEntry(title, "p" + str(page))
    logo(x, 28)
    text(x + 36, 43, kicker.upper(), "MB", 9, sea)
    text(W - x, 43, "PAL   /   XL + XE   /   STEREO", "M", 8.7, mid, True)
    text(x, 87, title, "H", 30 if page > 1 else 36)
    y = 103


def p(t):
    global y
    y += para(t, x, y, w) + 9


def h(t):
    global y
    y += 20
    text(x, y, t, "H", 16, sea)
    y += 9


def tip(tag, t):
    global y
    y += 5
    a = para(t, x + 16, y + 25, w - 31, 11.1, 15.2, ink, draw=False)
    rect(x, y, w, a + 36, mint)
    rect(x, y, 3, a + 36, sea)
    text(x + 16, y + 16, tag.upper(), "MB", 9.2, sea)
    para(t, x + 16, y + 23, w - 31, 11.1, 15.2)
    y += a + 45


def seq(t):
    global y
    fontsize = min(11.4, 11.4 * (w - 26) / fm.stringWidth(t, "MB", 11.4))
    rect(x, y, w, 28, ink)
    rect(x, y, 3, 28, gold)
    text(x + 13, y + 18.6, t, "MB", fontsize, paper)
    y += 37


def tbl(names, rows, first=140, space=11):
    global y

    rect(x, y, w, 23, ink)
    for off, t in zip((10, first + 9), names):
        text(x + off, y + 15.3, t.upper(), "MB", 9.2, paper)
    y += 23
    for i, (k, t) in enumerate(rows):
        l = para(k, x + 10, y + space / 2 - 1, first - 17, 10.9, 14, sea, "B", False)
        r = para(
            t,
            x + first + 9,
            y + space / 2 - 1,
            w - first - 17,
            10.9,
            14,
            ink,
            "L",
            False,
        )
        z = max(l, r) + space
        if not i % 2:
            rect(x, y, w, z, pale)
        para(k, x + 10, y + space / 2 - 1, first - 17, 10.9, 14, sea, "B")
        para(t, x + first + 9, y + space / 2 - 1, w - first - 17, 10.9, 14, ink)
        y += z

    rect(x, y, w, 0.6, "#cad6da")
    y += 10


def screen(f, body):
    global y

    d = 288
    z = d * 240 / 336
    c.drawImage("docs/" + f, x, H - y - z, d, z)
    a = x + d + 17
    b = y + 2

    for label, t in body:
        text(a, b + 10, label.upper(), "MB", 9.5, sea)
        b += 16
        b += para(t, a, b, w - d - 17, 11, 14.4) + 9

    y = max(b, y + z) + 11


# Page heading, then first-column width and padding for each table.
layout = [
    ("Start here", [(105, 5)]),
    ("Orientation", [(132, 7)]),
    ("Orbit lesson    /    Part one", []),
    ("Orbit lesson    /    Part two", [(119, 7)]),
    ("E    Instrument", [(88, 6)]),
    ("Q    Song", [(109, 5), (127, 5)]),
    ("W    Pattern", [(129, 7), (151, 7)]),
    ("Projects", []),
    ("Companion and support", [(131, 7)]),
    ("Storage", [(113, 11), (125, 9)]),
    ("Workshop    /    Orbit", [(117, 6)]),
    ("Workshop    /    Echo", [(130, 5)]),
    ("Hardware", [(190, 7), (105, 7)]),
]


def is_label(block):
    return re.fullmatch(r"\*\*[^*]+\*\*", block)


def render(source):
    sections = source.strip().split("\n## ")[1:]
    if len(sections) != len(layout):
        raise ValueError("Update page layout for the new section count")
    for number, (section, (caption, tables)) in enumerate(zip(sections, layout), 1):
        widths = iter(tables)
        blocks = section.split("\n\n")
        begin(f"{number:02}    /    {caption}", blocks.pop(0))
        while blocks:
            block = blocks.pop(0)
            if block.startswith("### "):
                h(block[4:])
            elif block.startswith("!["):
                image_path = block.split("](")[1][:-1]
                notes = []
                while blocks and is_label(blocks[0]):
                    notes.append((blocks.pop(0)[2:-2], blocks.pop(0)))
                screen(image_path, notes)
            elif block.startswith("|"):
                rows = [
                    [cell.strip() for cell in line.strip("|").split("|")]
                    for line in block.splitlines()
                ]
                tbl(rows[0], rows[2:], *next(widths))
            elif block.startswith("```text"):
                seq(block.splitlines()[1])
            elif is_label(block):
                tip(block[2:-2], blocks.pop(0))
            else:
                p(block)
        print(f"Page {number} ends at {y:.0f} pt")
    end()
    c.save()


if __name__ == "__main__":
    render(Path("docs/MANUAL.md").read_text())
