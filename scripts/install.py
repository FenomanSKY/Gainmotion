#!/usr/bin/env python3
# [Modified by Gemini - 2026-12-05] Cross-platform multi-agent skill installer for Gainmotion (added product-launch Category 3 alongside router, motion-text & preset-edit)
"""
Install Gainmotion skills into Claude Code, Codex, Cursor, Gemini/Antigravity,
OpenCode, Hermes, or any custom Agent Skills directory.

Zero external dependencies (Python standard library only).

Examples:
  python scripts/install.py --agent claude
  python scripts/install.py --agent antigravity
  python scripts/install.py --agent claude --category motion-text
  python scripts/install.py --agent claude --category preset-edit
  python scripts/install.py --agent claude --category product-launch
  python scripts/install.py --agent claude --project /path/to/my-repo
  python scripts/install.py --agent all --mode copy
  python scripts/install.py --agent claude --include-shared --dry-run
  python scripts/install.py --list
"""
import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"
SHARED_SKILLS_DIR = REPO_ROOT / "shared" / "reference-skills"
VALID_CATEGORIES = ("router", "motion-text", "preset-edit", "product-launch")


def parse_skill_metadata(skill_dir: Path) -> dict[str, str]:
    """Read skill_id and category from SKILL.md YAML frontmatter using stdlib only."""
    meta = {"skill_id": "99", "category": "shared"}
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return meta
    text = skill_md.read_text(encoding="utf-8", errors="ignore")
    if not text.startswith("---"):
        return meta
    parts = text.split("---", 2)
    if len(parts) < 3:
        return meta
    fm = parts[1]
    id_match = re.search(r'^\s*skill_id:\s*["\']?([^"\'\r\n]+)["\']?\s*$', fm, re.MULTILINE)
    cat_match = re.search(r'^\s*category:\s*["\']?([^"\'\r\n]+)["\']?\s*$', fm, re.MULTILINE)
    if id_match:
        meta["skill_id"] = id_match.group(1).strip()
    if cat_match:
        meta["category"] = cat_match.group(1).strip()
    return meta


def discover_skills(include_shared: bool = False) -> dict[str, dict]:
    found: dict[str, dict] = {}
    if SKILLS_DIR.is_dir():
        entries = []
        for child in sorted(SKILLS_DIR.iterdir()):
            if child.is_dir() and (child / "SKILL.md").is_file():
                meta = parse_skill_metadata(child)
                entries.append((meta["skill_id"], child.name, child, meta["category"]))
        for sid, name, path, cat in sorted(entries, key=lambda x: (x[0], x[1])):
            found[name] = {"path": path, "skill_id": sid, "category": cat}
    if include_shared and SHARED_SKILLS_DIR.is_dir():
        for child in sorted(SHARED_SKILLS_DIR.iterdir()):
            if child.is_dir() and (child / "SKILL.md").is_file():
                found[child.name] = {"path": child, "skill_id": "shared", "category": "shared"}
    return found


def resolve_target_dirs(agent: str, project_dir: Path | None) -> dict[str, Path]:
    home = Path.home()
    if project_dir is not None:
        base = project_dir.resolve()
        mapping = {
            "claude": base / ".claude" / "skills",
            "agents": base / ".agents" / "skills",
            "codex": base / ".agents" / "skills",
            "opencode": base / ".agents" / "skills",
            "cursor": base / ".cursor" / "skills",
            "gemini": base / ".gemini" / "skills",
            "antigravity": base / ".agents" / "skills",
        }
        if agent == "all":
            return {
                "claude": mapping["claude"],
                "agents": mapping["agents"],
                "cursor": mapping["cursor"],
            }
        if agent not in mapping:
            raise ValueError(f"Agent '{agent}' does not support --project installs.")
        return {agent: mapping[agent]}

    hermes_dir = (
        Path(os.environ.get("LOCALAPPDATA", home / "AppData" / "Local")) / "hermes" / "skills"
        if platform.system() == "Windows"
        else home / ".hermes" / "skills"
    )
    mapping = {
        "claude": home / ".claude" / "skills",
        "agents": home / ".agents" / "skills",
        "codex": home / ".agents" / "skills",
        "opencode": home / ".agents" / "skills",
        "cursor": home / ".cursor" / "skills",
        "gemini": home / ".gemini" / "config" / "skills",
        "antigravity": home / ".gemini" / "config" / "skills",
        "hermes": hermes_dir,
    }
    if agent == "all":
        return {
            "claude": mapping["claude"],
            "agents": mapping["agents"],
            "cursor": mapping["cursor"],
            "gemini": mapping["gemini"],
            "hermes": mapping["hermes"],
        }
    if agent not in mapping:
        raise ValueError(f"Unknown agent '{agent}'.")
    return {agent: mapping[agent]}


