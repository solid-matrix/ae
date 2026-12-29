#!/usr/bin/env python3
"""
Cross-platform CI test driver for the `ae` official standard library repository.

Subcommands:
  lint   Run `ae fmt --check` and `ae doc --check` across all ae/* libraries.
  cross  Run `ae build --mode release` across all 11 open-source sysroot targets.
  test   Run `ae test` across (library x target x mode x cpu) matrix.
"""

from __future__ import annotations

import argparse
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

OPEN_SOURCE_TARGETS = [
    "linux-x86_64-gnu",
    "linux-x86_64-musl",
    "linux-aarch64-gnu",
    "linux-aarch64-musl",
    "linux-x86-gnu",
    "linux-x86-musl",
    "windows-x86_64-gnu",
    "windows-aarch64-gnu",
    "windows-x86-gnu",
    "macos-aarch64-darwin",
    "macos-x86_64-darwin",
]


def detect_host_arch() -> str:
    m = platform.machine().lower()
    if m in ("x86_64", "amd64", "x64"):
        return "x86_64"
    if m in ("aarch64", "arm64"):
        return "aarch64"
    if m in ("i386", "i686", "x86"):
        return "x86"
    return m


def target_arch(triple: str) -> str:
    parts = triple.split("-")
    return parts[1] if len(parts) >= 3 else ""


def cpu_applies_to_target(cpu: str, triple: str, host_arch: str) -> bool:
    arch = target_arch(triple)
    if cpu == "baseline":
        return True
    if cpu == "native":
        return arch == host_arch
    if cpu.startswith(("x86-64", "core2", "haswell", "skylake", "znver", "sapphirerapids", "alderlake")):
        return arch == "x86_64"
    if cpu.startswith(("neoverse-", "cortex-", "apple-m", "armv8", "armv9")):
        return arch == "aarch64"
    return True


def discover_libraries(repo_dir: Path) -> list[tuple[str, Path]]:
    ae_ns = repo_dir / "ae"
    libs: list[tuple[str, Path]] = []
    if ae_ns.is_dir():
        for child in sorted(ae_ns.iterdir()):
            if child.is_dir() and (child / "project.ae.toml").is_file():
                libs.append((f"ae/{child.name}", child.resolve()))
    return libs


def build_child_env(target: str | None, host_arch: str) -> dict[str, str]:
    env = os.environ.copy()
    if target is not None and sys.platform.startswith("win"):
        if target.startswith("windows-") and target.endswith("-msvc") and target_arch(target) != host_arch:
            env.pop("LIB", None)
    return env


def run_step(
    label: str,
    cmd: list[str],
    cwd: Path | None = None,
    env: dict[str, str] | None = None,
) -> tuple[bool, float]:
    print(f"==> {label}", flush=True)
    t0 = time.monotonic()
    proc = subprocess.run(cmd, cwd=str(cwd) if cwd else None, env=env)
    dt = time.monotonic() - t0
    ok = proc.returncode == 0
    status = "PASS" if ok else f"FAIL (exit {proc.returncode})"
    print(f"    [{status}] {label} ({dt:.2f}s)", flush=True)
    return ok, dt


