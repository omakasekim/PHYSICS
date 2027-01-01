import re
import unittest
from xml.etree import ElementTree
from dirac.relativistic_qm import (
    E_REST_ELECTRON_EV,
    Matrix4x4,
    get_dirac_gamma_matrices,
    RelativisticDiracEngine,
)
from dirac.visualizer import DiracVisualizer
from dirac.book import DiracBookGenerator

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


class TestDiracRelativisticQM(unittest.TestCase):
    def test_gamma_matrix_traces(self):
        gammas = get_dirac_gamma_matrices()
        self.assertEqual(len(gammas), 4)
        for idx, g in enumerate(gammas):
            self.assertAlmostEqual(g.trace(), 0.0 + 0.0j, msg=f"gamma^{idx} trace must be 0")

    def test_clifford_anticommutation(self):
        results = RelativisticDiracEngine.verify_clifford_algebra()
        self.assertEqual(len(results), 16)
        for mu, nu, ok in results:
            self.assertTrue(ok, msg=f"Clifford relation failed for mu={mu}, nu={nu}")

    def test_relativistic_dispersion(self):
        # At p=0, E = +/- mc^2 = +/- 511 keV
        ep0, em0 = RelativisticDiracEngine.dispersion_energy(0.0)
        self.assertAlmostEqual(ep0, E_REST_ELECTRON_EV, places=2)
        self.assertAlmostEqual(em0, -E_REST_ELECTRON_EV, places=2)

        # At p=300 keV, E = sqrt(300^2 + 511^2) ~ 592.5 keV
        ep, em = RelativisticDiracEngine.dispersion_energy(300000.0)
        self.assertGreater(ep, 590000.0)
        self.assertLess(ep, 595000.0)
        self.assertEqual(ep, -em)

    def test_svg_rendering(self):
        vis = DiracVisualizer()
        svg_sea = vis.render_dirac_sea_svg()
        svg_gamma = vis.render_gamma_matrices_svg()
        self.assertIn("<svg", svg_sea)
        self.assertIn("Dirac Sea", svg_sea)
        self.assertIn("<svg", svg_gamma)
        self.assertIn("Gamma Matrices", svg_gamma)

    def test_book_generation(self):
        gen = DiracBookGenerator()
        html_doc = gen.generate_html()
        self.assertIn("<!DOCTYPE html>", html_doc)
        self.assertIn("Paul Dirac", html_doc)
        self.assertIn("katex", html_doc)

    def test_hamiltonian_has_the_energies_of_the_dispersion_relation(self):
        # H = alpha . p + beta m with alpha^i = gamma^0 gamma^i; H^2 = E^2 and tr H = 0
        gammas = get_dirac_gamma_matrices()
        momentum, mass = (120000.0, -340000.0, 77000.0), E_REST_ELECTRON_EV
        hamiltonian = gammas[0].scale(mass)
        for p, gamma in zip(momentum, gammas[1:]):
            hamiltonian = hamiltonian + (gammas[0] * gamma).scale(p)
        energy, _ = RelativisticDiracEngine.dispersion_energy(sum(p * p for p in momentum) ** 0.5)
        square = (hamiltonian * hamiltonian).scale(1.0 / energy**2)
        self.assertTrue(square.is_close(Matrix4x4.identity()))
        self.assertAlmostEqual(abs(hamiltonian.trace()) / energy, 0.0)

    def test_gamma_figure_names_the_pauli_matrices(self):
        root = ElementTree.fromstring(DiracVisualizer().render_gamma_matrices_svg())
        labels = ["".join(e.itertext()) for e in root.iter() if e.tag.endswith("}text")]
        for power, axis in (("¹", "x"), ("²", "y"), ("³", "z")):
            self.assertIn(f"γ{power} = [[0, σ{axis}], [-σ{axis}, 0]]", labels)

    def test_figures_are_complete(self):
        vis = DiracVisualizer()
        for svg in (vis.render_dirac_sea_svg(), vis.render_gamma_matrices_svg()):
            self.assertEqual(texts_outside(svg), [])
            self.assertEqual(markers_missing(svg), [])
            self.assertNotIn('"auto"', ElementTree.fromstring(svg).get("height", ""))

if __name__ == "__main__":
    unittest.main()
