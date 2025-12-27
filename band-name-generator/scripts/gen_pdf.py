"""Minimal PDF generator for plain-text markdown files.

Writes a simple multi-page PDF using built-in fonts. Not a full renderer, but suitable for short reports.
"""

import sys
from pathlib import Path

REPORT = Path(__file__).resolve().parents[1] / 'REPORT.md'
OUT = Path(__file__).resolve().parents[1] / 'report.pdf'

if not REPORT.exists():
    print('REPORT.md not found')
    sys.exit(1)

text = REPORT.read_text(encoding='utf-8')
lines = []
for raw in text.splitlines():
    if raw.strip() == '':
        lines.append('')
        continue
    # naive wrap to 90 chars
    while len(raw) > 90:
        part = raw[:90]
        # backtrack to last space
        idx = part.rfind(' ')
        if idx > 60:
            lines.append(raw[:idx])
            raw = raw[idx+1:]
        else:
            lines.append(part)
            raw = raw[90:]
    lines.append(raw)

# Build PDF objects
objs = []
obj_offsets = []

# PDF header
pdf = ['%PDF-1.4\n']

def add_obj(s):
    obj_offsets.append(len('\n'.join(pdf).encode('utf-8')))
    pdf.append(s)
    return len(obj_offsets)

# Font object (Type1 Helvetica)
font_obj_id = add_obj('1 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n')

# Prepare page content streams (one page = ~50 lines)
lines_per_page = 48
pages = [lines[i:i+lines_per_page] for i in range(0, len(lines), lines_per_page)]
content_ids = []
for p in pages:
    # Build page text content
    content_lines = ['BT\n/F1 12 Tf\n72 750 Td\n']
    y = 0
    for ln in p:
        safe = ln.replace('(', '\(').replace(')', '\)')
        content_lines.append(f'({safe}) Tj\n0 -14 Td\n')
    content_lines.append('ET\n')
    content = ''.join(content_lines)
    stream = f'{len(content.encode("utf-8"))}\nstream\n{content}\nendstream\n'
    cid = add_obj(f'{2+len(content_ids)} 0 obj\n<< /Length {len(content.encode("utf-8"))} >>\n{stream}endobj\n')
    content_ids.append(cid + 1)  # object numbers are 1-based and we added font as first obj

# Now create pages objects
page_obj_ids = []
start_page_id = 2 + len(content_ids)
for i, cid in enumerate(content_ids):
    page_num = start_page_id + i
    pc = f'{page_num} 0 obj\n<< /Type /Page /Parent {start_page_id + len(content_ids)} 0 R /Resources << /Font << /F1 1 0 R >> >> /Contents {2 + i} 0 R /MediaBox [0 0 612 792] >>\nendobj\n'
    add_obj(pc)
    page_obj_ids.append(page_num)

# Pages tree
kids = ' '.join(f'{pid} 0 R' for pid in page_obj_ids)
pages_tree_id = add_obj(f'{start_page_id + len(content_ids)} 0 obj\n<< /Type /Pages /Kids [{kids}] /Count {len(page_obj_ids)} >>\nendobj\n')

# Catalog
catalog_id = add_obj(f'{start_page_id + len(content_ids) +1} 0 obj\n<< /Type /Catalog /Pages {start_page_id + len(content_ids)} 0 R >>\nendobj\n')

# xref
xref_offset = len('\n'.join(pdf).encode('utf-8'))
pdf.append('xref\n')
pdf.append(f'0 {len(obj_offsets)+1}\n')
pdf.append('0000000000 65535 f \n')
for off in obj_offsets:
    pdf.append(f'{off:010d} 00000 n \n')

pdf.append(f'trailer\n<< /Size {len(obj_offsets)+1} /Root {catalog_id} 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n')

OUT.write_bytes('\n'.join(pdf).encode('utf-8'))
print('Wrote', OUT)
