import math
import re
import unittest
from xml.etree import ElementTree
from schrodinger.wave_mechanics import HBAR, M_ELECTRON, PotentialWellSolver, HarmonicOscillatorWavefunctions
from schrodinger.visualizer import SchrodingerVisualizer
from schrodinger.book import SchrodingerBookGenerator

def texts_outside(svg):
    """Labels of an SVG drawing that start or end outside its canvas (width estimated)."""
    root = ElementTree.fromstring(svg)
    width, height = (float(v) for v in root.get("viewBox").split()[2:])
    outside = []

    def visit(element, dx, dy):
        shift = re.match(r"translate\((-?[\d.]+), *(-?[\d.]+)\)", element.get("transform", ""))
        if shift:
            dx, dy = dx + float(shift[1]), dy + float(shift[2])
        if element.tag.endswith("}text") and "rotate" not in element.get("transform", ""):
            length = 0.5 * float(element.get("font-size")) * len("".join(element.itertext()))
            start = dx + float(element.get("x")) - {"middle": 0.5, "end": 1.0}.get(element.get("text-anchor"), 0.0) * length
            if not (0 <= start and start + length <= width and 0 < dy + float(element.get("y")) <= height):
                outside.append("".join(element.itertext()))
        for child in element:
            visit(child, dx, dy)

    visit(root, 0.0, 0.0)
    return outside


def markers_missing(svg):
    """Arrowheads and gradients that are used in an SVG drawing but not defined."""
    defined = {e.get("id") for e in ElementTree.fromstring(svg).iter()}
    return [name for name in re.findall(r"url\(#(.*?)\)", svg) if name not in defined]


