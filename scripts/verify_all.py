#!/usr/bin/env python3
"""Unified verification harness for the PHYSICS monorepo.

Runs:
  1. Syntax and warning-free compilation across every Python source file.
  2. Strict `-W error` unittest suites for all 9 foundational physics packages.
  3. End-to-end CLI calculation and standalone HTML book export checks.
"""

from __future__ import annotations

import os
import py_compile
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# (Package dir, CLI module, smoke subcommand args, export output flag)
PHYSICS_PACKAGES: tuple[tuple[str, str, list[str], str], ...] = (
    ("Newton", "Newton.newton.cli", ["list"], "--output"),
    ("Maxwell", "Maxwell.maxwell.cli", ["wave-speed"], "--out"),
    ("Boltzmann", "Boltzmann.boltzmann.cli", ["speeds", "--temp", "300"], "--out"),
    ("Planck", "Planck.planck.cli", ["wien", "--temp", "5778"], "--out"),
    ("Einstein", "Einstein.einstein.cli", ["boost", "--beta", "0.6", "--ct", "1.0", "--x", "0.0"], "--output"),
    ("Schrodinger", "Schrodinger.schrodinger.cli", ["well-spectrum", "--length", "1.0", "--states", "4"], "--out"),
    ("Heisenberg", "Heisenberg.heisenberg.cli", ["commutator", "--dimension", "4"], "--output"),
    ("Dirac", "Dirac.dirac.cli", ["clifford"], "--out"),
    ("Feynman", "Feynman.feynman.cli", ["action"], "--out"),
)


def check_syntax() -> int:
    """Compile all first-party Python files in the monorepo."""
    targets = [REPO_ROOT / pkg for pkg, _, _, _ in PHYSICS_PACKAGES] + [REPO_ROOT / "scripts"]
    compiled = 0
    for root in targets:
        if not root.exists():
            continue
        for py_file in sorted(root.rglob("*.py")):
            if "__pycache__" in py_file.parts:
                continue
            py_compile.compile(str(py_file), doraise=True)
            compiled += 1
    print(f"[syntax] Compiled {compiled} Python files with 0 errors.")
    return compiled


def run_unit_tests() -> None:
    """Run all 9 physics stdlib unittest suites with -W error."""
    for pkg, _, _, _ in PHYSICS_PACKAGES:
        pkg_dir = REPO_ROOT / pkg
        cmd = [sys.executable, "-W", "error", "-m", "unittest", "discover", "-s", "tests", "-v"]
        print(f"\n[unittest] Running {pkg} suite...")
        proc = subprocess.run(cmd, cwd=pkg_dir, check=False)
        if proc.returncode != 0:
            raise SystemExit(f"Physics test suite failed for {pkg} (exit {proc.returncode})")


def run_cli_and_export_smoke() -> None:
    """Exercise every physics CLI entrypoint and verify standalone HTML export."""
    env = os.environ.copy()
    env["PYTHONPATH"] = str(REPO_ROOT)
    with tempfile.TemporaryDirectory(prefix="physics_verify_") as tmpdir:
        tmp_path = Path(tmpdir)
        for pkg, module, args, out_flag in PHYSICS_PACKAGES:
            cmd = [sys.executable, "-W", "error", "-m", module, *args]
            proc = subprocess.run(cmd, cwd=REPO_ROOT, env=env, capture_output=True, text=True, check=False)
            if proc.returncode != 0 or not proc.stdout.strip():
                raise SystemExit(
                    f"CLI check failed for {module} {args} (exit {proc.returncode}):\n"
                    f"stdout={proc.stdout}\nstderr={proc.stderr}"
                )

            out_html = tmp_path / f"{pkg.lower()}_book.html"
            export_cmd = [sys.executable, "-W", "error", "-m", module, "export", out_flag, str(out_html)]
            export_proc = subprocess.run(
                export_cmd, cwd=REPO_ROOT, env=env, capture_output=True, text=True, check=False
            )
            if export_proc.returncode != 0 or not out_html.exists() or out_html.stat().st_size < 1024:
                raise SystemExit(
                    f"HTML export check failed for {module} (exit {export_proc.returncode}, "
                    f"exists={out_html.exists()}, size={out_html.stat().st_size if out_html.exists() else 0}):\n"
                    f"stderr={export_proc.stderr}"
                )
            print(f"[cli+export] {pkg}: CLI OK, exported {out_html.stat().st_size:,} bytes HTML.")


def main() -> int:
    check_syntax()
    run_unit_tests()
    run_cli_and_export_smoke()
    print("\n[ok] All PHYSICS verification gates passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
