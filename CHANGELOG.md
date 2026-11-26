# Changelog

All notable changes to the `PHYSICS` monorepo are documented in this file.

## [0.2.0] - 2026-11-27

### Added
- Unified zero-dependency verification harness (`scripts/verify_all.py`) and root `Makefile` covering syntax compilation across all Python modules, strict `-W error` `unittest` execution for all 9 physics suites (52 tests), CLI calculation checks, and standalone HTML book export verification.
- Real multi-version Python CI workflow (`.github/workflows/ci.yml`) testing Python 3.11, 3.12, and 3.13.
- Korean documentation (`README.ko.md`).

### Fixed
- Replaced legacy GitLab clone URLs across the root and all 9 sub-package READMEs with the canonical GitHub repository URL (`https://github.com/omakasekim/PHYSICS.git`).
- Replaced the unused Rust/Docker CI template with active Python verification jobs.

## [0.1.0] - 2026-11-06

### Added
- Initial monorepo release containing `Newton`, `Maxwell`, `Boltzmann`, `Planck`, `Einstein`, `Schrodinger`, `Heisenberg`, `Dirac`, and `Feynman`.
