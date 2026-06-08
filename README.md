# Guangya Paper Generator

Codex skill for generating Guangya Wisdom course papers from the bundled
template, reference notes, and generation script.

## Contents

- `SKILL.md` - skill instructions
- `scripts/generate_guangya_paper.py` - DOCX generation script
- `assets/guangya_template.docx` - required Word template
- `assets/source_materials/` - original course reference files
- `references/` - extracted format, schema, and course-reference notes
- `agents/openai.yaml` - optional agent configuration

## Install

Copy this directory into your Codex skills directory:

```powershell
Copy-Item -Recurse . "$env:USERPROFILE\.codex\skills\guangya-paper-generator"
```

Then restart or refresh Codex so the skill can be discovered.

## Notes

The generation workflow depends on the bundled template and reference files.
Do not remove files from `assets/` or `references/` unless the skill
instructions are updated at the same time.
