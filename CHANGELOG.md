# Changelog

All notable changes to the `PHYSICS` monorepo are documented in this file.

## [0.2.1] - 2027-01-02

All nine packages are at version 1.0.1.

### Security
- Boltzmann, Planck, and Feynman: `serve` listened on every network interface and served a fixed folder in `/tmp`, so others on the network could reach it. It now listens on this computer only and keeps the page in memory, like the other editions.

### Fixed: numbers and formulas
- Feynman: the page showed an action of 4.5547e-25 J·s before the first change; it is 4.5547e-34. The propagator refuses a time of zero, and `propagate` prints negative parts readably.
- Planck: the page showed 3.864e+13 for the Rayleigh-Jeans value at the peak; it is 7.561e+14. `integrate_planck_radiance` agrees with the Stefan-Boltzmann law at any temperature; its fixed limits lost 3% at 300 K and nearly everything at 3 K.
- Dirac: the page showed 592.536 keV for a momentum of 300 keV/c; it is 592.554 keV.
- Einstein: orbits are integrated with a 4th-order method. The old method's own error was about 40 times Mercury's precession. `precession` now shows both the formula and the integrated orbit, 42.98 arcseconds per century each.
- Heisenberg: the uncertainty check accepts states that are not normalized, works in SI units, and refuses states that reach the highest level of the truncated matrices, where it gave wrong answers.
- Schrodinger: quantum numbers, lengths, and frequencies that do not exist are refused. `wavefunction(0, x)` was zero everywhere and `energy_level(-1)` negative.
- Boltzmann: a multiplicity below 1 is refused. It gave a negative entropy.
- Newton: Proposition 1 gives as many points as asked for; `orbit` reports the largest error and refuses an eccentricity outside 0 to 0.9.

### Fixed: pages and figures
- Boltzmann, Planck, Dirac, and Feynman: formulas in the results are typeset again after a change, numbers outside the limits are not used, and choosing another gas keeps the temperature.
- Newton: the orbit laboratory draws the ellipse of the orbit (it drew a circle) and goes on sweeping areas after the eccentricity is changed.
- Schrodinger: the energy levels and wavefunctions of the well and the oscillator are drawn to scale.
- Dirac: the gamma matrices are labeled with σx, σy, and σz, and the labels of the Dirac sea no longer overlap.
- Maxwell: the wave figure shows the energy flux that its legend names. The comment on the constants says which ones are exact.
- Feynman: both ends of the path are labeled inside the figure, and the phasors have arrowheads.
- All figures are valid SVG files.

### Fixed: command line
- Wrong input gives a one-line error instead of a traceback. PDF export finds Chrome or Chromium on Linux and macOS and falls back to HTML. Export reports the size of the file.

### Changed
- READMEs say what the code does. Removed claims of features that are not there, such as sliders in every edition and a numerical sum over histories.
- 153 tests (52 before). Some old tests could not fail, because they compared values near 1e-22 to 15 decimal places.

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
