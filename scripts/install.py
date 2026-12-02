#!/usr/bin/env python3
# [Modified by Gemini - 2026-12-02] Cross-platform multi-agent skill installer for Gainmotion
"""
Install Gainmotion skills into Claude Code, Codex, Cursor, Gemini/Antigravity,
OpenCode, Hermes, or any custom Agent Skills directory.

Zero external dependencies (Python standard library only).

Examples:
  python scripts/install.py --agent claude
  python scripts/install.py --agent claude --project /path/to/my-repo
  python scripts/install.py --agent all --mode copy
  python scripts/install.py --agent claude --include-shared --dry-run
"""
import argparse
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"
SHARED_SKILLS_DIR = REPO_ROOT / "shared" / "reference-skills"


def discover_skills(include_shared: bool = False) -> dict[str, Path]:
    found: dict[str, Path] = {}
    if SKILLS_DIR.is_dir():
        for child in sorted(SKILLS_DIR.iterdir()):
            if child.is_dir() and (child / "SKILL.md").is_file():
                found[child.name] = child
    if include_shared and SHARED_SKILLS_DIR.is_dir():
        for child in sorted(SHARED_SKILLS_DIR.iterdir()):
            if child.is_dir() and (child / "SKILL.md").is_file():
                found[child.name] = child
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
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))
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
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))
        return f"COPY   {dst} <- {src} (junction fallback)"
    else:
        os.symlink(src, dst, target_is_directory=True)
        return f"LINK   {dst} -> {src}"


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
        "--skill",
        action="append",
        help="Specific skill slug to install (repeatable). Defaults to all skills in skills/.",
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
    parser.add_argument("--force", action="store_true", help="Overwrite existing skill directories.")
    parser.add_argument("--dry-run", action="store_true", help="Preview actions without modifying files.")
    args = parser.parse_args()

    available = discover_skills(include_shared=args.include_shared)
    if not available:
        print("No skills found in skills/.", file=sys.stderr)
        return 1

    if args.skill:
        missing = [s for s in args.skill if s not in available]
        if missing:
            print(f"Unknown skill(s): {', '.join(missing)}. Available: {', '.join(available)}", file=sys.stderr)
            return 1
        selected = {s: available[s] for s in args.skill}
    else:
        selected = available

    targets = resolve_target_dirs(args.agent, args.project)
    print(f"Gainmotion Installer | mode={args.mode} | dry_run={args.dry_run}")
    print(f"Skills ({len(selected)}): {', '.join(selected.keys())}")
    for agent_name, target_root in targets.items():
        print(f"\n[{agent_name}] -> {target_root}")
        for skill_name, src_path in selected.items():
            dst_path = target_root / skill_name
            print(" ", install_one(src_path, dst_path, args.mode, args.force, args.dry_run))

    print("\nDone.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
