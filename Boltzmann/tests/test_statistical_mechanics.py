import re
import unittest
from xml.etree import ElementTree
from boltzmann.visualizer import BoltzmannVisualizer
import math
from boltzmann.statistical_mechanics import BoltzmannStatisticalEngine, K_B, M_N2
from boltzmann.book import BoltzmannBookGenerator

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


class TestBoltzmannStatisticalMechanics(unittest.TestCase):
    def test_entropy_calculation(self):
        omega = 1.0e20
        expected = K_B * math.log(omega)
        s_val = BoltzmannStatisticalEngine.entropy(omega)
        self.assertAlmostEqual(s_val / expected, 1.0)
        self.assertAlmostEqual(s_val / 6.35812361e-22, 1.0)

    def test_characteristic_speeds_ratios(self):
        t = 300.0
        m = M_N2
        speeds = BoltzmannStatisticalEngine.characteristic_speeds(t, m)
        vp = speeds["v_probable"]
        vavg = speeds["v_mean"]
        vrms = speeds["v_rms"]

        # Ratios must strictly satisfy:
        # vavg / vp == sqrt(4 / pi)
        # vrms / vp == sqrt(1.5)
        self.assertAlmostEqual(vavg / vp, math.sqrt(4.0 / math.pi), places=6)
        self.assertAlmostEqual(vrms / vp, math.sqrt(1.5), places=6)
        self.assertLess(vp, vavg)
        self.assertLess(vavg, vrms)

    def test_distribution_normalization(self):
        t = 300.0
        m = M_N2
        # For N2 at 300 K, v_rms ~ 516 m/s, so integrating up to 2500 m/s captures > 99.999%
        integral = BoltzmannStatisticalEngine.integrate_distribution(
            v_max=2500.0,
            temperature_k=t,
            mass_kg=m,
            steps=3000
        )
        self.assertAlmostEqual(integral, 1.0, places=3)

    def test_equipartition_kinetic_energy(self):
        t = 300.0
        e_kin = BoltzmannStatisticalEngine.mean_kinetic_energy(t)
        self.assertAlmostEqual(e_kin / 6.2129205e-21, 1.0)

    def test_html_generator(self):
        gen = BoltzmannBookGenerator()
        html = gen.generate_html()
        self.assertIn("<!DOCTYPE html>", html)
        self.assertIn("Ludwig Boltzmann", html)
        self.assertIn("renderMathInElement", html)
        self.assertIn("<svg", html)

    def test_multiplicity_is_a_count(self):
        self.assertEqual(BoltzmannStatisticalEngine.entropy(1), 0.0)
        for omega in (0.5, 0.0, -1.0, float("nan")):
            with self.assertRaises(ValueError):
                BoltzmannStatisticalEngine.entropy(omega)
        # Counts beyond the range of floating point, as an exact integer: ln(10^1000)
        self.assertAlmostEqual(BoltzmannStatisticalEngine.entropy(10**1000) / (K_B * 1000 * math.log(10)), 1.0)
        # Extensive: S(A + B) = S(A) + S(B)
        entropy = BoltzmannStatisticalEngine.entropy
        self.assertAlmostEqual(entropy(6e5 * 7e9) / (entropy(6e5) + entropy(7e9)), 1.0)

    def test_speeds_are_moments_of_the_distribution(self):
        t, m = 300.0, M_N2
        speeds = BoltzmannStatisticalEngine.characteristic_speeds(t, m)
        pdf = lambda v: BoltzmannStatisticalEngine.maxwell_boltzmann_pdf(v, t, m)
        dv = 0.5
        grid = [i * dv for i in range(8000)]
        mean = sum(v * pdf(v) for v in grid) * dv
        square = sum(v * v * pdf(v) for v in grid) * dv
        self.assertAlmostEqual(mean / speeds["v_mean"], 1.0, places=6)
        self.assertAlmostEqual(math.sqrt(square) / speeds["v_rms"], 1.0, places=6)
        self.assertAlmostEqual(0.5 * m * square / BoltzmannStatisticalEngine.mean_kinetic_energy(t), 1.0, places=6)
        self.assertAlmostEqual(max(grid, key=pdf), speeds["v_probable"], delta=dv)

    def test_integral_needs_sensible_limits(self):
        for v_max, steps in ((-1.0, 10), (100.0, 0)):
            with self.assertRaises(ValueError):
                BoltzmannStatisticalEngine.integrate_distribution(v_max, 300.0, M_N2, steps)

    def test_figures_are_complete(self):
        vis = BoltzmannVisualizer()
        for svg in (vis.render_maxwell_boltzmann_svg(), vis.render_entropy_microstates_svg()):
            self.assertEqual(texts_outside(svg), [])
            self.assertEqual(markers_missing(svg), [])
            self.assertNotIn('"auto"', ElementTree.fromstring(svg).get("height", ""))

if __name__ == "__main__":
    unittest.main()
