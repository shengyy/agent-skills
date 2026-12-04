#!/usr/bin/env python3
"""Validate every skill under skills/.

Checks, for each skills/<name>/SKILL.md:
  1. frontmatter exists (delimited by --- ... ---)
  2. `name` and `description` are present and non-empty
  3. the folder name matches the `name` field
  4. SKILL.md has a body after the frontmatter
  5. frontmatter values are strict-YAML-safe (no unquoted ": ", which GitHub's
     frontmatter renderer and other strict parsers reject)
  6. relative links in the skill's .md files resolve to files inside the skill
     directory (agents load references through them, and a skill is installed
     on its own, so a link out of the directory breaks after install)

No third-party dependencies — runs on a bare python3 (CI and local alike).
Exit code 0 = all good, 1 = at least one problem.
"""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
LINK_RE = re.compile(r"\]\(([^)\s]+)\)")
INLINE_CODE_RE = re.compile(r"`[^`]*`")


def parse_frontmatter(text: str):
    """Return (frontmatter_dict, body) or (None, reason) on failure."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, "缺少 frontmatter 起始分隔符 '---'"
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return None, "frontmatter 没有结束分隔符 '---'"
    fm = {}
    for raw in lines[1:end]:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if ":" not in raw:
            continue
        key, _, val = raw.partition(":")
        fm[key.strip()] = val.strip()
    body = "\n".join(lines[end + 1 :]).strip()
    return fm, body


def broken_links(skill_dir: pathlib.Path) -> list[str]:
    """Relative links in the skill's .md files that miss or leave the skill dir.

    Fenced code blocks and inline code are skipped: they hold example content,
    not links the agent follows.
    """
    problems = []
    for md in sorted(skill_dir.rglob("*.md")):
        in_fence = False
        for no, line in enumerate(md.read_text(encoding="utf-8").splitlines(), 1):
            if line.lstrip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            for target in LINK_RE.findall(INLINE_CODE_RE.sub("", line)):
                if re.match(r"[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
                    continue
                path = (md.parent / target.split("#", 1)[0]).resolve()
                rel = f"{md.relative_to(ROOT)}:{no}"
                if not path.is_relative_to(skill_dir.resolve()):
                    problems.append(f"{rel}: 链接 `{target}` 指到 skill 目录之外，单独安装后会失效")
                elif not path.exists():
                    problems.append(f"{rel}: 链接 `{target}` 指向的文件不存在")
    return problems


def unexpected_markdown_files() -> list[str]:
    """Allow only README.md and AGENTS.md outside skills/<name>/."""
    allowed_root = {ROOT / "README.md", ROOT / "AGENTS.md"}
    problems = []
    for md in sorted(ROOT.rglob("*.md")):
        if any(part.startswith(".") for part in md.relative_to(ROOT).parts):
            if md.relative_to(ROOT).parts[0] == ".git":
                continue
        if md in allowed_root:
            continue
        rel = md.relative_to(ROOT)
        if len(rel.parts) >= 3 and rel.parts[0] == "skills":
            continue
        problems.append(f"{rel}: 仓库外层只保留 README.md 与 AGENTS.md，其余说明放入对应 skill 目录或转入脚本检查")
    return problems


def main() -> int:
    if not SKILLS_DIR.is_dir():
        print(f"✗ 找不到 skills/ 目录: {SKILLS_DIR}")
        return 1

    skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())
    if not skill_dirs:
        print("✗ skills/ 下没有任何 skill 目录")
        return 1

    errors: list[str] = unexpected_markdown_files()
    ok: list[str] = []

    for d in skill_dirs:
        rel = d.relative_to(ROOT)
        skill_md = d / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"{rel}/: 缺少 SKILL.md")
            continue

        fm, body = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
        if fm is None:
            errors.append(f"{rel}/SKILL.md: {body}")
            continue

        name = fm.get("name", "")
        desc = fm.get("description", "")
        if not name:
            errors.append(f"{rel}/SKILL.md: frontmatter 缺少非空的 `name`")
        if not desc:
            errors.append(f"{rel}/SKILL.md: frontmatter 缺少非空的 `description`")
        if name and name != d.name:
            errors.append(
                f"{rel}/SKILL.md: `name: {name}` 与目录名 `{d.name}` 不一致"
            )
        if not body:
            errors.append(f"{rel}/SKILL.md: frontmatter 之后没有正文内容")

        # strict-YAML safety: an unquoted scalar value containing ": " (colon-space) is parsed
        # as a nested mapping and breaks strict YAML parsers (e.g. GitHub's frontmatter renderer).
        yaml_ok = True
        for k, v in fm.items():
            quoted = len(v) >= 2 and ((v[0] == '"' and v[-1] == '"') or (v[0] == "'" and v[-1] == "'"))
            if ": " in v and not quoted:
                errors.append(
                    f"{rel}/SKILL.md: frontmatter `{k}` 的值含未加引号的 ': '（破坏严格 YAML，如 GitHub 渲染）"
                    "——去掉冒号后的空格，或给整个值加引号"
                )
                yaml_ok = False

        link_errors = broken_links(d)
        errors.extend(link_errors)

        if name and desc and name == d.name and body and yaml_ok and not link_errors:
            ok.append(d.name)

    print(f"扫描 {len(skill_dirs)} 个 skill 目录\n")
    for name in ok:
        print(f"  ✓ {name}")
    if errors:
        print()
        for e in errors:
            print(f"  ✗ {e}")
        print(f"\n校验失败：{len(errors)} 个问题。")
        return 1

    print(f"\n全部通过 ✓ （{len(ok)} 个 skill）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