def remove_existing(dst: Path) -> None:
    if dst.is_symlink() or (platform.system() == "Windows" and dst.is_dir() and os.path.islink(dst)):
        dst.unlink()
    elif dst.is_dir():
        if platform.system() == "Windows":
            # Safely remove Windows directory junction without deleting source contents
            res = subprocess.run(["cmd", "/c", "rmdir", str(dst)], capture_output=True)
            if res.returncode != 0 and dst.exists():
                shutil.rmtree(dst)
        else:
            shutil.rmtree(dst)
    elif dst.exists():
        dst.unlink()


def install_one(src: Path, dst: Path, mode: str, force: bool, dry_run: bool) -> str:
    if dst.exists() or dst.is_symlink():
        if not force:
            return f"SKIP   {dst} (already exists; pass --force to replace)"
        if not dry_run:
            remove_existing(dst)

    if dry_run:
        return f"DRYRUN {mode.upper():4s} {dst} -> {src}"

    dst.parent.mkdir(parents=True, exist_ok=True)
    if mode == "copy":
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store", ".runtime"))
        return f"COPY   {dst} <- {src}"

    # Symlink / Windows Directory Junction mode
    if platform.system() == "Windows":
        res = subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(dst), str(src)],
            capture_output=True,
            text=True,
        )
        if res.returncode == 0:
            return f"LINK   {dst} -> {src}"
        # Fallback to copy if junctions are restricted
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store", ".runtime"))
        return f"COPY   {dst} <- {src} (junction fallback)"
    else:
        os.symlink(src, dst, target_is_directory=True)
        return f"LINK   {dst} -> {src}"


