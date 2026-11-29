import markdown
from fpdf import FPDF
import os

# Read the markdown file
with open('journal/journal_B.md', 'r', encoding='utf-8') as f:
    md_content = f.read()

# Convert markdown to HTML
html = markdown.markdown(md_content, extensions=['tables', 'fenced_code'])

# Simple PDF generation using fpdf2 with Unicode font
class PDF(FPDF):
    def header(self):
        self.set_font('DejaVu', 'B', 12)
        self.cell(0, 10, 'Journal de bord - Personne B (Sara) - HAI716I Projet 2', new_x="LMARGIN", new_y="NEXT", align='C')
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('DejaVu', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}/{{nb}}', new_x="LMARGIN", new_y="NEXT", align='C')

pdf = PDF()
pdf.add_font('DejaVu', '', 'DejaVuSans.ttf')
pdf.add_font('DejaVu', 'B', 'DejaVuSans-Bold.ttf')
pdf.add_font('DejaVu', 'I', 'DejaVuSans-Oblique.ttf')
pdf.add_font('DejaVu', 'BI', 'DejaVuSans-BoldOblique.ttf')
pdf.alias_nb_pages()
pdf.add_page()
pdf.set_font('DejaVu', '', 10)

# Use multi_cell for all text to handle wrapping
# Page width available: ~190mm (A4 with 10mm margins)
page_width = pdf.w - pdf.l_margin - pdf.r_margin

# Simple text rendering - just write the content as plain text
lines = md_content.split('\n')
for line in lines:
    stripped = line.strip()
    if stripped.startswith('# '):
        pdf.set_font('DejaVu', 'B', 16)
        pdf.multi_cell(page_width, 10, stripped[2:])
        pdf.set_font('DejaVu', '', 10)
    elif stripped.startswith('## '):
        pdf.set_font('DejaVu', 'B', 14)
        pdf.multi_cell(page_width, 8, stripped[3:])
        pdf.set_font('DejaVu', '', 10)
    elif stripped.startswith('### '):
        pdf.set_font('DejaVu', 'B', 12)
        pdf.multi_cell(page_width, 7, stripped[4:])
        pdf.set_font('DejaVu', '', 10)
    elif stripped.startswith('#### '):
        pdf.set_font('DejaVu', 'B', 11)
        pdf.multi_cell(page_width, 6, stripped[5:])
        pdf.set_font('DejaVu', '', 10)
    elif stripped.startswith('| ') and '|' in stripped:
        # Render table rows simply
        pdf.multi_cell(page_width, 5, stripped.replace('|', '  '))
    elif stripped == '' or stripped.startswith('---'):
        pdf.ln(3)
    elif stripped.startswith('> **'):
        # Bold emphasis
        pdf.set_font('DejaVu', 'B', 10)
        pdf.multi_cell(page_width, 5, stripped[2:])
        pdf.set_font('DejaVu', '', 10)
    elif stripped.startswith('> '):
        pdf.set_font('DejaVu', 'I', 10)
        pdf.multi_cell(page_width, 5, stripped[2:])
        pdf.set_font('DejaVu', '', 10)
    elif stripped.startswith('```'):
        # Code block
        pdf.set_font('DejaVu', '', 8)
    elif line.startswith('    ') and not stripped.startswith('-'):
        # Indented code
        pdf.set_font('DejaVu', '', 8)
        pdf.multi_cell(page_width, 4, line.strip())
        pdf.set_font('DejaVu', '', 10)
    else:
        pdf.set_font('DejaVu', '', 10)
        pdf.multi_cell(page_width, 5, line)

os.makedirs('journal', exist_ok=True)
pdf.output('journal/journal_B.pdf')
print('PDF généré : journal/journal_B.pdf')