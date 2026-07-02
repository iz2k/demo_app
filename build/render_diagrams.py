"""Pre-renderiza examples/*/diagram.svg -> diagram.png.

Así la app solo necesita Pillow en runtime (NO cairo nativo). Se ejecuta una vez
en la máquina de desarrollo; los PNG resultantes se empaquetan con la app y sirven
para cualquier SO. Usa rsvg-convert (preferido) o cairosvg si tiene cairo nativo.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WIDTH = 1400   # alta resolución; la GUI lo reescala hacia abajo (nítido)


def render(svg: Path, png: Path) -> bool:
    rsvg = shutil.which("rsvg-convert")
    if rsvg:
        r = subprocess.run([rsvg, "-w", str(WIDTH), str(svg), "-o", str(png)],
                           capture_output=True, text=True)
        if r.returncode == 0:
            return True
        print(f"    rsvg-convert: {r.stderr.strip()}")
    try:
        import cairosvg
        cairosvg.svg2png(url=str(svg), write_to=str(png), output_width=WIDTH)
        return True
    except Exception as e:  # noqa: BLE001
        print(f"    cairosvg: {e}")
    return False


def main() -> int:
    svgs = sorted(ROOT.glob("examples/*/diagram.svg"))
    if not svgs:
        print("No hay diagramas SVG.")
        return 0
    ok = 0
    for svg in svgs:
        png = svg.with_suffix(".png")
        if render(svg, png):
            print(f"  · {svg.parent.name}/diagram.png")
            ok += 1
        else:
            print(f"  ✗ {svg.parent.name}: no se pudo renderizar")
    print(f"\n{ok}/{len(svgs)} diagramas renderizados.")
    return 0 if ok == len(svgs) else 1


if __name__ == "__main__":
    raise SystemExit(main())
