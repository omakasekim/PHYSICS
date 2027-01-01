# PHYSICS: Unified Foundational Physics & Quantum Theory Suite

[![CI](https://github.com/omakasekim/PHYSICS/actions/workflows/ci.yml/badge.svg)](https://github.com/omakasekim/PHYSICS/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Korean Docs](https://img.shields.io/badge/docs-%ED%95%9C%EA%B5%AD%EC%96%B4-brightgreen.svg)](./README.ko.md)

A unified monorepo bringing together the monumental discoveries of physics giants—Newton, Maxwell, Boltzmann, Planck, Einstein, Schrodinger, Heisenberg, Dirac, and Feynman.

Every sub-directory contains a readable digital edition, the physics of the work as tested Python code, vector figures, unit tests, and HTML and PDF export.

## Repository Directory

| Sub-Directory | Physical Scope & Key Formulations | Interactive Book & Proof CLI | Key Test Suite |
| :--- | :--- | :--- | :--- |
| **[`Newton/`](./Newton)** | Classical mechanics, universal gravitation ($F = G \frac{m_1 m_2}{r^2}$), orbital dynamics | `python3 -m Newton.newton.cli serve` | `tests/test_mechanics.py` |
| **[`Maxwell/`](./Maxwell)** | Classical electrodynamics, displacement current, electromagnetic waves ($c = 1/\sqrt{\mu_0 \varepsilon_0}$) | `python3 -m Maxwell.maxwell.cli serve` | `tests/test_electrodynamics.py` |
| **[`Boltzmann/`](./Boltzmann)** | Statistical mechanics, entropy ($S = k_B \ln \Omega$), Maxwell-Boltzmann velocity distribution | `python3 -m Boltzmann.boltzmann.cli serve` | `tests/test_statistical_mechanics.py` |
| **[`Planck/`](./Planck)** | Quantum of action, blackbody spectral radiance, Ultraviolet Catastrophe resolution ($E = nh\nu$) | `python3 -m Planck.planck.cli serve` | `tests/test_blackbody.py` |
| **[`Einstein/`](./Einstein)** | Special and General Relativity, Lorentz invariance, mass-energy equivalence ($E = mc^2$), perihelion precession, light deflection | `python3 -m Einstein.einstein.cli serve` | `tests/test_relativity.py` |
| **[`Schrodinger/`](./Schrodinger)** | Wave mechanics, particle in a box, harmonic oscillator, bound state quantization | `python3 -m Schrodinger.schrodinger.cli serve` | `tests/test_wave_mechanics.py` |
| **[`Heisenberg/`](./Heisenberg)** | Matrix mechanics, non-commutative operator algebra, canonical commutation $[X, P] = i\hbar$, uncertainty principle | `python3 -m Heisenberg.heisenberg.cli serve` | `tests/test_matrix_mechanics.py` |
| **[`Dirac/`](./Dirac)** | Relativistic quantum mechanics, Dirac equation, Clifford algebra Gamma matrices, antimatter prediction | `python3 -m Dirac.dirac.cli serve` | `tests/test_relativistic_qm.py` |
| **[`Feynman/`](./Feynman)** | Action of discretized paths, principle of least action, free particle propagator ($K = \int \mathcal{D}[x] e^{iS/\hbar}$ in closed form) | `python3 -m Feynman.feynman.cli serve` | `tests/test_path_integral.py` |

## Quick Start & Verification

### Cloning the Repository

```bash
git clone https://github.com/omakasekim/PHYSICS.git
cd PHYSICS
```

### Running All Unit Test Suites

Run the unified verification harness (syntax check, all 9 physics suites with `-W error`, CLI calculation checks, and standalone HTML book exports):

```bash
python3 -W error scripts/verify_all.py
# Or:
make test
```

Each physical engine and proof module can also be tested individually:

```bash
# Newton
cd Newton && python3 -W error -m unittest discover tests && cd ..

# Maxwell
cd Maxwell && python3 -W error -m unittest discover tests && cd ..

# Boltzmann
cd Boltzmann && python3 -W error -m unittest discover tests && cd ..

# Planck
cd Planck && python3 -W error -m unittest discover tests && cd ..

# Einstein
cd Einstein && python3 -W error -m unittest discover tests && cd ..

# Schrodinger
cd Schrodinger && python3 -W error -m unittest discover tests && cd ..

# Heisenberg
cd Heisenberg && python3 -W error -m unittest discover tests && cd ..

# Dirac
cd Dirac && python3 -W error -m unittest discover tests && cd ..

# Feynman
cd Feynman && python3 -W error -m unittest discover tests && cd ..
```

### Launching Interactive Books Locally

Each digital edition has responsive vector graphics and formulas rendered by KaTeX, which the browser loads from the jsDelivr CDN. The Newton, Boltzmann, Planck, Dirac, and Feynman editions also have live controls:

```bash
# Newton's Principia
python3 -m Newton.newton.cli serve --port 8080

# Maxwell's Electrodynamics
python3 -m Maxwell.maxwell.cli serve --port 8081

# Boltzmann's Statistical Mechanics
python3 -m Boltzmann.boltzmann.cli serve --port 8082

# Planck's Blackbody Radiation
python3 -m Planck.planck.cli serve --port 8083

# Einstein's Relativity
python3 -m Einstein.einstein.cli serve --port 8084

# Schrodinger's Wave Mechanics
python3 -m Schrodinger.schrodinger.cli serve --port 8085

# Heisenberg's Matrix Mechanics
python3 -m Heisenberg.heisenberg.cli serve --port 8086

# Dirac's Relativistic Quantum Mechanics
python3 -m Dirac.dirac.cli serve --port 8087

# Feynman's Path Integrals
python3 -m Feynman.feynman.cli serve --port 8088
```

### Exporting Standalone Books (HTML & PDF)

PDF export uses an installed Chrome or Chromium. Without one, the book is written as HTML, which any browser can print to PDF.

```bash
# Export Maxwell Electrodynamics to publication PDF
python3 -m Maxwell.maxwell.cli export --out Maxwell_Electrodynamics.pdf

# Export Dirac Relativistic Quantum Mechanics to publication PDF
python3 -m Dirac.dirac.cli export --out Dirac_Equation.pdf

# Export Feynman Path Integrals to publication PDF
python3 -m Feynman.feynman.cli export --out Feynman_Path_Integrals.pdf

# Export Planck Blackbody Radiation to publication PDF
python3 -m Planck.planck.cli export --out Planck_Blackbody_Radiation.pdf
```

## Structure & Architecture

```
PHYSICS/
├── LICENSE
├── README.md
├── Newton/
│   ├── newton/
│   │   ├── mechanics.py
│   │   ├── propositions.py
│   │   ├── visualizer.py
│   │   ├── book.py
│   │   └── cli.py
│   └── tests/
├── Maxwell/
│   ├── maxwell/
│   │   ├── electrodynamics.py
│   │   ├── visualizer.py
│   │   ├── book.py
│   │   └── cli.py
│   └── tests/
├── Boltzmann/
│   ├── boltzmann/
│   └── tests/
├── Planck/
│   ├── planck/
│   └── tests/
├── Einstein/
│   ├── einstein/
│   └── tests/
├── Schrodinger/
│   ├── schrodinger/
│   └── tests/
├── Heisenberg/
│   ├── heisenberg/
│   └── tests/
├── Dirac/
│   ├── dirac/
│   └── tests/
└── Feynman/
    ├── feynman/
    └── tests/
```

## License

MIT License - Copyright (c) 2026 Jeong Hoon Kim. See `LICENSE` for details.
