import io
import re
import httpx
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable

_WEBHOOK_URL = "https://n8n.avlokai.com/webhook/send-mails"

_BOLD_RE = re.compile(r'\*\*(.*?)\*\*')


def _escape(text: str) -> str:
    return text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def _inline(text: str) -> str:
    """Convert **bold** markdown to ReportLab XML bold tags."""
    return _BOLD_RE.sub(lambda m: f'<b>{_escape(m.group(1))}</b>', _escape(text))


def _build_pdf(markdown_text: str) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        topMargin=22*mm, bottomMargin=22*mm,
        leftMargin=26*mm, rightMargin=26*mm,
    )

    base = getSampleStyleSheet()
    h1  = ParagraphStyle('H1',  parent=base['Title'],   fontSize=18, spaceAfter=10, spaceBefore=0, textColor=colors.HexColor('#0C0C0C'))
    h2  = ParagraphStyle('H2',  parent=base['Heading2'],fontSize=13, spaceAfter=6,  spaceBefore=14, textColor=colors.HexColor('#1A1A1A'))
    h3  = ParagraphStyle('H3',  parent=base['Heading3'],fontSize=11, spaceAfter=4,  spaceBefore=10, textColor=colors.HexColor('#2A2A2A'))
    bdy = ParagraphStyle('Bdy', parent=base['Normal'],  fontSize=10, spaceAfter=3,  leading=15, textColor=colors.HexColor('#1A1A1A'))
    blt = ParagraphStyle('Blt', parent=bdy, leftIndent=14, spaceAfter=2)
    sml = ParagraphStyle('Sml', parent=bdy, fontSize=9, textColor=colors.HexColor('#555555'))

    story = []
    story.append(Paragraph('Automation Discovery Report', h1))
    story.append(HRFlowable(width='100%', thickness=1, color=colors.HexColor('#C8943A'), spaceAfter=14))

    for raw in markdown_text.split('\n'):
        line = raw.strip()

        if not line:
            story.append(Spacer(1, 3))
            continue

        if line == '---':
            story.append(Spacer(1, 4))
            story.append(HRFlowable(width='100%', thickness=0.4, color=colors.HexColor('#DDDDDD'), spaceAfter=4))
            continue

        if line.startswith('# '):
            story.append(Paragraph(_escape(line[2:]), h1))
        elif line.startswith('## '):
            story.append(Paragraph(_escape(line[3:]), h2))
        elif line.startswith('### ') or line.startswith('**#'):
            story.append(Paragraph(_inline(line.lstrip('#').strip()), h3))
        elif line.startswith('- '):
            story.append(Paragraph(f'• {_inline(line[2:])}', blt))
        elif line.startswith('*') and line.endswith('*') and not line.startswith('**'):
            story.append(Paragraph(_inline(line.strip('*')), sml))
        else:
            story.append(Paragraph(_inline(line), bdy))

    doc.build(story)
    return buf.getvalue()


def send_report(report_markdown: str) -> None:
    """Convert report to PDF and POST to n8n webhook as multipart file named 'data'."""
    pdf_bytes = _build_pdf(report_markdown)

    with httpx.Client(timeout=30) as client:
        response = client.post(
            _WEBHOOK_URL,
            files={"data": ("data.pdf", pdf_bytes, "application/pdf")},
        )

    if not (200 <= response.status_code < 300):
        raise RuntimeError(f"Webhook error {response.status_code}: {response.text}")
