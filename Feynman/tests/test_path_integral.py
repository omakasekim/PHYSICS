import re
import unittest
from xml.etree import ElementTree
from feynman.visualizer import FeynmanVisualizer
import math
from feynman.path_integral import PathIntegralEngine, HBAR, M_ELECTRON
from feynman.book import FeynmanBookGenerator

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


class TestPathIntegral(unittest.TestCase):
    def test_classical_action_analytical(self):
        mass = 1.0
        x_a = 0.0
        x_b = 2.0
        t_total = 4.0
        # S_cl = m * (x_b - x_a)^2 / (2 * t_total) = 1.0 * 4 / (2 * 4) = 0.5
        action = PathIntegralEngine.classical_action_free_particle(mass, x_a, x_b, t_total)
        self.assertAlmostEqual(action, 0.5, places=6)

    def test_discretized_action_matches_analytical(self):
        mass = M_ELECTRON
        x_a = 0.0
        x_b = 1.0e-9
        t_total = 1.0e-15
        steps = 100
        times = [i * t_total / (steps - 1) for i in range(steps)]
        positions = [x_a + (x_b - x_a) * (t / t_total) for t in times]

        s_num = PathIntegralEngine.compute_path_action(times, positions, mass)
        s_exact = PathIntegralEngine.classical_action_free_particle(mass, x_a, x_b, t_total)

        self.assertAlmostEqual(s_num, s_exact, delta=s_exact * 1e-4)

    def test_stationary_least_action_principle(self):
        mass = M_ELECTRON
        x_a = 0.0
        x_b = 1.0e-9
        t_total = 1.0e-15
        steps = 200
        times = [i * t_total / (steps - 1) for i in range(steps)]

        # Classical path
        pos_cl = PathIntegralEngine.generate_variational_path(times, x_a, x_b, perturbation_amplitude=0.0)
        s_cl = PathIntegralEngine.compute_path_action(times, pos_cl, mass)

        # Variational paths with positive and negative deviations
        for amp in [-0.5e-9, -0.2e-9, 0.2e-9, 0.5e-9]:
            pos_var = PathIntegralEngine.generate_variational_path(times, x_a, x_b, perturbation_amplitude=amp)
            s_var = PathIntegralEngine.compute_path_action(times, pos_var, mass)
            # Action must be strictly greater than classical action
            self.assertGreater(s_var, s_cl)

    def test_analytical_propagator(self):
        mass = M_ELECTRON
        x_a = 0.0
        x_b = 1.0e-9
        t_total = 1.0e-15
        k_val = PathIntegralEngine.free_particle_propagator_analytical(mass, x_a, x_b, t_total)
        self.assertNotEqual(k_val, 0j)
        self.assertFalse(math.isnan(k_val.real))
        self.assertFalse(math.isnan(k_val.imag))

    def test_html_generator(self):
        gen = FeynmanBookGenerator()
        html = gen.generate_html()
        self.assertIn("<!DOCTYPE html>", html)
        self.assertIn("Richard Feynman", html)
        self.assertIn("renderMathInElement", html)
        self.assertIn("<svg", html)

    def test_propagator_solves_the_schroedinger_equation(self):
        # i hbar dK/dt = -hbar^2 / 2m d^2K/dx^2, in units with hbar = m = 1
        def k(x, t):
            return PathIntegralEngine.free_particle_propagator_analytical(1.0, 0.3, x, t, hbar=1.0)

        h = 1e-3
        for x, t in ((1.1, 0.7), (-0.4, 2.0)):
            left = 1j * (k(x, t + h) - k(x, t - h)) / (2.0 * h)
            right = -0.5 * (k(x + h, t) - 2.0 * k(x, t) + k(x - h, t)) / h**2
            self.assertAlmostEqual(abs(left / right - 1.0), 0.0, places=4)

    def test_propagator_needs_time_and_mass(self):
        for mass, t_total in ((1.0, 0.0), (1.0, -1.0), (0.0, 1.0)):
            with self.assertRaises(ValueError):
                PathIntegralEngine.free_particle_propagator_analytical(mass, 0.0, 1.0, t_total, hbar=1.0)
        for times in ([], [0.0], [1.0, 1.0]):
            with self.assertRaises(ValueError):
                PathIntegralEngine.generate_variational_path(times, 0.0, 1.0, 0.1)

    def test_action_in_a_potential(self):
        # Harmonic oscillator, quarter period from rest: S = -m omega x_a x_b / sin = 0 for x_b = 0
        steps = 4000
        times = [0.5 * math.pi * i / steps for i in range(steps + 1)]
        path = [math.cos(t) for t in times]
        action = PathIntegralEngine.compute_path_action(times, path, 1.0, lambda x: 0.5 * x * x)
        self.assertAlmostEqual(action, 0.0, places=6)
        # The classical path has less action than its neighbors with the same ends
        for amplitude in (-0.1, 0.1):
            neighbor = [x + amplitude * math.sin(2.0 * t) for t, x in zip(times, path)]
            self.assertGreater(PathIntegralEngine.compute_path_action(times, neighbor, 1.0, lambda x: 0.5 * x * x), action)

    def test_figures_are_complete(self):
        vis = FeynmanVisualizer()
        for svg in (vis.render_path_bundle_svg(), vis.render_phasor_interference_svg()):
            self.assertEqual(texts_outside(svg), [])
            self.assertEqual(markers_missing(svg), [])
            self.assertNotIn('"auto"', ElementTree.fromstring(svg).get("height", ""))

if __name__ == "__main__":
    unittest.main()
