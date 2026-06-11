from __future__ import annotations

import argparse
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.platypus import Paragraph, Preformatted, SimpleDocTemplate, Spacer


def register_fonts() -> None:
    """注册中文字体，保证中文 PDF 可以正常显示。"""
    pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))


def build_styles() -> dict[str, ParagraphStyle]:
    """创建导出 PDF 所需的样式。"""
    styles = getSampleStyleSheet()
    text_color = colors.white

    body = ParagraphStyle(
        "BodyCN",
        parent=styles["BodyText"],
        fontName="STSong-Light",
        fontSize=11,
        leading=16,
        spaceAfter=6,
        textColor=text_color,
    )
    heading1 = ParagraphStyle(
        "Heading1CN",
        parent=styles["Heading1"],
        fontName="STSong-Light",
        fontSize=20,
        leading=24,
        spaceAfter=12,
        textColor=text_color,
    )
    heading2 = ParagraphStyle(
        "Heading2CN",
        parent=styles["Heading2"],
        fontName="STSong-Light",
        fontSize=15,
        leading=20,
        spaceAfter=10,
        textColor=text_color,
    )
    heading3 = ParagraphStyle(
        "Heading3CN",
        parent=styles["Heading3"],
        fontName="STSong-Light",
        fontSize=12,
        leading=16,
        spaceAfter=8,
        textColor=text_color,
    )
    bullet = ParagraphStyle(
        "BulletCN",
        parent=body,
        leftIndent=14,
        firstLineIndent=-8,
    )
    code = ParagraphStyle(
        "CodeBlock",
        parent=body,
        fontName="Courier",
        fontSize=9,
        leading=12,
        leftIndent=8,
        textColor=text_color,
        backColor=colors.HexColor("#111111"),
    )

    return {
        "body": body,
        "heading1": heading1,
        "heading2": heading2,
        "heading3": heading3,
        "bullet": bullet,
        "code": code,
    }


def draw_page_background(canvas, doc) -> None:
    """绘制黑色页面背景。"""
    canvas.saveState()
    canvas.setFillColor(colors.black)
    canvas.rect(0, 0, doc.pagesize[0], doc.pagesize[1], fill=1, stroke=0)
    canvas.restoreState()


def flush_code_block(
    story: list,
    code_lines: list[str],
    styles: dict[str, ParagraphStyle],
) -> None:
    """把缓存的代码块写入 story。"""
    if not code_lines:
        return
    story.append(Preformatted("\n".join(code_lines), styles["code"]))
    story.append(Spacer(1, 4))
    code_lines.clear()


def markdown_to_story(markdown_text: str, styles: dict[str, ParagraphStyle]) -> list:
    """把简单 Markdown 转成 ReportLab story。"""
    story: list = []
    in_code_block = False
    code_lines: list[str] = []

    for raw_line in markdown_text.splitlines():
        line = raw_line.rstrip()
        stripped = line.strip()

        if stripped.startswith("```"):
            if in_code_block:
                flush_code_block(story, code_lines, styles)
                in_code_block = False
            else:
                in_code_block = True
            continue

        if in_code_block:
            code_lines.append(line)
            continue

        if not stripped:
            story.append(Spacer(1, 4))
            continue

        if stripped.startswith("# "):
            story.append(Paragraph(escape(stripped[2:]), styles["heading1"]))
            continue

        if stripped.startswith("## "):
            story.append(Paragraph(escape(stripped[3:]), styles["heading2"]))
            continue

        if stripped.startswith("### "):
            story.append(Paragraph(escape(stripped[4:]), styles["heading3"]))
            continue

        if stripped.startswith("- "):
            story.append(Paragraph(f"• {escape(stripped[2:])}", styles["bullet"]))
            continue

        story.append(Paragraph(escape(stripped), styles["body"]))

    flush_code_block(story, code_lines, styles)
    return story


def export_markdown_to_pdf(markdown_path: Path, output_path: Path | None = None) -> Path:
    """把单个 Markdown 文件导出成 PDF。"""
    if not markdown_path.exists():
        raise FileNotFoundError(f"没有找到 Markdown 文件：{markdown_path}")

    target_path = output_path or markdown_path.with_suffix(".pdf")
    target_path.parent.mkdir(parents=True, exist_ok=True)

    register_fonts()
    styles = build_styles()
    markdown_text = markdown_path.read_text(encoding="utf-8")
    story = markdown_to_story(markdown_text, styles)

    doc = SimpleDocTemplate(
        str(target_path),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title=markdown_path.stem,
    )
    doc.build(
        story,
        onFirstPage=draw_page_background,
        onLaterPages=draw_page_background,
    )
    return target_path


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Export markdown daily notes to PDF."
    )
    parser.add_argument(
        "source",
        help="Markdown file path or notes directory path.",
    )
    parser.add_argument(
        "--output",
        help="Optional output PDF path when exporting a single markdown file.",
    )
    return parser


def main() -> None:
    parser = build_argument_parser()
    args = parser.parse_args()

    source_path = Path(args.source)

    if source_path.is_dir():
        markdown_files = sorted(source_path.glob("day-*.md"))
        if not markdown_files:
            raise FileNotFoundError(f"{source_path} 目录下没有找到 day-*.md 文件。")

        for markdown_file in markdown_files:
            pdf_path = export_markdown_to_pdf(markdown_file)
            print(f"Exported: {pdf_path}")
        return

    output_path = Path(args.output) if args.output else None
    pdf_path = export_markdown_to_pdf(source_path, output_path)
    print(f"Exported: {pdf_path}")


if __name__ == "__main__":
    main()