def register_antigravity_skills_json(
    config_path: Path,
    selected: dict[str, dict],
    available: dict[str, dict],
    dry_run: bool,
) -> list[str]:
    """
    Register Gainmotion's real skill source directories in Antigravity's skills.json.

    Antigravity CLI (agy) on Windows skips NTFS directory junctions during directory
    scans, so registering the real source directory in ~/.gemini/config/skills.json
    (or <project>/.agents/skills.json) ensures live discovery of /gainmotion and all
    selected skills without duplicating files on disk.
    """
    logs: list[str] = []
    by_parent_selected: dict[Path, list[str]] = {}
    by_parent_all: dict[Path, list[str]] = {}
    for name, info in available.items():
        parent = info["path"].parent.resolve()
        by_parent_all.setdefault(parent, []).append(name)
    for name, info in selected.items():
        parent = info["path"].parent.resolve()
        by_parent_selected.setdefault(parent, []).append(name)

    desired_entries: list[dict] = []
    for parent, names in by_parent_selected.items():
        entry: dict = {"path": parent.as_posix()}
        if sorted(names) != sorted(by_parent_all.get(parent, [])):
            entry["include_only"] = sorted(names)
        desired_entries.append(entry)

    if dry_run:
        for entry in desired_entries:
            suffix = f" include_only={entry['include_only']}" if "include_only" in entry else ""
            logs.append(f"DRYRUN JSON {config_path} += {entry['path']}{suffix}")
        return logs

    data: dict = {}
    if config_path.is_file():
        try:
            loaded = json.loads(config_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                data = loaded
        except (OSError, ValueError):
            data = {}

    existing = data.get("entries")
    if not isinstance(existing, list):
        existing = []

    def _norm(p: str) -> str:
        return os.path.normcase(os.path.normpath(p))

    desired_by_key = {_norm(e["path"]): e for e in desired_entries}
    merged: list[dict] = []
    seen: set[str] = set()
    for item in existing:
        if isinstance(item, dict) and isinstance(item.get("path"), str):
            key = _norm(item["path"])
            if key in desired_by_key:
                merged.append(desired_by_key[key])
                seen.add(key)
                continue
        merged.append(item)

    for entry in desired_entries:
        key = _norm(entry["path"])
        if key not in seen:
            merged.append(entry)
            seen.add(key)

    data["entries"] = merged
    config_path.parent.mkdir(parents=True, exist_ok=True)
    config_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    for entry in desired_entries:
        suffix = f" include_only={entry['include_only']}" if "include_only" in entry else ""
        logs.append(f"JSON   {config_path} += {entry['path']}{suffix}")
    return logs


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Install Gainmotion skills into Claude Code and other AI coding agents."
    )
    parser.add_argument(
        "--agent",
        choices=["claude", "agents", "codex", "cursor", "gemini", "antigravity", "opencode", "hermes", "all"],
        default="claude",
        help="Target AI agent (default: claude).",
    )
    parser.add_argument(
        "--category",
        action="append",
        choices=list(VALID_CATEGORIES),
        help="Filter skills by Gainmotion category (repeatable: router, motion-text, preset-edit, product-launch).",
    )
    parser.add_argument(
        "--skill",
        action="append",
        help="Specific skill slug to install (repeatable). Defaults to all matching skills in skills/.",
    )
    parser.add_argument(
        "--include-shared",
        action="store_true",
        help="Also install shared reference skills (e.g., kinetic-mograph-master).",
    )
    parser.add_argument(
        "--project",
        type=Path,
        default=None,
        help="Install into a specific project directory instead of user home (~).",
    )
    parser.add_argument(
        "--mode",
        choices=["link", "copy"],
        default="link",
        help="Install via symlink/junction ('link', default) or full file copy ('copy').",
    )
    parser.add_argument("--list", action="store_true", help="List discovered skills grouped by category and exit.")
    parser.add_argument("--force", action="store_true", help="Overwrite existing skill directories.")
    parser.add_argument("--dry-run", action="store_true", help="Preview actions without modifying files.")
    args = parser.parse_args()

    available = discover_skills(include_shared=args.include_shared)
    if not available:
        print("No skills found in skills/.", file=sys.stderr)
        return 1

    if args.list:
        print("Gainmotion Skill Catalog:")
        for cat in (*VALID_CATEGORIES, "shared"):
            items = [(k, v) for k, v in available.items() if v["category"] == cat]
            if not items:
                continue
            print(f"\n  [{cat}]")
            for name, info in items:
                print(f"    #{info['skill_id']}  {name}  ->  {info['path']}")
        return 0

    selected = dict(available)
    if args.category:
        allowed = set(args.category)
        if args.include_shared:
            allowed.add("shared")
        selected = {k: v for k, v in selected.items() if v["category"] in allowed}

    if args.skill:
        missing = [s for s in args.skill if s not in available]
        if missing:
            print(f"Unknown skill(s): {', '.join(missing)}. Available: {', '.join(available)}", file=sys.stderr)
            return 1
        selected = {s: available[s] for s in args.skill}

    if not selected:
        print("No skills matched the requested filters.", file=sys.stderr)
        return 1

    targets = resolve_target_dirs(args.agent, args.project)
    cat_summary = ",".join(args.category) if args.category else "all"
    print(f"Gainmotion Installer | category={cat_summary} | mode={args.mode} | dry_run={args.dry_run}")
    print(f"Skills ({len(selected)}): " + ", ".join(f"{k} [{v['category']}]" for k, v in selected.items()))
    for agent_name, target_root in targets.items():
        print(f"\n[{agent_name}] -> {target_root}")
        for skill_name, info in selected.items():
            dst_path = target_root / skill_name
            print(" ", install_one(info["path"], dst_path, args.mode, args.force, args.dry_run))
        if (
            platform.system() == "Windows"
            and args.mode == "link"
            and agent_name in ("gemini", "antigravity")
        ):
            skills_json = (
                args.project.resolve() / ".agents" / "skills.json"
                if args.project is not None
                else Path.home() / ".gemini" / "config" / "skills.json"
            )
            for line in register_antigravity_skills_json(skills_json, selected, available, args.dry_run):
                print(" ", line)

    print("\nDone.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
