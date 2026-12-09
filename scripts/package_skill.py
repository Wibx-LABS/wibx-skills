#!/usr/bin/env python3
"""
Skill Packager - Creates a distributable .skill file of a skill folder

Usage:
    python utils/package_skill.py <path/to/skill-folder> [output-directory]

Example:
    python utils/package_skill.py skills/public/my-skill
    python utils/package_skill.py skills/public/my-skill ./dist
"""

import fnmatch
import json
import sys
import zipfile
from pathlib import Path

# Allow running as `python scripts/package_skill.py ...` (sibling import).
sys.path.insert(0, str(Path(__file__).resolve().parent))
from quick_validate import validate_skill

# Patterns to exclude when packaging skills.
EXCLUDE_DIRS = {"__pycache__", "node_modules"}
EXCLUDE_GLOBS = {"*.pyc", "*.skill"}
EXCLUDE_FILES = {".DS_Store", ".env"}
# Directories excluded only at the skill root (not when nested deeper).
ROOT_EXCLUDE_DIRS = {"evals"}
# Fixed zip timestamp (the earliest a zip can represent) so packaging is
# reproducible and CI can diff a rebuilt package against the committed one.
ZIP_EPOCH = (1980, 1, 1, 0, 0, 0)


def should_exclude(rel_path: Path) -> bool:
    """Check if a path should be excluded from packaging."""
    parts = rel_path.parts
    if any(part in EXCLUDE_DIRS for part in parts):
        return True
    # rel_path is relative to skill_path.parent, so parts[0] is the skill
    # folder name and parts[1] (if present) is the first subdir.
    if len(parts) > 1 and parts[1] in ROOT_EXCLUDE_DIRS:
        return True
    name = rel_path.name
    if name in EXCLUDE_FILES:
        return True
    return any(fnmatch.fnmatch(name, pat) for pat in EXCLUDE_GLOBS)


def package_skill(skill_path, output_dir=None):
    """
    Package a skill folder into a .skill file.

    Args:
        skill_path: Path to the skill folder
        output_dir: Optional output directory for the .skill file (defaults to current directory)

    Returns:
        Path to the created .skill file, or None if error
    """
    skill_path = Path(skill_path).resolve()

    # Validate skill folder exists
    if not skill_path.exists():
        print(f"❌ Error: Skill folder not found: {skill_path}")
        return None

    if not skill_path.is_dir():
        print(f"❌ Error: Path is not a directory: {skill_path}")
        return None

    # Validate SKILL.md exists
    skill_md = skill_path / "SKILL.md"
    if not skill_md.exists():
        print(f"❌ Error: SKILL.md not found in {skill_path}")
        return None

    # Run validation before packaging
    print("🔍 Validating skill...")
    valid, message = validate_skill(skill_path)
    if not valid:
        print(f"❌ Validation failed: {message}")
        print("   Please fix the validation errors before packaging.")
        return None
    print(f"✅ {message}\n")

    # Determine output location
    skill_name = skill_path.name
    if output_dir:
        output_path = Path(output_dir).resolve()
        output_path.mkdir(parents=True, exist_ok=True)
    else:
        output_path = Path.cwd()

    skill_filename = output_path / f"{skill_name}.skill"

    # Create the .skill file (zip format)
    try:
        with zipfile.ZipFile(skill_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
            # Sorted walk + fixed timestamps so the same source always produces
            # byte-identical output. Without this, CI cannot tell a stale package
            # from a fresh one (mtimes come from whenever the repo was cloned).
            for file_path in sorted(skill_path.rglob('*')):
                if not file_path.is_file():
                    continue
                arcname = file_path.relative_to(skill_path.parent)
                if should_exclude(arcname):
                    print(f"  Skipped: {arcname}")
                    continue
                info = zipfile.ZipInfo(str(arcname), date_time=ZIP_EPOCH)
                info.compress_type = zipfile.ZIP_DEFLATED
                # Preserve only the exec bit; everything else gets a fixed mode.
                mode = 0o755 if file_path.stat().st_mode & 0o100 else 0o644
                info.external_attr = mode << 16
                zipf.writestr(info, file_path.read_bytes())
                print(f"  Added: {arcname}")

        print(f"\n✅ Successfully packaged skill to: {skill_filename}")
        return skill_filename

    except Exception as e:
        print(f"❌ Error creating .skill file: {e}")
        return None


REPO_URL = "https://github.com/Wibx-LABS/wibx-skills"

# Claude chat (claude.ai / Desktop) rejects big skill uploads, so --chat ships
# only this bootstrap: it clones the full skill, pinned to one commit, into the
# sandbox and hands over to the real SKILL.md. github.com is on claude.ai's
# default network allowlist.
CHAT_SKILL_MD = """---
name: {name}
description: {description}
---

# {name} (pacote leve do Claude chat)

Este pacote traz só este arquivo. A skill completa (scripts, templates, marcas, vendor)
mora no GitHub e é baixada no primeiro uso da conversa:

```bash
d=/tmp/wibx-skills
[ -d $d ] || {{ git clone -q --filter=blob:none --no-checkout {repo} $d &&
  git -C $d sparse-checkout set skills/{name} && git -C $d checkout -q {sha}; }}
```

Depois leia `/tmp/wibx-skills/skills/{name}/SKILL.md` e siga-o, com essa pasta como raiz
da skill (todo caminho relativo dele parte dali).

Se o clone falhar por rede, peça ao usuário para ligar o acesso à internet em
Settings > Capabilities (em conta de organização, o dono libera `github.com`).
"""


def package_chat(skill_path, output_dir, description, sha):
    """Write <name>-chat.zip holding only the bootstrap SKILL.md."""
    name = Path(skill_path).resolve().name
    out = Path(output_dir).resolve() / f"{name}-chat.zip"
    out.parent.mkdir(parents=True, exist_ok=True)
    text = CHAT_SKILL_MD.format(name=name, description=json.dumps(description, ensure_ascii=False), repo=REPO_URL, sha=sha)
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zipf:
        zipf.writestr(zipfile.ZipInfo(f"{name}/SKILL.md", date_time=ZIP_EPOCH), text)
    return out


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--chat":
        # ponytail: pins origin/main as fetched now; build after the release merges.
        import subprocess
        if len(sys.argv) != 5:
            sys.exit('Usage: package_skill.py --chat <skill-folder> <output-dir> "<description, max 200>"')
        _, _, skill, out, desc = sys.argv
        if len(desc) > 200:
            sys.exit(f"description has {len(desc)} chars; claude.ai allows 200")
        root = Path(__file__).resolve().parent.parent
        subprocess.run(["git", "-C", str(root), "fetch", "-q", "origin", "main"], check=True)
        sha = subprocess.run(["git", "-C", str(root), "rev-parse", "origin/main"],
                             check=True, capture_output=True, text=True).stdout.strip()
        print(package_chat(skill, out, desc, sha), "pinned to", sha)
        return

    if len(sys.argv) < 2:
        print("Usage: python utils/package_skill.py <path/to/skill-folder> [output-directory]")
        print("\nExample:")
        print("  python utils/package_skill.py skills/public/my-skill")
        print("  python utils/package_skill.py skills/public/my-skill ./dist")
        sys.exit(1)

    skill_path = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else None

    print(f"📦 Packaging skill: {skill_path}")
    if output_dir:
        print(f"   Output directory: {output_dir}")
    print()

    result = package_skill(skill_path, output_dir)

    if result:
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
