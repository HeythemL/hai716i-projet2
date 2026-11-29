#!/usr/bin/env python3
"""Convert journal_A.md to PDF using fpdf2 with DejaVu fonts."""

import re
from fpdf import FPDF

# Read markdown
with open('journal_A.md', 'r', encoding='utf-8') as f:
    md_text = f.read()


class PDF(FPDF):
    def header(self):
        self.set_font('DejaVu', '', 8)
        self.cell(0, 5, 'Journal A - Projet 2.2', align='C')
        self.ln(8)

    def footer(self):
        self.set_y(-15)
        self.set_font('DejaVu', '', 8)
        self.cell(0, 10, f'Page {self.page_no()}/{{nb}}', align='C')


pdf = PDF()
pdf.alias_nb_pages()
pdf.add_font('DejaVu', '', 'DejaVuSans.ttf', uni=True)
pdf.add_font('DejaVu', 'B', 'DejaVuSans-Bold.ttf', uni=True)
pdf.add_font('DejaVu', 'I', 'DejaVuSans-Oblique.ttf', uni=True)
pdf.add_font('DejaVu', 'BI', 'DejaVuSans-BoldOblique.ttf', uni=True)
pdf.set_auto_page_break(auto=True, margin=20)
pdf.add_page()
pdf.set_font('DejaVu', '', 10)

# Parse markdown line by line
lines = md_text.split('\n')
in_code = False
code_buffer = []

for line in lines:
    stripped = line.strip()

    # Code blocks
    if stripped.startswith('```'):
        if not in_code:
            in_code = True
            code_buffer = []
            pdf.set_font('DejaVu', '', 8)
            pdf.set_fill_color(240, 240, 240)
        else:
            in_code = False
            # Render code block
            for cline in code_buffer:
                pdf.cell(0, 4, cline, fill=True, new_x='LMARGIN', new_y='NEXT')
            pdf.ln(2)
        continue

    if in_code:
        code_buffer.append(line)
        continue

    # Headers
    if stripped.startswith('# '):
        pdf.set_font('DejaVu', 'B', 16)
        pdf.cell(0, 10, stripped[2:], new_x='LMARGIN', new_y='NEXT')
        pdf.ln(2)
    elif stripped.startswith('## '):
        pdf.set_font('DejaVu', 'B', 14)
        pdf.cell(0, 8, stripped[3:], new_x='LMARGIN', new_y='NEXT')
        pdf.ln(1)
    elif stripped.startswith('### '):
        pdf.set_font('DejaVu', 'B', 12)
        pdf.cell(0, 7, stripped[4:], new_x='LMARGIN', new_y='NEXT')
        pdf.ln(1)
    elif stripped.startswith('#### '):
        pdf.set_font('DejaVu', 'B', 11)
        pdf.cell(0, 6, stripped[5:], new_x='LMARGIN', new_y='NEXT')
        pdf.ln(1)
    # Table rows (simple handling)
    elif stripped.startswith('|') and stripped.endswith('|') and not stripped.startswith('|---'):
        pdf.set_font('DejaVu', '', 8)
        cells = [c.strip() for c in stripped.split('|')[1:-1]]
        col_w = 190 / max(len(cells), 1)
        for c in cells:
            # Truncate if too long
            display = c[:int(col_w / 1.8)]
            pdf.cell(col_w, 5, display, border=1, new_x='RIGHT', new_y='TOP')
        pdf.ln(5)
    # Bold/italic inline - simple text
    elif stripped:
        pdf.set_font('DejaVu', '', 10)
        # Handle bold **text**
        parts = re.split(r'(\*\*.*?\*\*)', line)
        for part in parts:
            if part.startswith('**') and part.endswith('**'):
                pdf.set_font('DejaVu', 'B', 10)
                pdf.write(5, part[2:-2])
                pdf.set_font('DejaVu', '', 10)
            else:
                pdf.write(5, part)
        pdf.ln(5)
    else:
        pdf.ln(3)

pdf.output('journal_A.pdf')
print('PDF generated: journal_A.pdf')