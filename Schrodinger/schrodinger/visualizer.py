import math
from typing import List
from .wave_mechanics import PotentialWellSolver

class SchrodingerVisualizer:
    """Renders vector diagrams of quantum wavefunctions and probability distributions in SVG."""
    def __init__(self, width: int = 650, height: int = 400):
        self.width = width
        self.height = height

    def render_potential_well_svg(self) -> str:
        """
        Renders the infinite square potential well with stationary wavefunctions
        psi_1(x), psi_2(x), psi_3(x) offset at their corresponding energy levels E_n.
        """
        x_left = 110.0
        x_right = 530.0
        well_width = x_right - x_left
        y_bottom = 350.0

        svg = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" width="100%" height="{self.height}">',
            '<rect width="100%" height="100%" fill="#ffffff" rx="8" stroke="#e2e8f0" stroke-width="1"/>',
            '<text x="20" y="30" font-family="sans-serif" font-weight="bold" font-size="15" fill="#0f172a">Infinite Square Well: Stationary Wavefunctions ψ&#8345;(x)</text>',
            '<text x="20" y="50" font-family="sans-serif" font-size="12" fill="#64748b">Quantized energies E_n ∝ n&#178; with boundary conditions ψ(0) = ψ(L) = 0</text>',
            # Infinite potential barriers (shaded hatching)
            f'<rect x="20" y="70" width="{x_left - 20}" height="{y_bottom - 70}" fill="#f1f5f9" stroke="#94a3b8" stroke-dasharray="4,4"/>',
            f'<text x="35" y="210" font-family="sans-serif" font-weight="bold" font-size="14" fill="#64748b">V = ∞</text>',
            f'<rect x="{x_right}" y="70" width="{self.width - 20 - x_right}" height="{y_bottom - 70}" fill="#f1f5f9" stroke="#94a3b8" stroke-dasharray="4,4"/>',
            f'<text x="{x_right + 25}" y="210" font-family="sans-serif" font-weight="bold" font-size="14" fill="#64748b">V = ∞</text>',
            # Well boundary lines
            f'<line x1="{x_left}" y1="70" x2="{x_left}" y2="{y_bottom}" stroke="#0f172a" stroke-width="3"/>',
            f'<line x1="{x_right}" y1="70" x2="{x_right}" y2="{y_bottom}" stroke="#0f172a" stroke-width="3"/>',
            f'<line x1="{x_left}" y1="{y_bottom}" x2="{x_right}" y2="{y_bottom}" stroke="#0f172a" stroke-width="3"/>',
            f'<text x="{x_left - 5}" y="{y_bottom + 20}" font-family="serif" font-weight="bold" font-size="13">x = 0</text>',
            f'<text x="{x_right - 5}" y="{y_bottom + 20}" font-family="serif" font-weight="bold" font-size="13">x = L</text>',
        ]

        # Wavefunction levels: n=1, n=2, n=3, with heights in proportion to E_n = n^2 E_1
        e1_height = 27.0
        levels = [
            (1, y_bottom - 1 * e1_height, "#2563eb", 22.0),
            (2, y_bottom - 4 * e1_height, "#16a34a", 22.0),
            (3, y_bottom - 9 * e1_height, "#dc2626", 22.0),
        ]

        steps = 50
        for n, base_y, color, amplitude in levels:
            # Baseline dashed line
            svg.append(f'<line x1="{x_left}" y1="{base_y}" x2="{x_right}" y2="{base_y}" stroke="#cbd5e1" stroke-width="1.2" stroke-dasharray="3,3"/>')
            svg.append(f'<text x="{x_right + 10}" y="{base_y + 4}" font-family="sans-serif" font-weight="bold" font-size="12" fill="{color}">n = {n}: {n*n} E&#8321;</text>')

            pts = []
            for s in range(steps + 1):
                frac = s / steps
                x = x_left + frac * well_width
                psi = math.sin(n * math.pi * frac) * amplitude
                y = base_y - psi
                pts.append(f"{x:.1f},{y:.1f}")

            svg.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="2.2"/>')

        svg.append('</svg>')
        return "\n".join(svg)

    def render_harmonic_oscillator_svg(self) -> str:
        """Renders the parabolic potential V(x) = 1/2 m omega^2 x^2 with ground and first excited states."""
        cx = 325.0
        cy_base = 340.0
        # Drawn to scale in the natural units of the oscillator:
        # length a = sqrt(hbar / (m omega)), energy hbar omega
        length_px = 78.0
        energy_px = 90.0
        amplitude_px = 38.0

        def curve(function, reach, color, base_y):
            points = []
            for step in range(121):
                xi = reach * (step / 60.0 - 1.0)
                points.append(f"{cx + xi * length_px:.1f},{base_y - function(xi):.1f}")
            line = " ".join(points)
            return f'<polyline points="{line}" fill="none" stroke="{color}" stroke-width="2.3"/>'

        svg = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" width="100%" height="{self.height}">',
            '<rect width="100%" height="100%" fill="#ffffff" rx="8" stroke="#e2e8f0" stroke-width="1"/>',
            '<text x="20" y="30" font-family="sans-serif" font-weight="bold" font-size="15" fill="#0f172a">Quantum Harmonic Oscillator: Parabolic Potential &amp; States</text>',
            '<text x="20" y="50" font-family="sans-serif" font-size="12" fill="#64748b">V(x) = ½ m ω&#178; x&#178; with non-zero vacuum zero-point energy E&#8320; = ½ &#8463;ω</text>',
        ]

        # V(x) = 1/2 m omega^2 x^2 = 1/2 xi^2 in units of hbar omega, with xi = x / a
        svg.append(curve(lambda xi: 0.5 * xi**2 * energy_px, 2.35, "#475569", cy_base))

        # Ground state exp(-xi^2 / 2) and first excited state sqrt(2) xi exp(-xi^2 / 2),
        # each on the line of its energy (n + 1/2) hbar omega
        states = [
            (0.5, "#2563eb", "E&#8320; = ½ &#8463;ω", lambda xi: math.exp(-0.5 * xi**2)),
            (1.5, "#dc2626", "E&#8321; = 3/2 &#8463;ω", lambda xi: math.sqrt(2.0) * xi * math.exp(-0.5 * xi**2)),
        ]
        for energy, color, label, psi in states:
            level_y = cy_base - energy * energy_px
            svg.append(f'<line x1="{cx - 240}" y1="{level_y}" x2="{cx + 240}" y2="{level_y}" stroke="#cbd5e1" stroke-width="1.2" stroke-dasharray="3,3"/>')
            svg.append(f'<text x="{cx + 248}" y="{level_y + 4}" font-family="sans-serif" font-weight="bold" font-size="12" fill="{color}">{label}</text>')
            svg.append(curve(lambda xi: amplitude_px * psi(xi), 3.0, color, level_y))

        svg.append('</svg>')
        return "\n".join(svg)
