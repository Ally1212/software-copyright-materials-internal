#!/usr/bin/env python3
"""Build 02-软件使用说明书.docx for the internal profile."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from docx import Document
from docx.shared import Inches

from internal_common import (
    add_heading,
    add_page_break,
    add_para,
    add_plain_para,
    add_title,
    configure_document,
    parse_application_fields,
    read_json,
    software_name,
    split_markdown_sections,
    version,
)


def visible_text(line: str) -> str:
    return re.sub(r"[*_`#>-]+", "", line).strip()


def image_path_from_markdown(line: str) -> str:
    match = re.search(r"!\[[^\]]*\]\(([^)]+)\)", line)
    return match.group(1).strip() if match else ""


def add_image_or_placeholder(document: Document, base_dir: Path, line: str, title: str) -> bool:
    raw_path = image_path_from_markdown(line)
    if not raw_path:
        return False
    image_path = (base_dir / raw_path).resolve()
    if image_path.exists():
        try:
            document.add_picture(str(image_path), width=Inches(5.8))
            add_plain_para(document, title)
            return True
        except Exception:
            pass
    add_plain_para(document, f"【截图预留：请在此处插入“{title}”页面或操作结果截图。】")
    return True


def add_markdown_body(document: Document, base_dir: Path, lines: list[str], section_title: str) -> int:
    screenshot_count = 0
    in_fence = False
    table_lines: list[str] = []
    for raw in lines:
        stripped = raw.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if not stripped:
            continue
        if stripped.startswith("|") and stripped.endswith("|"):
            table_lines.append(stripped)
            continue
        if table_lines:
            add_plain_para(document, " ".join(visible_text(row).replace("|", " ") for row in table_lines if "---" not in row))
            table_lines = []
        if add_image_or_placeholder(document, base_dir, stripped, section_title):
            screenshot_count += 1
            continue
        text = visible_text(stripped)
        if not text:
            continue
        if "截图预留" in text:
            add_plain_para(document, text)
            screenshot_count += 1
        else:
            add_para(document, text)
    if table_lines:
        add_plain_para(document, " ".join(visible_text(row).replace("|", " ") for row in table_lines if "---" not in row))
    return screenshot_count


def fallback_sections(workdir: Path) -> list[tuple[str, list[str]]]:
    business = read_json(workdir / "草稿" / "业务理解.json")
    modules = business.get("manual_modules") or []
    sections: list[tuple[str, list[str]]] = [
        ("一、软件概述", [business.get("product_positioning") or business.get("core_value") or "本软件用于支持用户完成核心业务流程。"]),
        ("二、运行环境与总体流程", ["系统采用浏览器或客户端访问方式运行，用户登录后进入工作台并按照页面提示完成业务处理。"]),
    ]
    for index, item in enumerate(modules, start=3):
        title = str(item.get("title") or f"功能模块{index}").strip()
        body = [
            str(item.get("purpose") or ""),
            str(item.get("entry") or ""),
            "；".join(str(step) for step in item.get("operation_steps", []) if step),
            "；".join(str(feedback) for feedback in item.get("feedback", []) if feedback),
            f"【截图预留：请在此处插入“{title}”页面或操作结果截图。】",
        ]
        sections.append((f"{index}、{title}", body))
    sections.append(("软件功能完整性说明", ["本软件覆盖从用户进入、业务数据输入、核心功能处理、结果查看到结果输出的完整链路。"]))
    return sections


def build_manual_docx(workdir: Path, out_path: Path, fallback_name: str = "", fallback_version: str = "V1.0", min_pages: int = 10) -> dict[str, int]:
    fields = parse_application_fields(workdir)
    name = software_name(fields, fallback_name)
    ver = version(fields, fallback_version)
    draft_dir = workdir / "草稿"
    manual_md = draft_dir / "操作手册.md"

    if manual_md.exists():
        text = manual_md.read_text(encoding="utf-8")
        raw_sections = split_markdown_sections(text)
        sections = [(title, lines) for title, lines in raw_sections if title or any(line.strip() for line in lines)]
    else:
        sections = fallback_sections(workdir)

    document = Document()
    configure_document(document)
    add_title(document, f"{name}软件使用说明书  {ver}")
    add_plain_para(document, "文档用途：计算机软件著作权登记配套说明书。")
    add_plain_para(document, "说明：本文档采用图文结合方式，依据系统真实页面、业务流程和项目资料编写，内容覆盖软件登录、核心业务模块、系统管理和完整操作链路。")

    screenshot_count = 0
    page_breaks = 0
    for index, (title, lines) in enumerate(sections, start=1):
        clean_title = title.strip()
        if not clean_title:
            continue
        if index > 1:
            add_page_break(document)
            page_breaks += 1
        add_heading(document, clean_title)
        screenshot_count += add_markdown_body(document, draft_dir, lines, clean_title)

    while page_breaks < max(0, min_pages - 1):
        add_page_break(document)
        page_breaks += 1
        add_heading(document, "附：补充页面截图或流程说明")
        add_plain_para(document, "【截图预留：请在此处插入补充页面截图、流程示意图或操作结果截图。】")
        screenshot_count += 1

    out_path.parent.mkdir(parents=True, exist_ok=True)
    document.save(out_path)
    return {"screenshots_or_placeholders": screenshot_count, "explicit_page_breaks": page_breaks}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workdir", default="软件著作权申请资料")
    parser.add_argument("--out", default="")
    parser.add_argument("--software-name", default="")
    parser.add_argument("--version", default="V1.0")
    parser.add_argument("--min-pages", type=int, default=10)
    args = parser.parse_args()
    workdir = Path(args.workdir)
    out_path = Path(args.out) if args.out else workdir / "正式资料" / "02-软件使用说明书.docx"
    stats = build_manual_docx(workdir, out_path, args.software_name, args.version, args.min_pages)
    print(out_path)
    print(stats)


if __name__ == "__main__":
    main()
