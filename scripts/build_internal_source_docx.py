#!/usr/bin/env python3
"""Build 03-源代码交存文档.docx for the internal profile."""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.text import WD_BREAK, WD_LINE_SPACING
from docx.shared import Cm, Pt

from common import COPYRIGHT_CODE_EXTS, is_excluded, read_json, read_text, rel
from internal_common import (
    FORBIDDEN_SOURCE_PATTERNS,
    add_plain_para,
    add_title,
    configure_document,
    parse_application_fields,
    read_json as read_json_safe,
    set_run_font,
    software_name,
    version,
)


LINES_PER_PAGE = 50


def should_skip_source(path: Path) -> bool:
    normalized = path.as_posix().lower()
    if any(token in normalized for token in FORBIDDEN_SOURCE_PATTERNS):
        return True
    if re.search(r"(^|/)(test|tests|__tests__|spec|fixtures)(/|$)", normalized):
        return True
    if re.search(r"\.(test|spec)\.[a-z0-9]+$", path.name.lower()):
        return True
    if path.suffix.lower() not in COPYRIGHT_CODE_EXTS:
        return True
    return is_excluded(path)


def material_lines(text: str) -> list[str]:
    return [line.rstrip("\n") for line in text.splitlines() if line.strip()]


def selected_paths(project: Path, selection: Path | None) -> list[Path]:
    paths: list[Path] = []
    if selection and selection.exists():
        data = read_json(selection)
        items = data.get("files") if isinstance(data, dict) else data
        if isinstance(items, list):
            for item in items:
                if isinstance(item, dict) and item.get("selected") and item.get("path"):
                    candidate = (project / str(item["path"])).resolve()
                    try:
                        candidate.relative_to(project.resolve())
                    except ValueError:
                        continue
                    if candidate.exists() and not should_skip_source(candidate):
                        paths.append(candidate)
    if paths:
        return paths
    for path in sorted(project.rglob("*")):
        if path.is_file() and not should_skip_source(path):
            paths.append(path)
    return paths


def collect_lines_from_project(project: Path, selection: Path | None) -> tuple[list[str], list[dict[str, Any]]]:
    lines: list[str] = []
    files: list[dict[str, Any]] = []
    for path in selected_paths(project, selection):
        try:
            source = read_text(path)
        except Exception:
            continue
        code = material_lines(source)
        if not code:
            continue
        start = len(lines) + 1
        marker = f"===== File: {rel(path, project)} ====="
        end_marker = f"===== End File: {rel(path, project)} ====="
        lines.append(marker)
        lines.extend(code)
        lines.append(end_marker)
        files.append({"path": rel(path, project), "material_start": start, "material_end": len(lines), "line_count": len(code)})
    return lines, files


def parse_existing_code_md(path: Path) -> list[tuple[int, list[str]]]:
    if not path.exists():
        return []
    pages: list[tuple[int, list[str]]] = []
    current_no: int | None = None
    current: list[str] = []
    in_fence = False
    for raw in path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^##\s+第\s*(\d+)\s*页", raw.strip())
        if match:
            if current_no is not None:
                pages.append((current_no, current))
            current_no = int(match.group(1))
            current = []
            in_fence = False
            continue
        if raw.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if current_no is not None and in_fence:
            current.append(raw)
    if current_no is not None:
        pages.append((current_no, current))
    return pages


def pages_from_existing(workdir: Path) -> tuple[list[tuple[int, list[str]]], list[dict[str, Any]]]:
    draft = workdir / "草稿"
    pages = []
    pages.extend(parse_existing_code_md(draft / "代码-前30页.md"))
    pages.extend(parse_existing_code_md(draft / "代码-后30页.md"))
    if not pages:
        pages.extend(parse_existing_code_md(draft / "代码-全部.md"))
    return [(index, lines) for index, (_old, lines) in enumerate(pages, start=1)], []


def paginate(lines: list[str], lines_per_page: int = LINES_PER_PAGE) -> list[list[str]]:
    return [lines[i : i + lines_per_page] for i in range(0, len(lines), lines_per_page)]


