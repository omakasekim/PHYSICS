import argparse
import os
import shutil
import subprocess
import tempfile
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Optional
from .book import PlanckBookGenerator
from .blackbody import PlanckBlackbodyEngine

class BookHTTPHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        html_content = PlanckBookGenerator().generate_html().encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(html_content)))
        self.end_headers()
        self.wfile.write(html_content)

    def log_message(self, format, *args):
        pass

def _find_chrome() -> Optional[str]:
    """Path of an installed Chrome or Chromium, or None."""
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
    ]
    return next((path for path in candidates if path and os.path.exists(path)), None)

def _print_pdf(chrome: str, content: str, out_file: str) -> bool:
    """Print the HTML to a PDF with headless Chrome; False if Chrome could not do it."""
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tmp:
        tmp.write(content)
    try:
        subprocess.run(
            [
                chrome,
                "--headless",
                "--disable-gpu",
                "--run-all-compositor-stages-before-draw",
                f"--print-to-pdf={os.path.abspath(out_file)}",
                tmp.name,
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120,
        )
        return os.path.exists(out_file)
    except (OSError, subprocess.SubprocessError):
        return False
    finally:
        os.remove(tmp.name)

def _export_output(content: str, out_file: str, label: str = "book"):
    """Write the book as HTML, or as PDF when the file name ends in .pdf and Chrome is there."""
    if out_file.lower().endswith(".pdf"):
        chrome = _find_chrome()
        if chrome and _print_pdf(chrome, content, out_file):
            print(f"[OK] Exported interactive {label} to PDF: {out_file} ({os.path.getsize(out_file):,} bytes)")
            return
        reason = "Chrome could not print the PDF" if chrome else "Chrome or Chromium not found"
        out_file = out_file[:-4] + ".html"
        print(f"[INFO] {reason}; exporting HTML instead.")

    with open(out_file, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"[OK] Exported interactive {label} to {out_file} ({os.path.getsize(out_file):,} bytes)")

def cmd_serve(args):
    server = HTTPServer(("127.0.0.1", args.port), BookHTTPHandler)
    print(f"[OK] Serving Planck Interactive Edition on http://localhost:{args.port} (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[OK] Server stopped.")
    finally:
        server.server_close()

def cmd_export(args):
    _export_output(PlanckBookGenerator().generate_html(), args.output, label="Planck Blackbody Radiation")

def cmd_radiance(args):
    b_planck = PlanckBlackbodyEngine.planck_spectral_radiance(args.wavelength, args.temp)
    b_rj = PlanckBlackbodyEngine.rayleigh_jeans_radiance(args.wavelength, args.temp)
    print(f"Blackbody Spectral Radiance at T = {args.temp:.1f} K, λ = {args.wavelength * 1e9:.1f} nm:")
    print(f"  Planck Quantum Radiance:     {b_planck:.4e} W / (m^3 * sr)")
    print(f"  Rayleigh-Jeans Classical:    {b_rj:.4e} W / (m^3 * sr)")
    ratio = (b_rj / b_planck) if b_planck > 0 else float("inf")
    print(f"  Classical Overprediction:    {ratio:.3f}x")

def cmd_wien(args):
    peak_lambda = PlanckBlackbodyEngine.wien_peak_wavelength(args.temp)
    j_star = PlanckBlackbodyEngine.stefan_boltzmann_exitance(args.temp)
    print(f"Thermal Radiation Properties at T = {args.temp:.1f} K:")
    print(f"  Wien Peak Wavelength λ_max:  {peak_lambda * 1e9:.2f} nm")
    print(f"  Stefan-Boltzmann Exitance:   {j_star:.4e} W / m^2")

def main():
    parser = argparse.ArgumentParser(prog="planck", description="Max Planck: Blackbody Radiation & Quantum Suite")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # serve
    p_serve = subparsers.add_parser("serve", help="Serve the interactive readable book locally")
    p_serve.add_argument("--port", type=int, default=8000, help="Port to bind server (default: 8000)")
    p_serve.set_defaults(func=cmd_serve)

    # export
    p_export = subparsers.add_parser("export", help="Export book to standalone HTML or PDF")
    p_export.add_argument("-o", "--output", "--out", default="Planck_Blackbody_Radiation.html", help="Output file path (.html or .pdf)")
    p_export.set_defaults(func=cmd_export)

    # radiance
    p_radiance = subparsers.add_parser("radiance", help="Calculate Planck spectral radiance")
    p_radiance.add_argument("--temp", type=float, default=5778.0, help="Cavity temperature in Kelvin (default: Sun 5778 K)")
    p_radiance.add_argument("--wavelength", type=float, default=500.0e-9, help="Wavelength in meters (default: 500 nm)")
    p_radiance.set_defaults(func=cmd_radiance)

    # wien
    p_wien = subparsers.add_parser("wien", help="Calculate Wien displacement law peak and Stefan-Boltzmann exitance")
    p_wien.add_argument("--temp", type=float, default=5778.0, help="Cavity temperature in Kelvin (default: Sun 5778 K)")
    p_wien.set_defaults(func=cmd_wien)

    args = parser.parse_args()
    try:
        args.func(args)
    except (OSError, OverflowError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: error: {error}\n")

if __name__ == "__main__":
    main()
