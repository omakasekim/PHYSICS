import argparse
import os
import shutil
import subprocess
import tempfile
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Optional
from .book import BoltzmannBookGenerator
from .statistical_mechanics import BoltzmannStatisticalEngine, M_N2

class BookHTTPHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        html_content = BoltzmannBookGenerator().generate_html().encode("utf-8")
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
    print(f"[OK] Serving Boltzmann Interactive Edition on http://localhost:{args.port} (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[OK] Server stopped.")
    finally:
        server.server_close()

def cmd_export(args):
    _export_output(BoltzmannBookGenerator().generate_html(), args.output, label="Boltzmann Statistical Mechanics")

def cmd_speeds(args):
    speeds = BoltzmannStatisticalEngine.characteristic_speeds(args.temp, args.mass)
    e_kin = BoltzmannStatisticalEngine.mean_kinetic_energy(args.temp)
    print(f"Maxwell-Boltzmann Molecular Speeds at T = {args.temp:.1f} K:")
    print(f"  Molecular Mass:          {args.mass:.4e} kg")
    print(f"  Most Probable Speed v_p: {speeds['v_probable']:.2f} m/s")
    print(f"  Mean Speed <v>:          {speeds['v_mean']:.2f} m/s")
    print(f"  Root-Mean-Square v_rms:  {speeds['v_rms']:.2f} m/s")
    print(f"  Mean Kinetic Energy:     {e_kin:.4e} J ({(e_kin / 1.602176634e-19) * 1000:.2f} meV)")

def cmd_entropy(args):
    s_val = BoltzmannStatisticalEngine.entropy(args.omega)
    print("Boltzmann Entropy Evaluation:")
    print(f"  Microstates Omega: {args.omega:.4e}")
    print(f"  Entropy S:         {s_val:.6e} J / K")

def main():
    parser = argparse.ArgumentParser(prog="boltzmann", description="Ludwig Boltzmann: Statistical Mechanics Suite")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # serve
    p_serve = subparsers.add_parser("serve", help="Serve the interactive readable book locally")
    p_serve.add_argument("--port", type=int, default=8000, help="Port to bind server (default: 8000)")
    p_serve.set_defaults(func=cmd_serve)

    # export
    p_export = subparsers.add_parser("export", help="Export book to standalone HTML or PDF")
    p_export.add_argument("-o", "--output", "--out", default="Boltzmann_Statistical_Mechanics.html", help="Output file path (.html or .pdf)")
    p_export.set_defaults(func=cmd_export)

    # speeds
    p_speeds = subparsers.add_parser("speeds", help="Calculate characteristic speeds (vp, v_mean, v_rms)")
    p_speeds.add_argument("--temp", type=float, default=300.0, help="Temperature in Kelvin (default: 300 K)")
    p_speeds.add_argument("--mass", type=float, default=M_N2, help="Molecular mass in kg (default: N2 mass)")
    p_speeds.set_defaults(func=cmd_speeds)

    # entropy
    p_entropy = subparsers.add_parser("entropy", help="Calculate Boltzmann entropy S = k_B * ln(Omega)")
    p_entropy.add_argument("--omega", type=float, default=1.0e20, help="Microstates multiplicity Omega (at least 1)")
    p_entropy.set_defaults(func=cmd_entropy)

    args = parser.parse_args()
    try:
        args.func(args)
    except (OSError, OverflowError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: error: {error}\n")

if __name__ == "__main__":
    main()
