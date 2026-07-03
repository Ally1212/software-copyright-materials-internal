# Software Copyright Materials Internal

Codex skill for generating Chinese software copyright application materials with an internal “four-document” output profile.

This repository is an internal customization based on [`Fokkyp/SoftwareCopyright-Skill`](https://github.com/Fokkyp/SoftwareCopyright-Skill). It keeps the upstream guided workflow, then adds an internal output layer that matches the local four-file convention:

- `01-软件信息采集表.docx`
- `02-软件使用说明书.docx`
- `02-软件设计说明书.docx` when screenshots are insufficient or design docs are requested
- `03-源代码交存文档.docx`
- `软著材料生成规则.md`
- `生成报告.md`
- `校验报告.md`

## What It Does

- Analyzes a real project and prepares software copyright material drafts.
- Reuses the upstream Fokkyp flow for business understanding, application fields, code selection, source extraction, and operation manual drafts.
- Generates internal-format DOCX files for application information, user manual, optional design document, and merged source-code deposit document.
- Validates internal rules, including:
  - main function text length: 500-1300 effective Chinese characters
  - software name suffix: `系统` / `平台` / `软件` / `APP` / `小程序`
  - consistent software name and version across formal documents
  - visible screenshots or screenshot placeholders in the manual
  - source code document with approximately 50 lines per page
  - source code target of 70+ pages when available
  - no injected `0001:` style line numbers
  - no obvious dependency/build/virtualenv/lock-file source paths

## Install For Codex

Clone into your Codex skills directory:

```bash
mkdir -p ~/.codex/skills
git clone https://github.com/Ally1212/software-copyright-materials-internal.git \
  ~/.codex/skills/software-copyright-materials-internal
```

Create the local Python environment used by the DOCX scripts:

```bash
cd ~/.codex/skills/software-copyright-materials-internal
python3 -m venv scripts/.venv
scripts/.venv/bin/python -m pip install -r requirements.txt
```

Restart Codex so the new skill is loaded.

## Trigger In Codex

In a project directory, ask:

```text
使用 software-copyright-materials-internal，按内部四件套规范生成软著材料
```

The skill should be used when the request mentions:

- 软件著作权
- 软著申请资料
- 内部规范
- 四件套
- 软件信息采集表
- 源代码交存文档
- 软著材料生成规则

## Recommended Workflow

This internal profile expects the upstream draft workflow to be completed first:

1. Run environment checks.
2. Analyze the project.
3. Generate and confirm business understanding.
4. Generate and confirm application fields.
5. Generate and confirm code-file selection.
6. Generate and confirm operation manual draft.
7. Run the internal formal material builder.

The final internal builder command is:

```bash
~/.codex/skills/software-copyright-materials-internal/scripts/.venv/bin/python \
  ~/.codex/skills/software-copyright-materials-internal/scripts/run_internal_materials.py \
  --workdir 软件著作权申请资料 \
  --project <项目目录> \
  --software-name "<软件全称>" \
  --version "V1.0" \
  --design-mode auto
```

Useful options:

```bash
--design-mode auto    # Build design doc when manual has no real images
--design-mode always  # Always build 02-软件设计说明书.docx
--design-mode never   # Never build design doc
--min-source-pages 70 # Internal source-code target page count
```

## Output

Formal files are written to:

```text
软件著作权申请资料/正式资料/
├── 01-软件信息采集表.docx
├── 02-软件使用说明书.docx
├── 02-软件设计说明书.docx
├── 03-源代码交存文档.docx
├── 软著材料生成规则.md
└── 生成报告.md
```

Validation output:

```text
软件著作权申请资料/校验报告.md
```

Blocking issues in `校验报告.md` should be fixed before submission. Warnings are meant for human review.

## Important Notes

- Source-code material is extracted from real project files. The skill should not invent code.
- The internal source document excludes common dependency, build, virtualenv, lock-file, and test paths.
- If source code is insufficient for 70 pages, the validator warns. If it is below 60 pages, validation blocks by default.
- If screenshots are unavailable, the manual keeps visible screenshot placeholders and the builder can generate a design document as a fallback.
- This tool prepares local materials. It does not submit applications to the official copyright registration system.

## Attribution

Based on [`Fokkyp/SoftwareCopyright-Skill`](https://github.com/Fokkyp/SoftwareCopyright-Skill).

Internal customization adds:

- internal four-document output profile
- merged source-code deposit document
- application information DOCX
- design-document fallback
- internal validation report

## License

MIT License. See [LICENSE](LICENSE).