def clean_project(ae_bin: Path, proj_dir: Path, repo_dir: Path) -> None:
    subprocess.run(
        [str(ae_bin), "clean", "-p", str(proj_dir), "--repo-dir", str(repo_dir.resolve())],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def cmd_lint(args: argparse.Namespace, libs: list[tuple[str, Path]], repo_dir: Path) -> int:
    ae_bin = Path(args.ae).resolve()
    failures: list[str] = []
    total = 0
    t_start = time.monotonic()

    for name, pdir in libs:
        total += 1
        ok, _ = run_step(f"fmt --check [{name}]", [str(ae_bin), "fmt", "--check"], cwd=pdir)
        if not ok:
            failures.append(f"fmt:{name}")
            if not args.keep_going:
                return 1

        total += 1
        ok, _ = run_step(
            f"doc --check [{name}]",
            [str(ae_bin), "doc", "-p", str(pdir), "--check", "--repo-dir", str(repo_dir.resolve())],
        )
        if not ok:
            failures.append(f"doc:{name}")
            if not args.keep_going:
                return 1

    dt = time.monotonic() - t_start
    print(f"\nLint summary: {total - len(failures)}/{total} passed in {dt:.2f}s", flush=True)
    if failures:
        print("Failed checks:", ", ".join(failures), file=sys.stderr)
        return 1
    return 0


def cmd_cross(args: argparse.Namespace, libs: list[tuple[str, Path]], repo_dir: Path) -> int:
    ae_bin = Path(args.ae).resolve()
    targets = [t.strip() for t in args.targets.split(",") if t.strip()] if args.targets else OPEN_SOURCE_TARGETS
    mode = args.mode
    host_arch = detect_host_arch()

    failures: list[str] = []
    total = 0
    t_start = time.monotonic()

    for name, pdir in libs:
        for target in targets:
            total += 1
            cmd = [
                str(ae_bin),
                "build",
                "-p",
                str(pdir),
                "--target",
                target,
                "--mode",
                mode,
                "--repo-dir",
                str(repo_dir.resolve()),
            ]
            ok, _ = run_step(
                f"build [{name}] target={target} mode={mode}",
                cmd,
                env=build_child_env(target, host_arch),
            )
            if not ok:
                failures.append(f"{name}@{target}")
                if not args.keep_going:
                    clean_project(ae_bin, pdir, repo_dir)
                    return 1
        clean_project(ae_bin, pdir, repo_dir)

    dt = time.monotonic() - t_start
    print(f"\nCross-build summary: {total - len(failures)}/{total} passed in {dt:.2f}s", flush=True)
    if failures:
        print("Failed cross-builds:", ", ".join(failures), file=sys.stderr)
        return 1
    return 0


def cmd_test(args: argparse.Namespace, libs: list[tuple[str, Path]], repo_dir: Path) -> int:
    ae_bin = Path(args.ae).resolve()
    targets = [t.strip() for t in args.targets.split(",") if t.strip()]
    modes = [m.strip() for m in args.modes.split(",") if m.strip()]
    cpus = [c.strip() for c in args.cpus.split(",") if c.strip()]
    host_arch = detect_host_arch()

    if not targets:
        print("Error: --targets must specify at least one target", file=sys.stderr)
        return 2

    failures: list[str] = []
    total = 0
    t_start = time.monotonic()

    for name, pdir in libs:
        for target in targets:
            applicable_cpus = [c for c in cpus if cpu_applies_to_target(c, target, host_arch)]
            if not applicable_cpus:
                applicable_cpus = ["baseline"]
            for mode in modes:
                for cpu in applicable_cpus:
                    total += 1
                    cmd = [
                        str(ae_bin),
                        "test",
                        "-p",
                        str(pdir),
                        "--target",
                        target,
                        "--mode",
                        mode,
                        "--cpu",
                        cpu,
                        "-j",
                        str(args.jobs),
                        "--repo-dir",
                        str(repo_dir.resolve()),
                    ]
                    if args.timeout_ms > 0:
                        cmd.extend(["--timeout", str(args.timeout_ms)])
                    label = f"test [{name}] target={target} mode={mode} cpu={cpu}"
                    ok, _ = run_step(label, cmd, env=build_child_env(target, host_arch))
                    if not ok:
                        failures.append(f"{name}@{target}/{mode}/{cpu}")
                        if not args.keep_going:
                            clean_project(ae_bin, pdir, repo_dir)
                            return 1
        clean_project(ae_bin, pdir, repo_dir)

    dt = time.monotonic() - t_start
    print(f"\nTest matrix summary: {total - len(failures)}/{total} passed in {dt:.2f}s", flush=True)
    if failures:
        print("Failed test runs:", ", ".join(failures), file=sys.stderr)
        return 1
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Cross-platform CI test driver for ae standard libraries.")
    sub = ap.add_subparsers(dest="command", required=True)

    def add_common(p: argparse.ArgumentParser) -> None:
        p.add_argument("--ae", required=True, help="Path to ae(.exe) binary")
        p.add_argument("--repo-dir", required=True, help="Path to repo root containing ae/*")
        p.add_argument("--keep-going", action="store_true", help="Run all remaining items even after failures")

    p_lint = sub.add_parser("lint", help="Run ae fmt --check and ae doc --check")
    add_common(p_lint)

    p_cross = sub.add_parser("cross", help="Run cross-compilation build checks")
    add_common(p_cross)
    p_cross.add_argument("--targets", default="", help="Comma-separated target triples (default: all 11 open-source targets)")
    p_cross.add_argument("--mode", default="release", choices=["debug", "release"])

    p_test = sub.add_parser("test", help="Run ae test matrix")
    add_common(p_test)
    p_test.add_argument("--targets", required=True, help="Comma-separated target triples to execute")
    p_test.add_argument("--modes", default="debug,release", help="Comma-separated build modes")
    p_test.add_argument("--cpus", default="baseline", help="Comma-separated CPU profiles")
    p_test.add_argument("--jobs", type=int, default=4, help="Parallel test jobs passed to ae test -j")
    p_test.add_argument("--timeout-ms", type=int, default=30000, help="Per-test timeout in milliseconds")

    args = ap.parse_args()

    repo_dir = Path(args.repo_dir).resolve()
    libs = discover_libraries(repo_dir)
    if not libs:
        print(f"Error: no ae/* libraries found under {repo_dir}", file=sys.stderr)
        return 2

    print("Discovered libraries:", ", ".join(name for name, _ in libs), flush=True)

    if args.command == "lint":
        return cmd_lint(args, libs, repo_dir)
    if args.command == "cross":
        return cmd_cross(args, libs, repo_dir)
    if args.command == "test":
        return cmd_test(args, libs, repo_dir)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
