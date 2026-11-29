#!/usr/bin/env python3
"""Convert journal_A.md to PDF using reportlab."""

import re
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.lib.colors import HexColor
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Preformatted, KeepTogether
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# Register DejaVu fonts
pdfmetrics.registerFont(TTFont('DejaVu', 'DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('DejaVu-Bold', 'DejaVuSans-Bold.ttf'))
pdfmetrics.registerFont(TTFont('DejaVu-Oblique', 'DejaVuSans-Oblique.ttf'))
pdfmetrics.registerFont(TTFont('DejaVu-BoldOblique', 'DejaVuSans-BoldOblique.ttf'))
pdfmetrics.registerFontFamily('DejaVu', normal='DejaVu', bold='DejaVu-Bold', italic='DejaVu-Oblique', boldItalic='DejaVu-BoldOblique')

# Read markdown
with open('journal_A.md', 'r', encoding='utf-8') as f:
    md_text = f.read()

# Styles
styles = getSampleStyleSheet()
style_normal = ParagraphStyle('NormalDejaVu', parent=styles['Normal'], fontName='DejaVu', fontSize=10, leading=14, alignment=TA_JUSTIFY)
style_bold = ParagraphStyle('BoldDejaVu', parent=styles['Normal'], fontName='DejaVu-Bold', fontSize=10, leading=14)
style_h1 = ParagraphStyle('H1DejaVu', parent=styles['Normal'], fontName='DejaVu-Bold', fontSize=18, leading=22, spaceAfter=12, spaceBefore=12)
style_h2 = ParagraphStyle('H2DejaVu', parent=styles['Normal'], fontName='DejaVu-Bold', fontSize=14, leading=18, spaceAfter=8, spaceBefore=10)
style_h3 = ParagraphStyle('H3DejaVu', parent=styles['Normal'], fontName='DejaVu-Bold', fontSize=12, leading=16, spaceAfter=6, spaceBefore=8)
style_code = ParagraphStyle('CodeDejaVu', parent=styles['Normal'], fontName='DejaVu', fontSize=8, leading=10, backColor=HexColor('#f0f0f0'), leftIndent=20)
style_table_header = ParagraphStyle('TableHeader', parent=styles['Normal'], fontName='DejaVu-Bold', fontSize=8, leading=10)
style_table_cell = ParagraphStyle('TableCell', parent=styles['Normal'], fontName='DejaVu', fontSize=8, leading=10)

def parse_markdown(text):
    """Parse markdown and return list of flowables."""
    flowables = []
    lines = text.split('\n')
    i = 0
    in_code_block = False
    code_lines = []
    table_rows = []

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Code blocks
        if stripped.startswith('```'):
            if not in_code_block:
                in_code_block = True
                code_lines = []
            else:
                in_code_block = False
                # Add code block as preformatted
                code_text = '\n'.join(code_lines)
                flowables.append(Preformatted(code_text, style_code))
                flowables.append(Spacer(1, 6))
            i += 1
            continue

        if in_code_block:
            code_lines.append(line)
            i += 1
            continue

        # Tables - collect consecutive table rows
        if stripped.startswith('|') and stripped.endswith('|') and not stripped.startswith('|---'):
            table_rows.append(line)
            i += 1
            # Check if next line is also table
            while i < len(lines) and lines[i].strip().startswith('|') and lines[i].strip().endswith('|'):
                if not lines[i].strip().startswith('|---'):
                    table_rows.append(lines[i])
                i += 1
            # Build table
            if table_rows:
                flowables.append(build_table(table_rows))
                flowables.append(Spacer(1, 6))
                table_rows = []
            continue

        # Headers
        if stripped.startswith('# '):
            flowables.append(Paragraph(stripped[2:], style_h1))
        elif stripped.startswith('## '):
            flowables.append(Paragraph(stripped[3:], style_h2))
        elif stripped.startswith('### '):
            flowables.append(Paragraph(stripped[4:], style_h3))
        elif stripped.startswith('#### '):
            flowables.append(Paragraph(stripped[5:], style_h3))
        # Horizontal rule
        elif stripped == '---':
            flowables.append(Spacer(1, 12))
        # Regular paragraph
        elif stripped:
            # Process bold **text** and `code`
            processed = process_inline(line)
            flowables.append(Paragraph(processed, style_normal))
        else:
            flowables.append(Spacer(1, 4))

        i += 1

    return flowables

def process_inline(text):
    """Process inline markdown: **bold**, `code`."""
    # Bold
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    # Inline code
    text = re.sub(r'`(.+?)`', r'<font face="DejaVu" color="#333333">\1</font>', text)
    # Escape special chars
    text = text.replace('&', '&').replace('<', '<').replace('>', '>')
    # Restore our tags
    text = text.replace('<b>', '<b>').replace('</b>', '</b>')
    text = text.replace('<font face="DejaVu" color="#333333">', '<font face="DejaVu" color="#333333">')
    text = text.replace('</font>', '</font>')
    return text

def build_table(rows):
    """Build a reportlab Table from markdown table rows."""
    data = []
    for row in rows:
        cells = [c.strip() for c in row.split('|')[1:-1]]
        data.append(cells)

    if not data:
        return Spacer(1, 0)

    # Create table with Paragraphs for styling
    table_data = []
    for r_idx, row in enumerate(data):
        table_row = []
        for c_idx, cell in enumerate(row):
            style = style_table_header if r_idx == 0 else style_table_cell
            table_row.append(Paragraph(cell, style))
        table_data.append(table_row)

    col_count = len(data[0])
    col_width = 480 / col_count  # A4 width ~ 540pt, margins ~ 60pt

    table = Table(table_data, colWidths=[col_width] * col_count)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#e0e0e0')),
        ('GRID', (0, 0), (-1, -1), 0.5, HexColor('#999999')),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
    ]))
    return table

# Build PDF
doc = SimpleDocTemplate(
    'journal_A.pdf',
    pagesize=A4,
    leftMargin=2*cm,
    rightMargin=2*cm,
    topMargin=2*cm,
    bottomMargin=2*cm,
    title='Journal A - Projet 2.2',
    author='Personne A'
)

flowables = parse_markdown(md_text)
doc.build(flowables)
print('PDF generated: journal_A.pdf')