#!/usr/bin/env python3
"""Build 01-软件信息采集表.docx for the internal profile."""

from __future__ import annotations

import argparse
from pathlib import Path

from internal_common import (
    NAME_SUFFIXES,
    add_field_table,
    add_heading,
    add_para,
    add_plain_para,
    add_title,
    configure_document,
    effective_len,
    parse_application_fields,
    software_name,
    version,
)

from docx import Document


def value(fields: dict[str, str], key: str, default: str = "") -> str:
    return fields.get(key) or default


def bullet(selected: bool, label: str) -> str:
    return f"{'●' if selected else '○'} {label}"


def normalize_name(name: str) -> str:
    if name.endswith(NAME_SUFFIXES):
        return name
    return f"{name}系统" if name else "待确认系统"


def build_application_docx(workdir: Path, out_path: Path, fallback_name: str = "", fallback_version: str = "V1.0") -> list[str]:
    fields = parse_application_fields(workdir)
    name = normalize_name(software_name(fields, fallback_name))
    ver = version(fields, fallback_version)
    warnings: list[str] = []
    main_functions = value(fields, "软件的主要功能")
    main_len = effective_len(main_functions)
    if main_functions and not 500 <= main_len <= 1300:
        warnings.append(f"软件的主要功能为 {main_len} 个有效字符，不在 500-1300 范围内")

    document = Document()
    configure_document(document)
    add_title(document, "计算机软件著作权登记申请表")

    add_field_table(
        document,
        [
            ("软件名称", name),
            ("版本号", ver),
            ("软件简称", value(fields, "软件简称")),
            ("软件分类", value(fields, "软件分类", "应用软件")),
        ],
    )

    add_heading(document, "软件作品说明")
    software_note = value(fields, "软件说明", "原创")
    add_plain_para(document, bullet("原创" in software_note, "原创"))
    add_plain_para(document, bullet("修改" in software_note, "修改(含翻译软件、合成软件)"))
    add_plain_para(document, "修改软件须经原权利人授权；原有软件已经登记时应填写原登记号和修改说明。")

    add_field_table(
        document,
        [
            ("公司成立时间", value(fields, "公司成立时间")),
            ("开发完成日期", value(fields, "开发完成日期")),
            ("发表状态", value(fields, "发表状态")),
            ("首次发表日期/地点", value(fields, "首次发表日期")),
            ("开发方式", value(fields, "开发方式", "单独开发")),
            ("著作权人姓名或名称", value(fields, "著作权人")),
            ("权利取得方式", value(fields, "权利取得方式", "原始取得")),
            ("权利范围", value(fields, "权利范围", "全部权利")),
        ],
    )

    add_heading(document, "交存方式")
    add_plain_para(document, "● 一般交存")
    add_plain_para(document, "提交源程序前连续的30页和后连续的30页；提交任何一种文档的前连续的30页和后连续的30页。")
    add_plain_para(document, "⊙ 一种文档    ○ 多种文档")
    add_plain_para(document, "○ 例外交存")

    add_heading(document, "软硬件环境")
    add_field_table(
        document,
        [
            ("开发的硬件环境", value(fields, "开发的硬件环境")),
            ("运行的硬件环境", value(fields, "运行的硬件环境")),
            ("开发该软件的操作系统", value(fields, "开发该软件的操作系统")),
            ("软件开发环境 / 开发工具", value(fields, "软件开发环境 / 开发工具")),
            ("该软件的运行平台/操作系统", value(fields, "该软件的运行平台 / 操作系统")),
            ("软件运行支撑环境/支持软件", value(fields, "软件运行支撑环境 / 支持软件")),
        ],
    )

    add_heading(document, "软件基础信息")
    add_field_table(
        document,
        [
            ("源程序量", f"约{value(fields, '源程序量')}行" if value(fields, "源程序量").isdigit() else value(fields, "源程序量")),
            ("编程语言", value(fields, "编程语言")),
            ("源程序量（行）", value(fields, "源程序量")),
            ("开发目的", value(fields, "开发目的")),
            ("面向领域／行业", value(fields, "面向领域 / 行业")),
        ],
    )

    add_heading(document, "软件的主要功能")
    add_para(document, main_functions)

    add_heading(document, "技术特点")
    add_para(document, value(fields, "软件的技术特点"))

    add_heading(document, "软件选择")
    add_para(document, f"{value(fields, '软件分类', '应用软件')}。")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    document.save(out_path)
    return warnings


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workdir", default="软件著作权申请资料")
    parser.add_argument("--out", default="")
    parser.add_argument("--software-name", default="")
    parser.add_argument("--version", default="V1.0")
    args = parser.parse_args()
    workdir = Path(args.workdir)
    out_path = Path(args.out) if args.out else workdir / "正式资料" / "01-软件信息采集表.docx"
    warnings = build_application_docx(workdir, out_path, args.software_name, args.version)
    print(out_path)
    for warning in warnings:
        print(f"WARN: {warning}")


if __name__ == "__main__":
    main()
