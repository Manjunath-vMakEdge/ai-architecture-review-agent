"""Generate the two synthetic binary fixtures with authoring-only dependencies."""

from pathlib import Path

from docx import Document
from docx.shared import Pt
from reportlab.pdfgen.canvas import Canvas

OUTPUT = Path(__file__).resolve().parent


def main() -> None:
    pdf = Canvas(str(OUTPUT / "architecture.pdf"), invariant=1)
    pdf.setFont("Helvetica-Bold", 22)
    pdf.drawString(72, 720, "Cedar Relay")
    pdf.setFont("Helvetica", 12)
    pdf.drawString(72, 685, "A synthetic event relay serves two regions.")
    pdf.showPage()
    pdf.setFont("Helvetica", 12)
    pdf.drawString(72, 720, "Queue lag target is 30 seconds.")
    pdf.save()

    document = Document()
    document.styles["Normal"].font.name = "Times New Roman"
    document.styles["Normal"].font.size = Pt(11)
    document.add_heading("Cedar Relay", level=1)
    document.add_paragraph("A synthetic event relay serves two regions.")
    document.add_heading("Operations", level=2)
    table = document.add_table(rows=2, cols=2, style="Table Grid")
    for row, values in zip(
        table.rows, (("Signal", "Target"), ("Queue lag", "30 seconds")), strict=True
    ):
        for cell, value in zip(row.cells, values, strict=True):
            cell.text = value
    document.save(OUTPUT / "architecture.docx")


if __name__ == "__main__":
    main()
