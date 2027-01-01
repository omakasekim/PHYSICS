import re
import unittest
from xml.etree import ElementTree
from maxwell.electrodynamics import EPSILON_0, MU_0, C_EXACT, ElectrodynamicsEngine, MAXWELL_EQUATIONS
from maxwell.visualizer import MaxwellVisualizer
from maxwell.book import MaxwellBookGenerator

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


class TestMaxwellElectrodynamics(unittest.TestCase):
    def test_wave_speed_accuracy(self):
        c_calc = ElectrodynamicsEngine.calculate_wave_speed(EPSILON_0, MU_0)
        self.assertAlmostEqual(c_calc, C_EXACT, places=-2) # within 100 m/s

    def test_poynting_vector(self):
        flux = ElectrodynamicsEngine.poynting_vector_magnitude(e_amplitude=1.0)
        self.assertGreater(flux, 0.001)
        self.assertLess(flux, 0.002)

    def test_plane_wave_sampling(self):
        samples = ElectrodynamicsEngine.sample_plane_wave(wavelength=1.0, e0=2.0, num_points=20)
        self.assertEqual(len(samples), 21)
        # Verify first point
        z, ex, by, sz = samples[0]
        self.assertAlmostEqual(z, 0.0)
        self.assertAlmostEqual(ex, 2.0)
        self.assertGreater(sz, 0.0)

    def test_maxwell_equations_metadata(self):
        self.assertEqual(len(MAXWELL_EQUATIONS), 4)
        names = [eq.name for eq in MAXWELL_EQUATIONS]
        self.assertTrue(any("Gauss" in n for n in names))
        self.assertTrue(any("Faraday" in n for n in names))
        self.assertTrue(any("Ampère" in n or "Ampere" in n for n in names))

    def test_svg_generation(self):
        vis = MaxwellVisualizer()
        svg_wave = vis.render_em_wave_svg()
        svg_disp = vis.render_displacement_current_svg()
        self.assertIn("<svg", svg_wave)
        self.assertIn("Electric Field", svg_wave)
        self.assertIn("<svg", svg_disp)
        self.assertIn("Displacement Current", svg_disp)

    def test_book_generation(self):
        gen = MaxwellBookGenerator()
        html_doc = gen.generate_html()
        self.assertIn("<!DOCTYPE html>", html_doc)
        self.assertIn("James Clerk Maxwell", html_doc)
        self.assertIn("katex", html_doc)

    def test_plane_wave_solves_the_field_equations(self):
        # Faraday: dE_x/dz = -dB_y/dt, by central differences
        wavelength, e0, points = 2.0, 3.0, 400
        dt = 1e-4 * wavelength / C_EXACT
        now, later, before = (
            ElectrodynamicsEngine.sample_plane_wave(wavelength, e0, points, t) for t in (0.0, dt, -dt)
        )
        for i in range(1, points):
            dz = now[i + 1][0] - now[i - 1][0]
            de_dz = (now[i + 1][1] - now[i - 1][1]) / dz
            db_dt = (later[i][2] - before[i][2]) / (2.0 * dt)
            self.assertAlmostEqual(de_dz, -db_dt, places=3)
        # The mean of S_z over a wavelength is the time average of the energy flux
        mean = sum(sample[3] for sample in now[:-1]) / points
        self.assertAlmostEqual(mean / ElectrodynamicsEngine.poynting_vector_magnitude(e0), 1.0, places=8)

    def test_plane_wave_needs_a_wavelength_and_points(self):
        for arguments in ({"wavelength": 0.0}, {"num_points": 0}):
            with self.assertRaises(ValueError):
                ElectrodynamicsEngine.sample_plane_wave(**arguments)

    def test_wave_figure_shows_the_energy_flux(self):
        svg = MaxwellVisualizer().render_em_wave_svg()
        arrows = [e for e in ElementTree.fromstring(svg).iter() if e.tag.endswith("line") and e.get("stroke") == "#16a34a"]
        self.assertEqual(len(arrows), 1)
        self.assertEqual(arrows[0].get("y1"), arrows[0].get("y2"))

    def test_figures_are_complete(self):
        vis = MaxwellVisualizer()
        for svg in (vis.render_em_wave_svg(), vis.render_displacement_current_svg()):
            self.assertEqual(texts_outside(svg), [])
            self.assertEqual(markers_missing(svg), [])
            self.assertNotIn('"auto"', ElementTree.fromstring(svg).get("height", ""))

if __name__ == "__main__":
    unittest.main()