class TestSchrodingerWaveMechanics(unittest.TestCase):
    def setUp(self):
        self.solver = PotentialWellSolver(length=1.0e-9)

    def test_energy_scaling(self):
        e1 = self.solver.energy_eigenvalue(1)
        e2 = self.solver.energy_eigenvalue(2)
        e3 = self.solver.energy_eigenvalue(3)
        self.assertAlmostEqual(e2 / e1, 4.0, places=5)
        self.assertAlmostEqual(e3 / e1, 9.0, places=5)

    def test_wavefunction_boundary_conditions(self):
        for n in [1, 2, 3]:
            self.assertAlmostEqual(self.solver.wavefunction(n, 0.0), 0.0)
            self.assertAlmostEqual(self.solver.wavefunction(n, 1.0e-9), 0.0)

    def test_orthonormality(self):
        # Self-normalization = 1.0
        norm1 = self.solver.integrate_overlap(1, 1)
        self.assertAlmostEqual(norm1, 1.0, places=3)
        # Orthogonality = 0.0
        overlap12 = self.solver.integrate_overlap(1, 2)
        self.assertAlmostEqual(overlap12, 0.0, places=3)

    def test_harmonic_oscillator(self):
        sho = HarmonicOscillatorWavefunctions(omega=1.0e15)
        e0 = sho.energy_level(0)
        e1 = sho.energy_level(1)
        self.assertAlmostEqual((e1 - e0) / (HBAR * 1.0e15), 1.0)
        # Ground state maximum at origin x=0
        psi0_0 = sho.ground_state(0.0)
        psi0_1 = sho.ground_state(1.0e-10)
        self.assertGreater(psi0_0, psi0_1)

    def test_svg_rendering(self):
        vis = SchrodingerVisualizer()
        svg_well = vis.render_potential_well_svg()
        svg_harm = vis.render_harmonic_oscillator_svg()
        self.assertIn("<svg", svg_well)
        self.assertIn("Infinite Square Well", svg_well)
        self.assertIn("<svg", svg_harm)
        self.assertIn("Harmonic Oscillator", svg_harm)

    def test_book_generation(self):
        gen = SchrodingerBookGenerator()
        html_doc = gen.generate_html()
        self.assertIn("<!DOCTYPE html>", html_doc)
        self.assertIn("Erwin Schrödinger", html_doc)
        self.assertIn("katex", html_doc)

    def test_states_solve_the_wave_equation(self):
        # -hbar^2 / 2m psi'' + V psi = E psi, by central differences
        def energy(psi, potential, x, h):
            curvature = (psi(x + h) - 2.0 * psi(x) + psi(x - h)) / h**2
            return -HBAR**2 / (2.0 * M_ELECTRON) * curvature / psi(x) + potential(x)

        for n in (1, 2, 3):
            found = energy(lambda x: self.solver.wavefunction(n, x), lambda x: 0.0, 0.21e-9, 1e-13)
            self.assertAlmostEqual(found / self.solver.energy_eigenvalue(n), 1.0, places=4)

        sho = HarmonicOscillatorWavefunctions(omega=1.0e15)
        for n, psi in enumerate((sho.ground_state, sho.first_excited_state)):
            found = energy(psi, lambda x: 0.5 * M_ELECTRON * (sho.omega * x)**2, 0.17e-9, 1e-13)
            self.assertAlmostEqual(found / sho.energy_level(n), 1.0, places=4)
            norm = sum(psi(i * 1e-12)**2 for i in range(-4000, 4001)) * 1e-12
            self.assertAlmostEqual(norm, 1.0, places=6)

    def test_impossible_quantum_numbers_are_refused(self):
        sho = HarmonicOscillatorWavefunctions()
        for call in (
            lambda: self.solver.wavefunction(0, 0.5e-9),
            lambda: self.solver.energy_eigenvalue(0),
            lambda: self.solver.integrate_overlap(1, 1, 0),
            lambda: sho.energy_level(-1),
            lambda: PotentialWellSolver(length=0.0),
            lambda: HarmonicOscillatorWavefunctions(omega=-1.0),
        ):
            with self.assertRaises(ValueError):
                call()

    def test_figures_are_to_scale(self):
        def parse(svg):
            root = ElementTree.fromstring(svg)
            levels = [float(e.get("y1")) for e in root.iter() if e.tag.endswith("line") and e.get("stroke") == "#cbd5e1"]
            curves = {
                e.get("stroke"): [tuple(map(float, p.split(","))) for p in e.get("points").split()]
                for e in root.iter() if e.tag.endswith("polyline")
            }
            return levels, curves

        vis = SchrodingerVisualizer()
        levels, _ = parse(vis.render_potential_well_svg())
        heights = [350.0 - y for y in levels]
        self.assertAlmostEqual(heights[1] / heights[0], 4.0)
        self.assertAlmostEqual(heights[2] / heights[0], 9.0)

        levels, curves = parse(vis.render_harmonic_oscillator_svg())
        bottom = max(y for _, y in curves["#475569"])
        self.assertAlmostEqual((bottom - levels[1]) / (bottom - levels[0]), 3.0)
        # V(x) = k (x - center)^2; where V = E_0, psi_0 has fallen to exp(-1/2) of its top
        center = next(x for x, y in curves["#475569"] if y == bottom)
        x, y = curves["#475569"][0]
        k = (bottom - y) / (x - center)**2
        turning = center + math.sqrt((bottom - levels[0]) / k)
        top = levels[0] - min(y for _, y in curves["#2563eb"])
        _, y = min(curves["#2563eb"], key=lambda p: abs(p[0] - turning))
        self.assertAlmostEqual((levels[0] - y) / top, math.exp(-0.5), delta=0.03)

    def test_figures_are_complete(self):
        vis = SchrodingerVisualizer()
        for svg in (vis.render_potential_well_svg(), vis.render_harmonic_oscillator_svg()):
            self.assertEqual(texts_outside(svg), [])
            self.assertEqual(markers_missing(svg), [])
            self.assertNotIn('"auto"', ElementTree.fromstring(svg).get("height", ""))

if __name__ == "__main__":
    unittest.main()
