#!/usr/bin/env python3
"""One-shot builder for the internal software copyright material profile."""

from __future__ import annotations

import argparse
from pathlib import Path

from build_internal_application_docx import build_application_docx
from build_internal_design_docx import build_design_docx
from build_internal_manual_docx import build_manual_docx
from build_internal_source_docx import build_source_docx
from internal_common import copy_rule_file
from validate_internal_materials import validate, write_report


def cleanup_default_outputs(final_dir: Path) -> None:
    """Remove default Fokkyp outputs so the internal profile is not mixed with old files."""
    patterns = [
        "申请表信息.txt",
        "*_操作手册.docx",
        "*-代码(前30页).docx",
        "*-代码(后30页).docx",
        "*-代码(全部).docx",
    ]
    keep = {
        "01-软件信息采集表.docx",
        "02-软件使用说明书.docx",
        "02-软件设计说明书.docx",
        "03-源代码交存文档.docx",
        "软著材料生成规则.md",
        "生成报告.md",
    }
    for pattern in patterns:
        for path in final_dir.glob(pattern):
            if path.name not in keep and path.is_file():
                path.unlink()


def should_build_manual(document_mode: str) -> bool:
    return document_mode in {"both", "manual"}


def should_build_design_document(document_mode: str) -> bool:
    return document_mode in {"both", "design"}


def run(
    workdir: Path,
    project: Path | None,
    selection: Path | None,
    software_name: str,
    version: str,
    min_source_pages: int,
    document_mode: str,
) -> dict[str, object]:
    final_dir = workdir / "正式资料"
    final_dir.mkdir(parents=True, exist_ok=True)
    cleanup_default_outputs(final_dir)
    skill_dir = Path(__file__).resolve().parents[1]

    outputs: list[str] = []
    warnings: list[str] = []

    app_path = final_dir / "01-软件信息采集表.docx"
    warnings.extend(build_application_docx(workdir, app_path, software_name, version))
    outputs.append(str(app_path))

    manual_stats: dict[str, int] = {"screenshots_or_placeholders": 0}
    manual_path = final_dir / "02-软件使用说明书.docx"
    if should_build_manual(document_mode):
        manual_stats = build_manual_docx(workdir, manual_path, software_name, version, min_pages=10)
        outputs.append(str(manual_path))
    elif manual_path.exists():
        manual_path.unlink()

    design_path = final_dir / "02-软件设计说明书.docx"
    if should_build_design_document(document_mode):
        build_design_docx(workdir, design_path, software_name, version)
        outputs.append(str(design_path))
    elif design_path.exists():
        design_path.unlink()

    source_path = final_dir / "03-源代码交存文档.docx"
    source_manifest = build_source_docx(workdir, source_path, project, selection, software_name, version, min_source_pages)
    outputs.append(str(source_path))

    rule_path = copy_rule_file(skill_dir, final_dir)
    if rule_path:
        outputs.append(str(rule_path))
    else:
        warnings.append("内部规则文件缺失：references/internal_material_rules.md")

    issues, validate_warnings = validate(workdir)
    warnings.extend(validate_warnings)
    report = write_report(workdir, issues, warnings)

    generation_report = final_dir / "生成报告.md"
    lines = ["# 生成报告", "", "## 输出文件", ""]
    for output in outputs:
        path = Path(output)
        lines.append(f"- `{path.name}` ({path.stat().st_size if path.exists() else 0} bytes)")
    lines.extend(["", "## 生成参数", ""])
    lines.append(f"- 文档选择模式：{document_mode}")
    lines.append(f"- 源代码生成模式：{source_manifest.get('mode')}")
    lines.append(f"- 源代码页数：{source_manifest.get('page_count')}")
    lines.append(f"- 说明书截图/占位数量：{manual_stats.get('screenshots_or_placeholders')}")
    lines.extend(["", "## 校验", ""])
    lines.append(f"- 校验报告：`{report.name}`")
    lines.append(f"- 阻塞问题：{len(issues)}")
    lines.append(f"- 警告：{len(warnings)}")
    if warnings:
        lines.extend(["", "## 警告详情", ""])
        lines.extend(f"- {warning}" for warning in warnings)
    generation_report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    outputs.append(str(generation_report))

    return {"outputs": outputs, "issues": issues, "warnings": warnings, "report": str(report)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workdir", default="软件著作权申请资料")
    parser.add_argument("--project", default="")
    parser.add_argument("--selection", default="")
    parser.add_argument("--software-name", default="")
    parser.add_argument("--version", default="V1.0")
    parser.add_argument("--min-source-pages", type=int, default=70)
    parser.add_argument(
        "--document-mode",
        choices=("both", "manual", "design"),
        default="both",
        help="选择 02 号说明书类型：both=默认全选，manual=仅使用说明书，design=仅设计说明书",
    )
    parser.add_argument("--design-mode", choices=("auto", "always", "never"), default="auto", help="兼容旧命令，已由 --document-mode 取代")
    parser.add_argument("--fail-on-issues", action="store_true")
    args = parser.parse_args()

    workdir = Path(args.workdir)
    project = Path(args.project).resolve() if args.project else None
    selection = Path(args.selection).resolve() if args.selection else workdir / "草稿" / "代码文件选择.json"
    result = run(
        workdir,
        project,
        selection,
        args.software_name,
        args.version,
        args.min_source_pages,
        args.document_mode,
    )
    print(f"OK internal materials: {workdir / '正式资料'}")
    for output in result["outputs"]:
        print(output)
    if result["issues"]:
        print("ISSUES:")
        for issue in result["issues"]:
            print(f"- {issue}")
        if args.fail_on_issues:
            raise SystemExit(2)
    if result["warnings"]:
        print("WARNINGS:")
        for warning in result["warnings"]:
            print(f"- {warning}")


if __name__ == "__main__":
    main()
