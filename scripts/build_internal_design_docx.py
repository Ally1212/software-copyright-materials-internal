#!/usr/bin/env python3
"""Build 02-软件设计说明书.docx for the internal profile."""

from __future__ import annotations

import argparse
from pathlib import Path

from docx import Document

from internal_common import (
    add_field_table,
    add_heading,
    add_page_break,
    add_para,
    add_plain_para,
    add_title,
    configure_document,
    parse_application_fields,
    read_json,
    software_name,
    version,
)


def module_rows(business: dict) -> list[tuple[str, str]]:
    rows: list[tuple[str, str]] = []
    for item in business.get("manual_modules") or []:
        if not isinstance(item, dict):
            continue
        title = str(item.get("title") or item.get("feature") or "功能模块").strip()
        purpose = str(item.get("purpose") or item.get("usage") or "用于支撑软件中的相关业务处理。").strip()
        rows.append((title, purpose))
    return rows or [("核心业务模块", "用于完成软件主要业务输入、处理、结果展示和资料管理。")]


def build_design_docx(workdir: Path, out_path: Path, fallback_name: str = "", fallback_version: str = "V1.0") -> None:
    fields = parse_application_fields(workdir)
    business = read_json(workdir / "草稿" / "业务理解.json")
    name = software_name(fields, fallback_name)
    ver = version(fields, fallback_version)

    document = Document()
    configure_document(document)
    add_title(document, f"{name}软件设计说明书  {ver}")
    add_plain_para(document, "文档用途：计算机软件著作权登记配套设计说明书。")
    add_plain_para(document, "说明：本文档依据软件真实功能模块、页面流程、数据对象和项目结构编写，用于说明软件总体设计、功能流程、接口关系、模块职责和运行设计。")

    add_heading(document, "一、软件概述")
    add_para(document, business.get("product_positioning") or business.get("core_value") or fields.get("软件的主要功能") or "本软件用于支撑用户完成核心业务流程。")

    add_page_break(document)
    add_heading(document, "二、总体结构图")
    add_plain_para(document, "图1 系统总体结构图")
    add_plain_para(document, "【图示占位：请在此处插入系统总体结构图，展示客户端、服务端、数据存储、权限认证、文件资源和外部服务之间的关系。】")
    add_para(document, "系统整体由用户访问层、业务处理层、数据存储层和运行支撑层组成。用户通过浏览器或客户端进入系统，业务处理层根据用户操作完成数据校验、任务处理、结果生成和状态反馈，数据存储层保存用户资料、业务记录、资源文件和配置数据。")

    add_page_break(document)
    add_heading(document, "三、功能流程图")
    add_plain_para(document, "图2 软件功能流程图")
    add_plain_para(document, "【图示占位：请在此处插入从用户登录、进入工作台、选择功能、填写数据、提交处理、查看结果到导出或保存的功能流程图。】")
    flow = business.get("operation_flow") or []
    if isinstance(flow, list) and flow:
        add_para(document, "软件典型流程包括：" + "、".join(str(item) for item in flow if item) + "。")
    else:
        add_para(document, "软件典型流程包括用户进入系统、选择功能模块、录入或选择业务数据、提交处理请求、查看处理结果、保存历史记录和导出成果。")

    add_page_break(document)
    add_heading(document, "四、逻辑框图")
    add_plain_para(document, "图3 软件逻辑框图")
    add_plain_para(document, "【图示占位：请在此处插入软件逻辑框图，展示页面入口、业务模块、数据对象、权限判断和结果反馈之间的逻辑关系。】")
    add_para(document, "软件逻辑以用户请求为入口，根据用户身份、页面状态和输入内容执行对应处理规则。系统在关键节点进行权限判断、参数校验、数据读取、任务处理和结果返回，确保用户能够在同一业务链路中完成操作。")

    add_page_break(document)
    add_heading(document, "五、接口设计")
    add_para(document, "接口设计围绕用户身份、业务数据、资源文件、任务处理、结果查询和系统配置展开。各接口承担请求接收、参数校验、权限验证、业务处理、异常提示和结果返回等职责。")
    add_field_table(
        document,
        [
            ("用户与权限接口", "负责登录状态、用户身份、成员角色和访问权限的处理。"),
            ("业务数据接口", "负责核心业务对象的新增、查询、修改、删除和状态更新。"),
            ("资源文件接口", "负责上传文件、生成结果、访问地址、资源复用和导出操作。"),
            ("任务处理接口", "负责长耗时任务的提交、状态查询、结果回写和异常反馈。"),
        ],
    )

    add_page_break(document)
    add_heading(document, "六、模块功能设计")
    add_field_table(document, module_rows(business))

    add_page_break(document)
    add_heading(document, "七、函数功能说明")
    add_para(document, "软件函数按入口处理、参数校验、权限判断、数据访问、业务计算、任务调度、文件处理和结果返回等职责组织。入口处理函数负责接收用户请求并转交业务模块；校验函数负责检查必填字段、格式、状态和权限；业务处理函数负责完成核心功能；数据访问函数负责读取和保存业务记录；结果处理函数负责组织返回内容和异常提示。")

    add_page_break(document)
    add_heading(document, "八、算法与运行设计")
    add_para(document, "软件运行过程中根据用户输入、业务状态和系统配置执行处理规则。涉及列表筛选、状态转换、权限判断、任务排队、资源匹配、结果保存和异常重试等逻辑时，系统按照预设规则进行判断并返回明确反馈。运行设计强调流程连续性、数据一致性、权限边界和异常可追溯性。")

    add_page_break(document)
    add_heading(document, "九、数据与权限设计")
    add_para(document, "软件根据用户身份和业务角色控制功能入口和数据访问范围。核心数据包括用户信息、业务记录、资源文件、配置项、任务状态和操作结果。系统通过权限判断限制不同角色的可见范围和可操作能力，并保留必要状态记录供后续查看。")

    add_page_break(document)
    add_heading(document, "十、部署与运行说明")
    add_para(document, "软件可部署在服务器、容器环境或指定运行平台中，运行时依赖数据库、缓存、文件存储、网络访问和浏览器或客户端环境。部署完成后，用户通过指定入口访问系统并按页面提示完成业务操作。")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    document.save(out_path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workdir", default="软件著作权申请资料")
    parser.add_argument("--out", default="")
    parser.add_argument("--software-name", default="")
    parser.add_argument("--version", default="V1.0")
    args = parser.parse_args()
    workdir = Path(args.workdir)
    out_path = Path(args.out) if args.out else workdir / "正式资料" / "02-软件设计说明书.docx"
    build_design_docx(workdir, out_path, args.software_name, args.version)
    print(out_path)


if __name__ == "__main__":
    main()
