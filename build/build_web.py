"""Genera web/index.html (autocontenido): versión WEB de la app de escritorio.

Misma vista (código C++/Python · descripción+diagrama · consola). Al ejecutar,
muestra la SALIDA REAL del programa, capturada AQUÍ ejecutando cada ejemplo
(no es una simulación animada). Sube solo web/index.html al ADI.
"""
from __future__ import annotations

import html
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
EX = ROOT / "examples"


def plat() -> str:
    if sys.platform.startswith("win"): return "windows"
    if sys.platform == "darwin": return "darwin"
    return "linux"


def md_to_html(md: str) -> str:
    out, in_ul = [], False
    def inline(s):
        s = html.escape(s)
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
        s = re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)
        return s
    for raw in md.splitlines():
        line = raw.rstrip()
        if not line:
            if in_ul: out.append("</ul>"); in_ul = False
            continue
        if line.startswith("# "):
            if in_ul: out.append("</ul>"); in_ul = False
            out.append(f"<h1>{inline(line[2:])}</h1>")
        elif line.startswith("## "):
            if in_ul: out.append("</ul>"); in_ul = False
            out.append(f"<h2>{inline(line[3:])}</h2>")
        elif line.startswith("> "):
            if in_ul: out.append("</ul>"); in_ul = False
            out.append(f"<blockquote>{inline(line[2:])}</blockquote>")
        elif line.startswith("- "):
            if not in_ul: out.append("<ul>"); in_ul = True
            out.append(f"<li>{inline(line[2:])}</li>")
        else:
            if in_ul: out.append("</ul>"); in_ul = False
            out.append(f"<p>{inline(line)}</p>")
    if in_ul: out.append("</ul>")
    return "\n".join(out)


def capture(cmd, timeout):
    """Ejecuta y devuelve (lineas_stdout, timed_out)."""
    env = {**os.environ, "PYTHONUNBUFFERED": "1"}
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                           cwd=str(ROOT), env=env)
        return r.stdout.splitlines(), False
    except subprocess.TimeoutExpired as e:
        so = e.stdout.decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        return so.splitlines(), True
    except Exception as e:  # noqa: BLE001
        return [f"(no se pudo ejecutar: {e})"], False


def real_output(folder, m):
    eid = m["id"]
    hang = bool(m.get("expect_hang", False))
    tmo = 6 if hang else 20
    suffix = ".exe" if plat() == "windows" else ""
    binp = ROOT / "bin" / plat() / (eid + suffix)
    out = {"cpp": [], "py": []}
    if binp.exists():
        out["cpp"], _ = capture([str(binp)], tmo)
    pyf = folder / "main.py"
    if pyf.exists():
        out["py"], _ = capture([sys.executable, str(pyf)], tmo)
    return out


def load_examples():
    data = []
    for meta in sorted(EX.glob("*/meta.json")):
        f = meta.parent
        m = json.loads(meta.read_text(encoding="utf-8"))
        svg = (f / "diagram.svg").read_text(encoding="utf-8") if (f / "diagram.svg").exists() else ""
        print(f"  · {m['id']}: capturando salida real…")
        outs = real_output(f, m)
        data.append({
            "id": m["id"], "title": m.get("title", m["id"]), "topic": m.get("topic", ""),
            "expectHang": bool(m.get("expect_hang", False)),
            "descHtml": md_to_html((f / "desc.md").read_text(encoding="utf-8")) if (f / "desc.md").exists() else "",
            "diagramSvg": svg,
            "cpp": (f / "main.cpp").read_text(encoding="utf-8") if (f / "main.cpp").exists() else "",
            "py": (f / "main.py").read_text(encoding="utf-8") if (f / "main.py").exists() else "",
            "outCpp": outs["cpp"], "outPy": outs["py"],
        })
    data.sort(key=lambda e: e["id"])
    return data


SKELETON = """<!doctype html>
<html lang="es"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Demos de concurrencia e IPC</title>
<style>%(css)s</style>
</head><body>
<header>
  <h1>Demos de concurrencia e IPC</h1>
  <label class="note">Ejemplo:&nbsp;</label><select id="sel"></select>
  <span class="topic" id="topic"></span>
</header>
<main>
  <div class="col left">
    <div class="card code-card">
      <div class="hd">Código
        <span class="tabs"><span class="tab on" id="tab-cpp">C++</span><span class="tab" id="tab-py">Python</span></span>
      </div>
      <div class="bd"><pre class="code mono" id="code"></pre></div>
    </div>
    <div class="card con-card">
      <div class="hd">Consola
        <span class="run-row" style="margin-left:auto">
          <button class="run" id="run">▶  Ejecutar</button>
          <button class="run stop" id="stop" style="display:none">■ Detener</button>
        </span>
      </div>
      <div class="bd"><div class="console mono" id="console"></div></div>
    </div>
  </div>
  <div class="col">
    <div class="card desc-card"><div class="hd">Descripción</div><div class="bd desc" id="desc"></div></div>
  </div>
</main>
<script>const EXAMPLES = %(data)s;</script>
<script>%(js)s</script>
</body></html>
"""


def main():
    css = (WEB / "style.css").read_text(encoding="utf-8")
    js = (WEB / "app.js").read_text(encoding="utf-8")
    print("Construyendo playground web (capturando salidas reales):")
    examples = load_examples()
    out = SKELETON % {"css": css, "js": js, "data": json.dumps(examples, ensure_ascii=False)}
    (WEB / "index.html").write_text(out, encoding="utf-8")
    print(f"\nEscrito {WEB/'index.html'} ({len(out.encode('utf-8'))/1024:.0f} KB, {len(examples)} ejemplos)")


if __name__ == "__main__":
    main()
