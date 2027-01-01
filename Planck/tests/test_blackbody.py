import re
import unittest
from xml.etree import ElementTree
from planck.visualizer import PlanckVisualizer
import math
from planck.blackbody import (
    PlanckBlackbodyEngine,
    B_WIEN,
    SIGMA_SB
)
from planck.book import PlanckBookGenerator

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


class TestPlanckBlackbody(unittest.TestCase):
    def test_wien_peak_maximum(self):
        t = 5000.0
        lam_peak = PlanckBlackbodyEngine.wien_peak_wavelength(t)
        b_peak = PlanckBlackbodyEngine.planck_spectral_radiance(lam_peak, t)

        # Perturb wavelength slightly to left and right
        b_left = PlanckBlackbodyEngine.planck_spectral_radiance(lam_peak * 0.98, t)
        b_right = PlanckBlackbodyEngine.planck_spectral_radiance(lam_peak * 1.02, t)

        # Must be a strict local maximum
        self.assertGreater(b_peak, b_left)
        self.assertGreater(b_peak, b_right)

    def test_rayleigh_jeans_long_wavelength_asymptote(self):
        t = 3000.0
        # For very long radio wavelengths (e.g. 10 cm = 0.1 m), Planck matches Rayleigh-Jeans
        lam_long = 0.1
        b_planck = PlanckBlackbodyEngine.planck_spectral_radiance(lam_long, t)
        b_rj = PlanckBlackbodyEngine.rayleigh_jeans_radiance(lam_long, t)

        ratio = b_planck / b_rj
        self.assertAlmostEqual(ratio, 1.0, places=4)

    def test_stefan_boltzmann_exitance(self):
        t = 1000.0
        expected = SIGMA_SB * (t ** 4)
        j_star = PlanckBlackbodyEngine.stefan_boltzmann_exitance(t)
        self.assertAlmostEqual(j_star, expected, places=7)

    def test_stefan_boltzmann_integral(self):
        t = 1500.0
        # Integrate pi * B_lambda d_lambda over wide spectrum
        integral_radiance = PlanckBlackbodyEngine.integrate_planck_radiance(
            temperature_k=t,
            lambda_min=1e-8,
            lambda_max=1e-4,
            steps=5000
        )
        integral_exitance = math.pi * integral_radiance
        expected_exitance = SIGMA_SB * (t ** 4)

        # Within numerical integration discretization margin (~1%)
        self.assertAlmostEqual(integral_exitance, expected_exitance, delta=expected_exitance * 0.02)

    def test_html_generator(self):
        gen = PlanckBookGenerator()
        html = gen.generate_html()
        self.assertIn("<!DOCTYPE html>", html)
        self.assertIn("Max Planck", html)
        self.assertIn("renderMathInElement", html)
        self.assertIn("<svg", html)

    def test_integral_covers_the_spectrum_at_any_temperature(self):
        for t in (2.725, 77.0, 300.0, 5778.0, 1e5, 1e8):
            exitance = math.pi * PlanckBlackbodyEngine.integrate_planck_radiance(t)
            self.assertAlmostEqual(exitance / (SIGMA_SB * t**4), 1.0, places=6, msg=f"{t} K")

    def test_integral_over_a_band(self):
        # Share of sunlight (5778 K) between 380 and 750 nm, from the series for the band integral
        def below(wavelength, t=5778.0):
            x = 6.62607015e-34 * 299792458.0 / (wavelength * 1.380649e-23 * t)
            return 15.0 / math.pi**4 * sum(
                math.exp(-n * x) * (x**3 / n + 3 * x**2 / n**2 + 6 * x / n**3 + 6 / n**4) for n in range(1, 60)
            )
        band = PlanckBlackbodyEngine.integrate_planck_radiance(5778.0, 380e-9, 750e-9)
        share = math.pi * band / (SIGMA_SB * 5778.0**4)
        self.assertAlmostEqual(share, below(750e-9) - below(380e-9), places=6)

    def test_constants(self):
        self.assertAlmostEqual(SIGMA_SB / 5.670374419e-8, 1.0, places=9)
        # x = h c / (lambda_max k T) solves x = 5 (1 - exp(-x))
        x = 6.62607015e-34 * 299792458.0 / (B_WIEN * 1.380649e-23)
        self.assertAlmostEqual(x, 5.0 * (1.0 - math.exp(-x)), places=8)

    def test_integral_refuses_impossible_limits(self):
        for arguments in ((0.0,), (300.0, 1e-5, 1e-6), (300.0, 0.0, 1e-6), (300.0, None, None, 0)):
            with self.assertRaises(ValueError):
                PlanckBlackbodyEngine.integrate_planck_radiance(*arguments)

    def test_figures_are_complete(self):
        vis = PlanckVisualizer()
        for svg in (vis.render_blackbody_curves_svg(), vis.render_energy_quantization_svg()):
            self.assertEqual(texts_outside(svg), [])
            self.assertEqual(markers_missing(svg), [])
            self.assertNotIn('"auto"', ElementTree.fromstring(svg).get("height", ""))

if __name__ == "__main__":
    unittest.main()
