#!/usr/bin/env python3
"""Shared helpers for the internal software copyright material profile."""

from __future__ import annotations

import json
import re
import zipfile
from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor


FIELD_PREFIX = "➤"
DEFAULT_SOFTWARE_NAME = "待确认软件"
DEFAULT_VERSION = "V1.0"
NAME_SUFFIXES = ("系统", "平台", "软件", "APP", "小程序")
HIGH_RISK_NAME_WORDS = ("政治", "金融", "游戏", "知识产权", "版权", "人工智能", "AI")
FORBIDDEN_SOURCE_PATTERNS = (
    "node_modules/",
    "dist/",
    "build/",
    ".next/",
    ".nuxt/",
    "venv/",
    ".venv/",
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
)


def read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def safe_filename(value: str) -> str:
    value = re.sub(r'[\\/:*?"<>|]+', "_", str(value or "")).strip()
    return value or "软件"


def effective_len(value: str) -> int:
    return len(str(value or "").replace(" ", "").replace("\n", ""))


def normalize_version(value: str) -> str:
    raw = str(value or "").strip()
    if not raw:
        return DEFAULT_VERSION
    return raw if raw.upper().startswith("V") else f"V{raw}"


def strip_pending_hint(value: str) -> str:
    text = str(value or "").strip()
    if "待用户确认" not in text:
        return text
    match = re.search(r"建议[:：]\s*([^；;)）]+)", text)
    if match:
        return match.group(1).strip()
    return text.replace("待用户确认", "").strip("（）:：；; ") or ""


def parse_application_fields(workdir: Path) -> dict[str, str]:
    path = workdir / "草稿" / "申请表信息.md"
    fields: dict[str, str] = {}
    if not path.exists():
        return fields
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped.startswith(FIELD_PREFIX) or "：" not in stripped:
            continue
        key, value = stripped[len(FIELD_PREFIX) :].split("：", 1)
        fields[key.strip()] = strip_pending_hint(value.strip())
    return fields


def software_name(fields: dict[str, str], fallback: str = "") -> str:
    return fields.get("软件全称") or fallback or DEFAULT_SOFTWARE_NAME


def version(fields: dict[str, str], fallback: str = "") -> str:
    return normalize_version(fields.get("版本号") or fallback or DEFAULT_VERSION)


def configure_document(document: Document, font_name: str = "SimSun", size: float = 10.5) -> None:
    section = document.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.2)
    section.bottom_margin = Cm(2.2)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.2)
    style = document.styles["Normal"]
    style.font.name = font_name
    style.font.size = Pt(size)
    style.font.color.rgb = RGBColor(0, 0, 0)
    style._element.rPr.rFonts.set(qn("w:eastAsia"), font_name)


def set_run_font(run: Any, font_name: str = "SimSun", size: float = 10.5) -> None:
    run.font.name = font_name
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor(0, 0, 0)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font_name)


def add_title(document: Document, text: str) -> None:
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run(text)
    run.bold = True
    set_run_font(run, "SimSun", 16)


def add_heading(document: Document, text: str, level: int = 1) -> None:
    paragraph = document.add_paragraph()
    run = paragraph.add_run(text)
    run.bold = True
    set_run_font(run, "SimSun", 13 if level == 1 else 11)


def add_para(document: Document, text: str = "", font_name: str = "SimSun", size: float = 10.5) -> None:
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.first_line_indent = Cm(0.74)
    paragraph.paragraph_format.line_spacing = Pt(20)
    paragraph.paragraph_format.space_after = Pt(4)
    run = paragraph.add_run(str(text or ""))
    set_run_font(run, font_name, size)


def add_plain_para(document: Document, text: str = "", font_name: str = "SimSun", size: float = 10.5) -> None:
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.line_spacing = Pt(18)
    paragraph.paragraph_format.space_after = Pt(2)
    run = paragraph.add_run(str(text or ""))
    set_run_font(run, font_name, size)


def add_page_break(document: Document) -> None:
    paragraph = document.add_paragraph()
    paragraph.add_run().add_break(WD_BREAK.PAGE)


def add_field_table(document: Document, rows: list[tuple[str, str]], widths: tuple[float, float] = (5.0, 11.0)) -> None:
    table = document.add_table(rows=0, cols=2)
    table.style = "Table Grid"
    for key, value in rows:
        cells = table.add_row().cells
        cells[0].text = key
        cells[1].text = value
        cells[0].width = Cm(widths[0])
        cells[1].width = Cm(widths[1])
        for cell in cells:
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    set_run_font(run, "SimSun", 10)


def docx_text(path: Path) -> str:
    if not path.exists():
        return ""
    with zipfile.ZipFile(path) as archive:
        xml = archive.read("word/document.xml").decode("utf-8", errors="ignore")
    return "".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", xml))


def docx_stats(path: Path) -> dict[str, int]:
    if not path.exists():
        return {"chars": 0, "images": 0, "page_breaks": 0}
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        xml = archive.read("word/document.xml").decode("utf-8", errors="ignore")
    return {
        "chars": len("".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", xml))),
        "images": sum(1 for name in names if name.startswith("word/media/")),
        "page_breaks": xml.count('w:type="page"') + xml.count("w:type='page'"),
    }


def copy_rule_file(skill_dir: Path, final_dir: Path) -> Path | None:
    source = skill_dir / "references" / "internal_material_rules.md"
    if not source.exists():
        return None
    target = final_dir / "软著材料生成规则.md"
    target.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
    return target


def validation_issue(condition: bool, message: str, issues: list[str]) -> None:
    if condition:
        issues.append(message)


def split_markdown_sections(text: str) -> list[tuple[str, list[str]]]:
    sections: list[tuple[str, list[str]]] = []
    current_title = ""
    current_lines: list[str] = []
    for line in text.splitlines():
        match = re.match(r"^#{1,3}\s+(.+)$", line.strip())
        if match:
            if current_title or current_lines:
                sections.append((current_title, current_lines))
            current_title = match.group(1).strip()
            current_lines = []
        else:
            current_lines.append(line)
    if current_title or current_lines:
        sections.append((current_title, current_lines))
    return sections
