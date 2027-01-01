import argparse
import os
import shutil
import subprocess
import tempfile
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Optional
from .book import FeynmanBookGenerator
from .path_integral import HBAR, M_ELECTRON, PathIntegralEngine

class BookHTTPHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        html_content = FeynmanBookGenerator().generate_html().encode("utf-8")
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
    print(f"[OK] Serving Feynman Interactive Edition on http://localhost:{args.port} (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[OK] Server stopped.")
    finally:
        server.server_close()

def cmd_export(args):
    _export_output(FeynmanBookGenerator().generate_html(), args.output, label="Feynman Path Integrals")

def cmd_action(args):
    action = PathIntegralEngine.classical_action_free_particle(args.mass, args.xa, args.xb, args.time)
    print("Classical Action Evaluation:")
    print(f"  Mass:       {args.mass:.6e} kg")
    print(f"  Interval:   [{args.xa:.3e}, {args.xb:.3e}] m")
    print(f"  Duration:   {args.time:.3e} s")
    print(f"  Action S:   {action:.6e} J*s")
    print(f"  S / hbar:   {action / HBAR:.4f} rad")

def cmd_propagate(args):
    k_val = PathIntegralEngine.free_particle_propagator_analytical(args.mass, args.xa, args.xb, args.time)
    print("Free Particle Propagator K(x_b, T; x_a, 0):")
    print(f"  Complex Amplitude: {k_val:.4e}")
    print(f"  Modulus |K|:       {abs(k_val):.4e}")

def main():
    parser = argparse.ArgumentParser(prog="feynman", description="Richard Feynman: Path Integrals & Quantum Action Suite")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # serve
    p_serve = subparsers.add_parser("serve", help="Serve the interactive readable book locally")
    p_serve.add_argument("--port", type=int, default=8000, help="Port to bind server (default: 8000)")
    p_serve.set_defaults(func=cmd_serve)

    # export
    p_export = subparsers.add_parser("export", help="Export book to standalone HTML or PDF")
    p_export.add_argument("-o", "--output", "--out", default="Feynman_Path_Integrals.html", help="Output file path (.html or .pdf)")
    p_export.set_defaults(func=cmd_export)

    # action, propagate
    for name, func, text in (
        ("action", cmd_action, "Calculate classical action for a free particle"),
        ("propagate", cmd_propagate, "Calculate analytical free propagator"),
    ):
        p_particle = subparsers.add_parser(name, help=text)
        p_particle.add_argument("--mass", type=float, default=M_ELECTRON, help="Mass in kg")
        p_particle.add_argument("--xa", type=float, default=0.0, help="Start position in meters")
        p_particle.add_argument("--xb", type=float, default=1.0e-9, help="End position in meters")
        p_particle.add_argument("--time", type=float, default=1.0e-15, help="Time duration in seconds")
        p_particle.set_defaults(func=func)

    args = parser.parse_args()
    try:
        args.func(args)
    except (OSError, OverflowError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: error: {error}\n")

if __name__ == "__main__":
    main()
