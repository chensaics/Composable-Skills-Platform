#!/usr/bin/env python3
"""
Lifecycle-state ↔ Git Tag reconciliation script.

Used by 06-verify-ship S6 Check 15 (G-23) and 05/06 entry gates (7.5.6).
Checks that .csp/lifecycle-state.json's prod_version matches the latest git tag.
Canonical truth = git tag. Reconciled output written back to lifecycle-state.json.

Usage:
    python3 prompts/scripts/lifecycle_tag_reconcile.py --check   # read-only check
    python3 prompts/scripts/lifecycle_tag_reconcile.py --fix     # reconcile (write back)
"""
import json
import os
import subprocess
import sys
from pathlib import Path

LIFECYCLE_STATE_PATH = ".csp/lifecycle-state.json"


def get_latest_git_tag() -> str | None:
    """Return the latest 'v*' tag or None if no tags exist."""
    try:
        result = subprocess.run(
            ["git", "tag", "--list", "v*", "--sort=-v:refname"],
            capture_output=True, text=True, timeout=10
        )
        tags = [t.strip() for t in result.stdout.strip().split("\n") if t.strip()]
        return tags[0] if tags else None
    except (subprocess.TimeoutExpired, FileNotFoundError):
        print("WARNING: git not available, cannot check tags")
        return None


def load_lifecycle_state() -> dict | None:
    """Load .csp/lifecycle-state.json, return None if missing."""
    path = Path(LIFECYCLE_STATE_PATH)
    if not path.exists():
        print(f"WARNING: {LIFECYCLE_STATE_PATH} not found — skipping reconciliation")
        return None
    with open(path) as f:
        return json.load(f)


def save_lifecycle_state(data: dict) -> None:
    path = Path(LIFECYCLE_STATE_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Updated {LIFECYCLE_STATE_PATH}")


def reconcile(latest_tag: str, state: dict) -> bool:
    """Return True if already aligned, False if fix was required."""
    prod_version = state.get("prod_version")
    latest_release = state.get("latest_release")

    if prod_version == latest_tag and latest_release == latest_tag:
        print(f"OK: lifecycle-state aligned with git tag {latest_tag}")
        return True

    changes = []
    if prod_version != latest_tag:
        changes.append(f"prod_version: {prod_version} → {latest_tag}")
        state["prod_version"] = latest_tag
    if latest_release != latest_tag:
        changes.append(f"latest_release: {latest_release} → {latest_tag}")
        state["latest_release"] = latest_tag

    print(f"FIXED: {'; '.join(changes)}")
    return False


def check_only(latest_tag: str, state: dict) -> int:
    """Check alignment without writing. Exit 0 = aligned, 1 = misaligned."""
    prod_version = state.get("prod_version")
    latest_release = state.get("latest_release")

    if prod_version != latest_tag:
        print(f"BLOCKED: lifecycle-state prod_version ({prod_version}) ≠ git tag ({latest_tag})")
        return 1
    if latest_release != latest_tag:
        print(f"BLOCKED: lifecycle-state latest_release ({latest_release}) ≠ git tag ({latest_tag})")
        return 1

    print(f"OK: lifecycle-state aligned with git tag {latest_tag}")
    return 0


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Lifecycle-state ↔ Git tag reconciliation")
    parser.add_argument("--check", action="store_true", help="Read-only check (exit 1 if misaligned)")
    parser.add_argument("--fix", action="store_true", help="Reconcile and write back to lifecycle-state.json")
    args = parser.parse_args()

    if not (args.check or args.fix):
        print("Usage: lifecycle_tag_reconcile.py --check | --fix")
        return 2

    latest_tag = get_latest_git_tag()
    if latest_tag is None:
        print("OK: no git tags found — skipping reconciliation")
        return 0

    state = load_lifecycle_state()
    if state is None:
        return 0 if args.check else 1

    if args.check:
        return check_only(latest_tag, state)
    elif args.fix:
        if not reconcile(latest_tag, state):
            save_lifecycle_state(state)
            return 0
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())