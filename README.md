# 软著内部四件套生成 Skill

这是一个给 Codex 使用的中文软件著作权材料生成 skill。它基于 [`Fokkyp/SoftwareCopyright-Skill`](https://github.com/Fokkyp/SoftwareCopyright-Skill) 做内部规范定制：保留原有的项目分析、业务理解、申请表字段、源码抽取和操作手册草稿流程，再增加一层“内部四件套”正式输出和校验。

目标不是替代人工判断，也不是自动提交软著申请，而是把真实项目源码和项目资料整理成本地可审阅、可修改、可提交前导出的 Word 材料。

## 解决什么问题

软著材料最容易出错的地方通常不是“写不出来”，而是：

- 软件名称、版本号、著作权人、日期在多份材料里不一致。
- 申请表“软件的主要功能”过短、过长或偏离当前软件。
- 使用说明书没有截图或截图占位，不像真实说明书。
- 源代码材料混入依赖、构建产物、第三方库、测试代码或锁文件。
- 代码页数、行数、格式不符合内部要求。
- Fokkyp 默认输出和本地内部模板不一致。

本 skill 的内部模式会生成固定文件名的正式资料，并输出 `校验报告.md`，把阻塞问题和人工裁决项列出来。

## 输出文件

正式资料输出到：

```text
软件著作权申请资料/正式资料/
├── 01-软件信息采集表.docx
├── 02-软件使用说明书.docx
├── 02-软件设计说明书.docx
├── 03-源代码交存文档.docx
├── 软著材料生成规则.md
└── 生成报告.md
```

校验报告输出到：

```text
软件著作权申请资料/校验报告.md
```

`02` 号说明书支持用户选择：可以只生成使用说明书、只生成设计说明书，也可以两个都生成。默认是全选，即同时生成 `02-软件使用说明书.docx` 和 `02-软件设计说明书.docx`。

## 整体流程

内部四件套不是直接凭空生成。推荐先跑 Fokkyp 原始草稿流程，让 Codex 读取真实项目、形成业务理解、生成申请表字段、确认代码文件和操作手册草稿；确认后再运行内部正式输出层。

```mermaid
flowchart TD
    A[打开真实项目目录] --> B[环境检查]
    B --> C[项目分析]
    C --> D[收集项目证据<br/>README / 路由 / 页面 / 组件 / 接口 / 源码]
    D --> E[生成业务理解草稿]
    E --> F{用户确认业务口径?}
    F -- 否 --> E
    F -- 是 --> G[生成申请表字段草稿]
    G --> H{用户补全并确认字段?}
    H -- 否 --> G
    H -- 是 --> I[生成代码候选清单]
    I --> J{用户确认代码文件选择?}
    J -- 否 --> I
    J -- 是 --> K[抽取真实源码材料]
    K --> L[生成操作手册草稿]
    L --> M{截图方式}
    M --> M1[自动截图]
    M --> M2[用户手动截图]
    M --> M3[跳过截图并保留占位]
    M1 --> N[确认 Markdown 草稿]
    M2 --> N
    M3 --> N
    N --> O[运行 internal profile]
    O --> O1{选择 02 号说明书}
    O1 --> O2[默认全选<br/>使用说明书 + 设计说明书]
    O1 --> O3[仅使用说明书]
    O1 --> O4[仅设计说明书]
    O2 --> P[生成内部四件套 DOCX]
    O3 --> P
    O4 --> P
    P --> Q[复制软著材料生成规则]
    Q --> R[生成校验报告]
    R --> S{是否存在阻塞问题?}
    S -- 是 --> T[回到对应阶段修正]
    T --> O
    S -- 否 --> U[人工复核后导出/提交]
```

## 内部规范校验

`validate_internal_materials.py` 会检查：

- 是否生成内部目标文件。
- 软件全称是否以 `系统` / `平台` / `软件` / `APP` / `小程序` 等结尾。
- 软件名称是否含高审查风险词，例如政治、金融、游戏、知识产权、版权、人工智能、AI。
- “软件的主要功能”是否为 500-1300 个有效字符。
- 正式文档中软件全称和版本号是否一致。
- 使用说明书是否有真实图片或可见截图占位。
- 使用说明书是否形成约 10 页以上的显式分页结构。
- 源代码交存文档是否达到 60 页底线，并尽量达到内部建议 70 页以上。
- 源代码正文是否没有 `0001:` 这类额外行号。
- 源代码材料中是否出现 `node_modules/`、`dist/`、`build/`、`.venv/`、lock 文件等禁止来源。

校验报告分两类：

- **阻塞问题**：必须修复后再提交。
- **警告**：需要人工判断，例如源码不足 70 页但项目确实代码量有限。

## 安装到 Codex

克隆到 Codex skills 目录：

```bash
mkdir -p ~/.codex/skills
git clone https://github.com/Ally1212/software-copyright-materials-internal.git \
  ~/.codex/skills/software-copyright-materials-internal
```

创建本地 Python 环境并安装 DOCX 依赖：

```bash
cd ~/.codex/skills/software-copyright-materials-internal
python3 -m venv scripts/.venv
scripts/.venv/bin/python -m pip install -r requirements.txt
```

然后重启 Codex，让新 skill 生效。

## 在 Codex 中触发

进入要申请软著的项目目录，对 Codex 说：

```text
使用 software-copyright-materials-internal，按内部四件套规范生成软著材料
```

适合触发本 skill 的关键词：

- 软件著作权
- 软著申请资料
- 内部规范
- 四件套
- 软件信息采集表
- 源代码交存文档
- 软著材料生成规则

## 手动运行内部正式输出

如果已经有 `软件著作权申请资料/草稿/`，可以直接运行：

```bash
~/.codex/skills/software-copyright-materials-internal/scripts/.venv/bin/python \
  ~/.codex/skills/software-copyright-materials-internal/scripts/run_internal_materials.py \
  --workdir 软件著作权申请资料 \
  --project <项目目录> \
  --software-name "<软件全称>" \
  --version "V1.0" \
  --document-mode both
```

常用参数：

```bash
--document-mode both   # 默认，全选：使用说明书 + 设计说明书
--document-mode manual # 只生成 02-软件使用说明书.docx
--document-mode design # 只生成 02-软件设计说明书.docx
--min-source-pages 70  # 源代码交存文档目标页数，默认 70
```

## 推荐使用方式

1. 先让 Codex 分析项目，生成 `软件著作权申请资料/草稿/业务理解.md`。
2. 人工确认业务口径：行业、目标用户、核心功能、典型流程。
3. 生成并确认 `草稿/申请表信息.md`，尤其是软件全称、版本号、著作权人、日期和主要功能。
4. 生成并确认 `草稿/代码文件选择.json`，避免把依赖、构建产物、测试文件放入代码材料。
5. 选择 `02` 号说明书类型：默认全选，也可只选使用说明书或只选设计说明书。
6. 生成并确认 `草稿/操作手册.md`；如果只选设计说明书，仍建议保留业务理解和模块信息，便于生成模块设计内容。
7. 运行 internal profile，生成正式四件套。
8. 打开 `校验报告.md`，修复阻塞问题。
9. 人工复核 Word 文件，确认无误后再导出 PDF 或按实际系统要求提交。

## 目录结构

```text
software-copyright-materials-internal/
├── SKILL.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── internal_material_rules.md
│   └── internal_output_spec.md
├── scripts/
│   ├── run_internal_materials.py
│   ├── build_internal_application_docx.py
│   ├── build_internal_manual_docx.py
│   ├── build_internal_design_docx.py
│   ├── build_internal_source_docx.py
│   └── validate_internal_materials.py
├── vendor/
│   └── docx-toolkit/
├── requirements.txt
└── README.md
```

## 重要说明

- 代码材料必须来自真实项目源码，不能由 AI 编造。
- 本工具默认排除依赖、构建产物、虚拟环境、lock 文件和测试目录。
- 如果项目源码不足 70 页，校验报告会给出警告；如果不足 60 页，默认视为阻塞问题。
- `02` 号说明书默认生成使用说明书和设计说明书；如果实际提交只需要一种，可用 `--document-mode manual` 或 `--document-mode design` 控制。
- 本工具只生成本地材料，不会登录或自动提交到官方登记系统。

## 上游来源

本项目基于 [`Fokkyp/SoftwareCopyright-Skill`](https://github.com/Fokkyp/SoftwareCopyright-Skill) 定制。

内部新增能力：

- 内部四件套输出 profile
- `01-软件信息采集表.docx`
- 合并版 `03-源代码交存文档.docx`
- `02` 号说明书选择模式：默认全选，也可二选一
- 内部规范校验报告

## License

MIT License. See [LICENSE](LICENSE).
