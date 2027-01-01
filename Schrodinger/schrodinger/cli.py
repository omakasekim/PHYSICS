import argparse
import os
import shutil
import subprocess
import tempfile
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Optional
from .book import SchrodingerBookGenerator
from .wave_mechanics import HBAR, M_ELECTRON, PotentialWellSolver, HarmonicOscillatorWavefunctions

class BookHTTPHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        generator = SchrodingerBookGenerator()
        html_content = generator.generate_html().encode("utf-8")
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
    print("=== Erwin Schrödinger: Wave Mechanics Interactive Server ===")
    print(f"Listening on http://localhost:{args.port}/")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        print("\nServer shut down.")

def cmd_export(args):
    gen = SchrodingerBookGenerator()
    content = gen.generate_html()
    _export_output(content, args.output, label="Schrodinger Wave Mechanics")

def cmd_spectrum(args):
    solver = PotentialWellSolver(length=args.length * 1.0e-9)
    print(f"=== Infinite Square Well Spectrum (L = {args.length:.2f} nm, Electron Mass) ===")
    print(f"{'State n':<10} {'Energy (Joules)':<22} {'Energy (eV)':<12} {'Ratio E_n / E_1'}")
    print("-" * 60)
    e1 = solver.energy_eigenvalue(1)
    for n in range(1, args.states + 1):
        en = solver.energy_eigenvalue(n)
        ev = en / 1.602176634e-19
        ratio = en / e1
        print(f"n = {n:<6} {en:<22.6e} {ev:<12.3f} {ratio:.1f}")

def main():
    parser = argparse.ArgumentParser(
        prog="schrodinger",
        description="Erwin Schrödinger: Wave Mechanics & Quantized Energy Spectrum Suite",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_serve = subparsers.add_parser("serve", help="Launch interactive web reader")
    p_serve.add_argument("--port", type=int, default=8080, help="Port to bind (default: 8080)")
    p_serve.set_defaults(func=cmd_serve)

    p_exp = subparsers.add_parser("export", help="Export readable HTML or publication PDF")
    p_exp.add_argument("-o", "--output", "--out", default="schrodinger_wave_mechanics.html", help="Target output file (.html or .pdf)")
    p_exp.set_defaults(func=cmd_export)

    p_spec = subparsers.add_parser("well-spectrum", help="Calculate square potential well energy eigenvalues")
    p_spec.add_argument("--length", type=float, default=1.0, help="Well width in nanometers (default: 1.0 nm)")
    p_spec.add_argument("--states", type=int, default=5, help="Number of quantum states to compute (default: 5)")
    p_spec.set_defaults(func=cmd_spectrum)

    args = parser.parse_args()
    try:
        args.func(args)
    except (OSError, OverflowError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: error: {error}\n")

if __name__ == "__main__":
    main()
