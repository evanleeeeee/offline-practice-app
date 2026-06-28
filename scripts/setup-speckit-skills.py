#!/usr/bin/env python3
"""Generate Cursor speckit skills from .specify/templates/commands (one-time setup)."""
from __future__ import annotations

import re
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
COMMANDS_DIR = PROJECT / ".specify" / "templates" / "commands"
SKILLS_DIR = PROJECT / ".cursor" / "skills"


def parse_frontmatter(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    fm_block = text[3:end].strip()
    body = text[end + 4 :].lstrip("\n")
    meta: dict = {}
    current_key = None
    for line in fm_block.splitlines():
        if line.startswith("  ") and current_key:
            sub = line.strip()
            if ":" in sub:
                k, v = sub.split(":", 1)
                if isinstance(meta.get(current_key), dict):
                    meta[current_key][k.strip()] = v.strip()
            continue
        if ":" not in line:
            continue
        key, val = line.split(":", 1)
        key, val = key.strip(), val.strip()
        if val == "":
            meta[key] = {}
            current_key = key
        else:
            meta[key] = val
            current_key = key
    return meta, body


def rewrite_paths(text: str) -> str:
    text = re.sub(r"(^|[\s`\"'(])scripts/", r"\1.specify/scripts/", text)
    text = re.sub(r"(^|[\s`\"'(])templates/", r"\1.specify/templates/", text)
    text = re.sub(r"(^|[\s`\"'(])memory/", r"\1.specify/memory/", text)
    return text.replace(".specify/.specify/", ".specify/")


def render_skill(cmd_name: str, frontmatter: dict, body: str) -> str:
    skill_name = f"speckit-{cmd_name.replace('.', '-')}"
    description = frontmatter.get("description", f"Spec-kit workflow: {skill_name}")
    scripts = frontmatter.get("scripts") or {}
    script_cmd = scripts.get("ps") if isinstance(scripts, dict) else None
    if script_cmd:
        script_cmd = script_cmd.replace("{ARGS}", "$ARGUMENTS")
        body = body.replace("{SCRIPT}", script_cmd)
    body = body.replace("{ARGS}", "$ARGUMENTS").replace("__AGENT__", "cursor-agent")
    body = body.replace("__CONTEXT_FILE__", ".cursor/rules/specify-rules.mdc")
    body = rewrite_paths(body)
    fm = (
        "---\n"
        f"name: {skill_name}\n"
        f"description: {description}\n"
        "compatibility: Requires spec-kit project structure with .specify/ directory\n"
        "metadata:\n"
        "  author: github-spec-kit\n"
        f"  source: core:commands/{cmd_name}.md\n"
        "---\n"
    )
    return fm + body


def main() -> None:
    SKILLS_DIR.mkdir(parents=True, exist_ok=True)
    for cmd_file in sorted(COMMANDS_DIR.glob("*.md")):
        raw = cmd_file.read_text(encoding="utf-8")
        frontmatter, body = parse_frontmatter(raw)
        cmd_name = cmd_file.stem
        skill_name = f"speckit-{cmd_name.replace('.', '-')}"
        out_dir = SKILLS_DIR / skill_name
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "SKILL.md").write_text(
            render_skill(cmd_name, frontmatter, body), encoding="utf-8"
        )
        print(f"  {skill_name}/SKILL.md")
    print(f"Done: {len(list(COMMANDS_DIR.glob('*.md')))} skills")


if __name__ == "__main__":
    main()
