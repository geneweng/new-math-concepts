"""Vector illustrations for the paper. Run from the repository root."""
from pathlib import Path
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

OUT = Path("tmp/pdfs")
OUT.mkdir(parents=True, exist_ok=True)
INK = HexColor("#152e39")
ACCENT = HexColor("#b23d24")
PALE = HexColor("#b1babc")
WHITE = HexColor("#ffffff")


def sheet(name, height):
    pdf = Canvas(str(OUT / (name + ".pdf")), pagesize=(450, height), invariant=1)
    pdf.setTitle(name)
    pdf.setLineCap(1)
    return pdf


def stroke(pdf, active, highlight=False):
    pdf.setStrokeColor((ACCENT if highlight else INK) if active else PALE)
    pdf.setLineWidth(2 if active else 1)
    pdf.setDash([] if active else [3, 3])


def label(pdf, x, y, text, size=10, color=INK, font="Helvetica"):
    pdf.setFillColor(color)
    pdf.setFont(font, size)
    pdf.drawCentredString(x, y, text)


def vertex(pdf, x, y, text, color=INK):
    pdf.setFillColor(WHITE)
    pdf.setStrokeColor(color)
    pdf.setLineWidth(1.2)
    pdf.setDash([])
    pdf.circle(x, y, 6.6, stroke=1, fill=1)
    label(pdf, x, y-3.1, text, 9, color, "Helvetica-Bold")


def triangles():
    pdf = sheet("traversals", 94)
    for i in range(3):
        x = 75 + 150*i
        ys = [84, 54, 24]
        for j, y in enumerate(ys):
            stroke(pdf, i != j, True)
            pdf.line(x-32, y, x+32, y)
        for sign in (-1, 1):
            a = x + sign*32
            b = a + sign*33
            for j in (0, 1):
                stroke(pdf, i in (j, j+1))
                pdf.line(a, ys[j], a, ys[j+1])
            stroke(pdf, i != 1)
            pdf.bezier(a, ys[0], b, ys[0], b, ys[2], a, ys[2])
            for j, y in enumerate(ys):
                vertex(pdf, a, y, str(j+1))
        label(pdf, x, 1.5, f"Type {i+1}", 10, INK, "Helvetica-Bold")
    pdf.save()


def skeleton():
    pdf = sheet("skeleton", 112)
    for i in range(1, 4):
        x = 75 + (i-1)*150
        coords = [(x, 50), (x, 101), (x-49, 26), (x+49, 26)]
        for j, (a, b) in enumerate(coords):
            for k in range(j+1, 4):
                skip = (j == 0 and k == i) or (j != 0 and i not in (j, k))
                stroke(pdf, not skip, j == 0)
                pdf.line(a, b, *coords[k])
        for j, (a, b) in enumerate(coords):
            vertex(pdf, a, b, str(j) if j else "z", ACCENT if j == 0 else INK)
        label(pdf, x, 1.5, f"Skip z{i} and " + "".join(str(j) for j in range(1, 4) if j != i), 10)
    pdf.save()


def shifts():
    pdf = sheet("shifts", 80)
    for i in range(3):
        x = 75 + 150*i
        top = [(x+40*j, 68) for j in (-1, 0, 1)]
        bottom = [(x+40*j, 26) for j in (-1, 0, 1)]
        a, b, c = top[i:] + top[:i]
        path = (bottom[0], a, b, bottom[1], c, bottom[2])
        stroke(pdf, True)
        for j in (0, 2, 3, 4):
            pdf.line(*path[j], *path[j+1])
        stroke(pdf, True, True)
        if i == 2:
            pdf.bezier(*a, x+23, 43, x-23, 43, *b)
        else:
            pdf.line(*a, *b)
        for j in range(3):
            vertex(pdf, *top[j], "uvw"[j], ACCENT)
            vertex(pdf, *bottom[j], "ayb"[j])
        label(pdf, x, 2, "a" + "uvw"[i] + "uvw"[(i+1)%3] + "y" + "uvw"[(i+2)%3] + "b", 11, INK, "Times-Italic")
    pdf.save()


if __name__ == "__main__":
    triangles()
    skeleton()
    shifts()
