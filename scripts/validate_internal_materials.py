#!/usr/bin/env python3
"""Validate internal software copyright materials."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from internal_common import (
    FORBIDDEN_SOURCE_PATTERNS,
    HIGH_RISK_NAME_WORDS,
    NAME_SUFFIXES,
    docx_stats,
    docx_text,
    effective_len,
    parse_application_fields,
    software_name,
    validation_issue,
    version,
)


def has_line_numbers(text: str) -> bool:
    return bool(re.search(r"(?m)^\s*\d{3,5}\s*[:：]\s*", text))


def validate(workdir: Path) -> tuple[list[str], list[str]]:
    final_dir = workdir / "正式资料"
    fields = parse_application_fields(workdir)
    name = software_name(fields)
    ver = version(fields)
    issues: list[str] = []
    warnings: list[str] = []

    app = final_dir / "01-软件信息采集表.docx"
    manual = final_dir / "02-软件使用说明书.docx"
    design = final_dir / "02-软件设计说明书.docx"
    source = final_dir / "03-源代码交存文档.docx"
    rules = final_dir / "软著材料生成规则.md"

    validation_issue(not app.exists(), "缺少 01-软件信息采集表.docx", issues)
    validation_issue(not (manual.exists() or design.exists()), "缺少 02-软件使用说明书.docx 或 02-软件设计说明书.docx", issues)
    validation_issue(not source.exists(), "缺少 03-源代码交存文档.docx", issues)
    validation_issue(not rules.exists(), "缺少 软著材料生成规则.md", issues)

    main_functions = fields.get("软件的主要功能", "")
    if main_functions:
        length = effective_len(main_functions)
        validation_issue(length < 500 or length > 1300, f"软件的主要功能有效字符数为 {length}，不在 500-1300 范围", issues)
    else:
        issues.append("申请表信息缺少 软件的主要功能")

    validation_issue(not name.endswith(NAME_SUFFIXES), f"软件全称“{name}”未以 系统/平台/软件/APP/小程序 等结尾", issues)
    for word in HIGH_RISK_NAME_WORDS:
        if word in name:
            warnings.append(f"软件名称包含高审查风险词：{word}")

    all_text = "\n".join(docx_text(path) for path in (app, manual, design, source) if path.exists())
    if name and all_text:
        validation_issue(name not in all_text, f"正式文档中未找到软件全称：{name}", issues)
    if ver and all_text:
        validation_issue(ver not in all_text, f"正式文档中未找到版本号：{ver}", issues)

    for path in (manual, design):
        if path.exists():
            stats = docx_stats(path)
            if path == manual:
                validation_issue(stats["images"] == 0 and "截图预留" not in docx_text(path), "使用说明书没有图片，也没有可见截图占位", issues)
                validation_issue(stats["page_breaks"] < 9, f"使用说明书显式分页数为 {stats['page_breaks']}，建议至少形成 10 页", issues)
            if path == design:
                validation_issue("图示占位" not in docx_text(path), "设计说明书缺少结构图/流程图/逻辑框图占位", issues)

    if source.exists():
        source_text = docx_text(source)
        page_markers = len(re.findall(r"// Page \d+", source_text))
        if page_markers < 70:
            warnings.append(f"源代码交存文档当前识别到 {page_markers} 页，未达到内部建议 70 页以上；若源码不足需在报告中说明")
        validation_issue(page_markers < 60, f"源代码交存文档页数不足 60 页，当前 {page_markers} 页", issues)
        validation_issue(has_line_numbers(source_text), "源代码正文存在 0001: 这类额外行号", issues)
        for token in FORBIDDEN_SOURCE_PATTERNS:
            validation_issue(token in source_text, f"源代码交存文档包含禁止来源或路径：{token}", issues)

    return issues, warnings


def write_report(workdir: Path, issues: list[str], warnings: list[str]) -> Path:
    report = workdir / "校验报告.md"
    lines = ["# 软著内部规范校验报告", ""]
    lines.extend(["## 结论", ""])
    if issues:
        lines.append("未通过。存在必须修复的问题。")
    else:
        lines.append("通过。未发现阻塞性问题。")
    lines.extend(["", "## 阻塞问题", ""])
    lines.extend([f"- {issue}" for issue in issues] or ["- 无"])
    lines.extend(["", "## 警告", ""])
    lines.extend([f"- {warning}" for warning in warnings] or ["- 无"])
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workdir", default="软件著作权申请资料")
    parser.add_argument("--fail-on-issues", action="store_true")
    args = parser.parse_args()
    workdir = Path(args.workdir)
    issues, warnings = validate(workdir)
    report = write_report(workdir, issues, warnings)
    print(report)
    if issues:
        print("ISSUES:")
        for issue in issues:
            print(f"- {issue}")
        if args.fail_on_issues:
            raise SystemExit(2)
    if warnings:
        print("WARNINGS:")
        for warning in warnings:
            print(f"- {warning}")


if __name__ == "__main__":
    main()