def choose_pages(all_pages: list[list[str]], min_pages: int) -> tuple[list[tuple[int, list[str]]], str]:
    total = len(all_pages)
    if total >= min_pages:
        half = min_pages // 2
        chosen = all_pages[:half] + all_pages[-half:]
        mode = f"front{half}_back{half}"
    elif total >= 60:
        chosen = all_pages[:30] + all_pages[-30:]
        mode = "front30_back30_under_70"
    else:
        chosen = all_pages
        mode = "all_under_60"
    return [(index, page) for index, page in enumerate(chosen, start=1)], mode


def add_code_line(document: Document, text: str) -> None:
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    paragraph.paragraph_format.line_spacing = Pt(11.5)
    run = paragraph.add_run(text if text else " ")
    set_run_font(run, "Consolas", 7.0)


def build_source_docx(
    workdir: Path,
    out_path: Path,
    project: Path | None,
    selection: Path | None,
    fallback_name: str = "",
    fallback_version: str = "V1.0",
    min_pages: int = 70,
) -> dict[str, Any]:
    fields = parse_application_fields(workdir)
    name = software_name(fields, fallback_name)
    ver = version(fields, fallback_version)
    files: list[dict[str, Any]] = []

    if project and project.exists():
        lines, files = collect_lines_from_project(project, selection)
        source_pages = paginate(lines)
        pages, mode = choose_pages(source_pages, min_pages)
    else:
        pages, files = pages_from_existing(workdir)
        mode = "existing_draft_pages"

    document = Document()
    configure_document(document, "Consolas", 7.0)
    section = document.sections[0]
    section.top_margin = Cm(1.8)
    section.bottom_margin = Cm(1.8)
    section.left_margin = Cm(2.0)
    section.right_margin = Cm(1.8)
    add_title(document, f"{name}源代码交存文档  {ver}")
    if mode.startswith("front35"):
        scope = "源程序前连续35页和后连续35页，每页约50行。"
    elif mode.startswith("front30"):
        scope = "源程序前连续30页和后连续30页，每页约50行。"
    else:
        scope = "源程序按可用核心原创业务代码连续排版，每页约50行。"
    add_plain_para(document, f"交存范围：{scope}")
    add_plain_para(document, "说明：本文档选取项目中的核心原创业务源程序，包含服务入口、接口处理、业务服务、模型定义、数据访问、权限控制和运行配置等内容，不包含依赖锁文件、编译产物、虚拟环境、第三方库源码和测试用例。")

    for index, (page_no, code_lines) in enumerate(pages, start=1):
        paragraph = document.add_paragraph()
        if index > 1:
            paragraph.add_run().add_break(WD_BREAK.PAGE)
        label = "源程序前连续页" if page_no <= len(pages) // 2 else "源程序后连续页"
        run = paragraph.add_run(f"// Page {page_no:02d}  {label}")
        set_run_font(run, "Consolas", 7.5)
        for line in code_lines:
            add_code_line(document, line)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    document.save(out_path)
    manifest = {"mode": mode, "page_count": len(pages), "files": files, "lines_per_page": LINES_PER_PAGE}
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workdir", default="软件著作权申请资料")
    parser.add_argument("--out", default="")
    parser.add_argument("--project", default="")
    parser.add_argument("--selection", default="")
    parser.add_argument("--software-name", default="")
    parser.add_argument("--version", default="V1.0")
    parser.add_argument("--min-pages", type=int, default=70)
    args = parser.parse_args()
    workdir = Path(args.workdir)
    out_path = Path(args.out) if args.out else workdir / "正式资料" / "03-源代码交存文档.docx"
    project = Path(args.project).resolve() if args.project else None
    selection = Path(args.selection).resolve() if args.selection else workdir / "草稿" / "代码文件选择.json"
    manifest = build_source_docx(workdir, out_path, project, selection, args.software_name, args.version, args.min_pages)
    print(out_path)
    print(manifest)


if __name__ == "__main__":
    main()
