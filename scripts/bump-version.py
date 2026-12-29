#!/usr/bin/env python3
"""
Synchronize and validate `[project].version` across all `ae/*/project.ae.toml` libraries.

Usage:
  python scripts/bump-version.py                      # print current synchronized version
  python scripts/bump-version.py 0.1.6                # set explicit SemVer on all libraries
  python scripts/bump-version.py --patch              # bump patch (0.1.5 -> 0.1.6)
  python scripts/bump-version.py --minor              # bump minor (0.1.5 -> 0.2.0)
  python scripts/bump-version.py --major              # bump major (0.1.5 -> 1.0.0)
  python scripts/bump-version.py --check              # verify all libraries share one valid SemVer
  python scripts/bump-version.py --check --tag v0.1.6 # also verify version matches release tag
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SEMVER_RE = re.compile(r"^([0-9]+)\.([0-9]+)\.([0-9]+)(?:-([0-9A-Za-z.-]+))?$")
SECTION_RE = re.compile(r"^\s*\[([^\]]+)\]\s*$")
VERSION_LINE_RE = re.compile(r'^(\s*version\s*=\s*")([^"]*)(".*)$')


def parse_semver(value: str) -> tuple[int, int, int, str | None]:
    m = SEMVER_RE.fullmatch(value)
    if not m:
        raise ValueError(
            f"Invalid SemVer '{value}' (expected MAJOR.MINOR.PATCH or MAJOR.MINOR.PATCH-prerelease)"
        )
    return int(m.group(1)), int(m.group(2)), int(m.group(3)), m.group(4)


def discover_manifests(repo_root: Path) -> list[Path]:
    return sorted(
        p for p in repo_root.glob("*/project.ae.toml") if p.is_file()
    )


def read_project_version(toml_path: Path) -> str:
    in_project = False
    for line in toml_path.read_text(encoding="utf-8").splitlines():
        sm = SECTION_RE.match(line)
        if sm:
            in_project = sm.group(1).strip() == "project"
            continue
        if in_project:
            vm = VERSION_LINE_RE.match(line)
            if vm:
                return vm.group(2).strip()
    raise ValueError(f"{toml_path}: missing [project].version")


def rewrite_project_version(toml_path: Path, new_version: str) -> str:
    raw = toml_path.read_text(encoding="utf-8")
    newline = "\r\n" if "\r\n" in raw else "\n"
    trailing_nl = raw.endswith("\n")
    lines = raw.splitlines()
    in_project = False
    replaced = False
    old_version = ""

    for idx, line in enumerate(lines):
        sm = SECTION_RE.match(line)
        if sm:
            in_project = sm.group(1).strip() == "project"
            continue
        if in_project:
            vm = VERSION_LINE_RE.match(line)
            if vm:
                old_version = vm.group(2).strip()
                lines[idx] = f"{vm.group(1)}{new_version}{vm.group(3)}"
                replaced = True
                break

    if not replaced:
        raise ValueError(f"{toml_path}: missing [project].version")

    out = newline.join(lines) + (newline if trailing_nl else "")
    toml_path.write_text(out, encoding="utf-8", newline="")
    return old_version


def check_repo(repo_root: Path, expected_tag: str | None = None) -> tuple[str | None, list[str]]:
    manifests = discover_manifests(repo_root)
    if not manifests:
        return None, [f"No */project.ae.toml files found under {repo_root}"]

    errors: list[str] = []
    versions: dict[Path, str] = {}
    for p in manifests:
        rel = p.relative_to(repo_root)
        try:
            ver = read_project_version(p)
            parse_semver(ver)
            versions[p] = ver
        except Exception as exc:
            errors.append(f"{rel}: {exc}")

    if errors:
        return None, errors

    unique = sorted(set(versions.values()))
    if len(unique) > 1:
        detail = ", ".join(f"{p.parent.name}={v}" for p, v in versions.items())
        errors.append(f"Library versions are out of sync: {detail}")
        return None, errors

    current = unique[0]
    if expected_tag:
        expected = expected_tag[1:] if expected_tag.startswith("v") else expected_tag
        if current != expected:
            errors.append(
                f"Tag '{expected_tag}' does not match synchronized library version '{current}'"
            )
            return current, errors

    return current, []


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]

    ap = argparse.ArgumentParser(
        description="Inspect, validate, or bump synchronized versions across all ae/* libraries."
    )
    ap.add_argument("version", nargs="?", help="Explicit target SemVer (e.g. 0.1.6 or 0.2.0-rc.1)")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--patch", action="store_true", help="Increment patch version (X.Y.Z -> X.Y.(Z+1))")
    mode.add_argument("--minor", action="store_true", help="Increment minor version (X.Y.Z -> X.(Y+1).0)")
    mode.add_argument("--major", action="store_true", help="Increment major version (X.Y.Z -> (X+1).0.0)")
    mode.add_argument("--check", action="store_true", help="Verify all libraries share one valid SemVer")
    ap.add_argument("--tag", default="", help="With --check, verify synchronized version matches tag (e.g. v0.1.6)")
    args = ap.parse_args()

    if args.tag and not args.check:
        ap.error("--tag can only be used together with --check")

    if args.check:
        if args.version is not None:
            ap.error("cannot combine --check with an explicit version")
        current, errors = check_repo(repo_root, expected_tag=args.tag or None)
        if errors:
            for err in errors:
                print(f"ERROR: {err}", file=sys.stderr)
            return 1
        manifests = discover_manifests(repo_root)
        names = ", ".join(p.parent.name for p in manifests)
        extra = f" (matches tag {args.tag})" if args.tag else ""
        print(f"OK: ae libraries [{names}] synchronized at {current}{extra}")
        return 0

    current, errors = check_repo(repo_root)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    assert current is not None

    if args.version is None and not (args.patch or args.minor or args.major):
        print(current)
        return 0

    if args.version is not None and (args.patch or args.minor or args.major):
        ap.error("cannot combine an explicit version with --patch/--minor/--major")

    major, minor, patch, _pre = parse_semver(current)
    if args.version is not None:
        parse_semver(args.version)
        target = args.version
    elif args.major:
        target = f"{major + 1}.0.0"
    elif args.minor:
        target = f"{major}.{minor + 1}.0"
    else:
        target = f"{major}.{minor}.{patch + 1}"

    manifests = discover_manifests(repo_root)
    for p in manifests:
        old = rewrite_project_version(p, target)
        print(f"Updated {p.relative_to(repo_root)}: {old} -> {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
