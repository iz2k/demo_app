"""GUI (CustomTkinter) de las demos de concurrencia/IPC.

Layout:
  - barra superior fina: combo de ejemplo
  - cuerpo en 2 columnas:
      · izquierda: CÓDIGO (a toda altura) con selector C++/Python
      · derecha:   DESCRIPCIÓN (con el diagrama embebido) arriba + CONSOLA abajo
"""
from __future__ import annotations

import os
import queue
import threading
import tkinter as tk
from tkinter import filedialog, messagebox

import customtkinter as ctk

try:
    import catalog
    import export
    import runner
except ImportError:  # ejecutado como paquete
    from app import catalog, export, runner  # type: ignore

# --- paleta tipo One Dark para código y salida ---
BG_CODE = "#1e2127"
FG_CODE = "#abb2bf"
COL = {
    "kw": "#c678dd", "fn": "#61afef", "cls": "#e5c07b", "com": "#7f848e",
    "str": "#98c379", "num": "#d19a66", "op": "#56b6c2", "bi": "#56b6c2",
    "pre": "#e06c75",
}
OUT_ERR = "#e06c75"
OUT_SYS = "#7f9cc0"
DESC_BG = "#23262e"


def mono_font(size: int = 12) -> tuple:
    fam = {"darwin": "Menlo", "windows": "Consolas"}.get(runner.platform_tag(), "TkFixedFont")
    return (fam, size)


# ------------------------- resaltado de sintaxis -------------------------
def _pyg_tag(tok) -> str:
    from pygments.token import (Comment, Keyword, Name, Number, Operator,
                                String, Token)
    t = tok
    while t is not Token:
        if t in (Comment,):
            return "com"
        if t in (Keyword,):
            return "kw"
        if t in (String,):
            return "str"
        if t in (Number,):
            return "num"
        if t in (Operator,):
            return "op"
        if t in (Name.Function,):
            return "fn"
        if t in (Name.Class,):
            return "cls"
        if t in (Name.Builtin, Name.Builtin.Pseudo):
            return "bi"
        if t in (Comment.Preproc,):
            return "pre"
        t = t.parent
    return ""


def highlight_into(text: tk.Text, code: str, lang: str) -> None:
    from pygments import lex
    from pygments.lexers import CppLexer, PythonLexer
    text.configure(state="normal")
    text.delete("1.0", "end")
    for name, col in COL.items():
        text.tag_config(name, foreground=col)
    lexer = CppLexer() if lang == "cpp" else PythonLexer()
    for tok, val in lex(code, lexer):
        tag = _pyg_tag(tok)
        text.insert("end", val, (tag,) if tag else ())
    text.configure(state="disabled")


# ------------------------- render markdown sencillo -------------------------
def render_markdown(text: tk.Text, md: str) -> None:
    base = mono_font(13)[0]
    text.tag_config("h1", font=(base, 17, "bold"), foreground="#d7dae0", spacing3=6)
    text.tag_config("h2", font=(base, 14, "bold"), foreground="#c8ccd4", spacing1=6, spacing3=3)
    text.tag_config("bold", font=(base, 12, "bold"))
    text.tag_config("quote", foreground="#8a98a6", lmargin1=14, lmargin2=14)
    text.tag_config("bullet", lmargin1=14, lmargin2=28)
    for raw in md.splitlines():
        line = raw.rstrip()
        if line.startswith("# "):
            _insert_inline(text, line[2:], "h1"); text.insert("end", "\n")
        elif line.startswith("## "):
            _insert_inline(text, line[3:], "h2"); text.insert("end", "\n")
        elif line.startswith("> "):
            _insert_inline(text, line[2:], "quote"); text.insert("end", "\n")
        elif line.startswith("- "):
            text.insert("end", "•  ", "bullet")
            _insert_inline(text, line[2:], "bullet"); text.insert("end", "\n")
        else:
            _insert_inline(text, line, None); text.insert("end", "\n")


def _insert_inline(text: tk.Text, s: str, base_tag) -> None:
    parts = s.split("**")
    for i, part in enumerate(parts):
        tags = []
        if base_tag:
            tags.append(base_tag)
        if i % 2 == 1:
            tags.append("bold")
        text.insert("end", part, tuple(tags))


# ------------------------- app -------------------------
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        self.title("Demos de concurrencia e IPC — Arquitectura de Computadores")
        self.geometry("1280x840")
        self.minsize(980, 660)

        self.examples = catalog.load_examples()
        self.by_label = {e.label: e for e in self.examples}
        self.current = self.examples[0] if self.examples else None
        self.lang = "cpp"
        self.q: queue.Queue = queue.Queue()
        self.stop_event = threading.Event()
        self.worker: threading.Thread | None = None
        self._diag_photo = None
        self._desc_w = 0

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)

        self._build_topbar()
        self._build_body()

        if self.current:
            self._load_example(self.current.label)
        self.after(40, self._poll)

    # ---- barra superior: combo ----
    def _build_topbar(self):
        bar = ctk.CTkFrame(self, corner_radius=0)
        bar.grid(row=0, column=0, sticky="ew", pady=(0, 2))
        bar.grid_columnconfigure(2, weight=1)
        ctk.CTkLabel(bar, text="Ejemplo:", font=ctk.CTkFont(size=14, weight="bold")
                     ).grid(row=0, column=0, padx=(12, 6), pady=10)
        self.combo = ctk.CTkOptionMenu(
            bar, width=440, values=[e.label for e in self.examples],
            command=self._load_example)
        self.combo.grid(row=0, column=1, padx=4, pady=10)
        self.topic_lbl = ctk.CTkLabel(bar, text="", text_color="#8a98a6")
        self.topic_lbl.grid(row=0, column=2, padx=12, sticky="e")

    # ---- cuerpo: 2 columnas ----
    def _build_body(self):
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.grid(row=1, column=0, sticky="nsew", padx=6, pady=(2, 6))
        body.grid_rowconfigure(0, weight=1)
        body.grid_columnconfigure(0, weight=1)   # código
        body.grid_columnconfigure(1, weight=1)   # desc + consola

        self._build_code_column(body)
        self._build_right_column(body)

    def _build_code_column(self, parent):
        col = ctk.CTkFrame(parent, fg_color="transparent")
        col.grid(row=0, column=0, sticky="nsew", padx=(0, 3))
        col.grid_columnconfigure(0, weight=1)
        col.grid_rowconfigure(0, weight=2)    # código  (2/3)
        col.grid_rowconfigure(1, weight=1)    # consola (1/3)
        self._left_col = col
        col.bind("<Configure>", self._on_left_resize)

        # --- código (con selector C++/Python) ---
        cframe = ctk.CTkFrame(col, height=1)
        cframe.grid(row=0, column=0, sticky="nsew", pady=(0, 3))
        cframe.grid_rowconfigure(1, weight=1); cframe.grid_columnconfigure(0, weight=1)
        head = ctk.CTkFrame(cframe, fg_color="transparent")
        head.grid(row=0, column=0, sticky="ew", padx=8, pady=(6, 2))
        ctk.CTkLabel(head, text="Código", font=ctk.CTkFont(weight="bold")
                     ).pack(side="left", padx=(2, 10))
        self.lang_combo = ctk.CTkSegmentedButton(
            head, values=["C++", "Python"], command=self._on_lang)
        self.lang_combo.set("C++")
        self.lang_combo.pack(side="left")
        self.dl_btn = ctk.CTkButton(head, text="⬇  Guardar código", width=150,
                                    fg_color="#2A9D8F", hover_color="#23867a",
                                    command=self._download_code)
        self.dl_btn.pack(side="right", padx=(0, 2))

        codef = ctk.CTkFrame(cframe, height=1)
        codef.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))
        codef.grid_rowconfigure(0, weight=1); codef.grid_columnconfigure(0, weight=1)
        self.code = tk.Text(codef, wrap="none", relief="flat", padx=10, pady=8,
                            bg=BG_CODE, fg=FG_CODE, insertbackground=FG_CODE,
                            font=mono_font(12), highlightthickness=0, borderwidth=0,
                            width=1, height=1)
        self.code.grid(row=0, column=0, sticky="nsew")
        sb = ctk.CTkScrollbar(codef, command=self.code.yview)
        sb.grid(row=0, column=1, sticky="ns"); self.code.configure(yscrollcommand=sb.set)
        sbx = ctk.CTkScrollbar(codef, orientation="horizontal", command=self.code.xview)
        sbx.grid(row=1, column=0, sticky="ew"); self.code.configure(xscrollcommand=sbx.set)

        # --- consola (debajo del código) ---
        konframe = ctk.CTkFrame(col, height=1)
        konframe.grid(row=1, column=0, sticky="nsew", pady=(3, 0))
        konframe.grid_rowconfigure(1, weight=1); konframe.grid_columnconfigure(0, weight=1)
        chead = ctk.CTkFrame(konframe, fg_color="transparent")
        chead.grid(row=0, column=0, sticky="ew", padx=8, pady=(6, 2))
        ctk.CTkLabel(chead, text="Consola", font=ctk.CTkFont(weight="bold")
                     ).pack(side="left", padx=(2, 10))
        self.run_btn = ctk.CTkButton(chead, text="▶  Ejecutar", width=120, command=self._run)
        self.run_btn.pack(side="left")
        self.stop_btn = ctk.CTkButton(chead, text="■ Detener", width=90,
                                      fg_color="#6b202a", hover_color="#8a2a36",
                                      command=self._stop, state="disabled")
        self.stop_btn.pack(side="left", padx=6)

        oframe = ctk.CTkFrame(konframe, height=1)
        oframe.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))
        oframe.grid_rowconfigure(0, weight=1); oframe.grid_columnconfigure(0, weight=1)
        self.out = tk.Text(oframe, wrap="word", relief="flat", padx=10, pady=8,
                           bg=BG_CODE, fg=FG_CODE, font=mono_font(12),
                           highlightthickness=0, borderwidth=0, state="disabled",
                           width=1, height=1)
        self.out.grid(row=0, column=0, sticky="nsew")
        self.out.tag_config("err", foreground=OUT_ERR)
        self.out.tag_config("sys", foreground=OUT_SYS)
        osb = ctk.CTkScrollbar(oframe, command=self.out.yview)
        osb.grid(row=0, column=1, sticky="ns"); self.out.configure(yscrollcommand=osb.set)

    def _build_right_column(self, parent):
        col = ctk.CTkFrame(parent)
        col.grid(row=0, column=1, sticky="nsew", padx=(3, 0))
        col.grid_rowconfigure(1, weight=1); col.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(col, text="Descripción", font=ctk.CTkFont(weight="bold")
                     ).grid(row=0, column=0, sticky="w", padx=10, pady=(6, 2))
        self.desc = tk.Text(col, wrap="word", relief="flat", padx=12, pady=8,
                            bg=DESC_BG, fg="#c8ccd4", font=(mono_font(13)[0], 13),
                            highlightthickness=0, borderwidth=0, width=1, height=1)
        self.desc.grid(row=1, column=0, sticky="nsew", padx=(2, 0), pady=(0, 6))
        dsb = ctk.CTkScrollbar(col, command=self.desc.yview)
        dsb.grid(row=1, column=1, sticky="ns"); self.desc.configure(yscrollcommand=dsb.set)
        self.desc.bind("<Configure>", self._on_desc_configure)

    # ---- carga ----
    def _load_example(self, label: str):
        self.current = self.by_label[label]
        self.topic_lbl.configure(text=self.current.topic)
        self._desc_w = 0                 # fuerza re-render del diagrama
        self._render_desc()
        self._load_code()
        self._clear_output()

    def _on_left_resize(self, evt):
        # reparte la columna izquierda en 2/3 código · 1/3 consola, de forma exacta
        h = evt.height
        if h < 60:
            return
        self._left_col.grid_rowconfigure(0, minsize=int(h * 2 / 3))
        self._left_col.grid_rowconfigure(1, minsize=int(h * 1 / 3))

    def _on_lang(self, value: str):
        self.lang = "cpp" if value == "C++" else "py"
        self._load_code()

    def _download_code(self):
        if not self.current:
            return
        default = export.default_filename(self.current, self.lang)
        ext = ".cpp" if self.lang == "cpp" else ".py"
        ftype = ("Código C++", "*.cpp") if self.lang == "cpp" else ("Código Python", "*.py")
        downloads = os.path.join(os.path.expanduser("~"), "Downloads")
        initialdir = downloads if os.path.isdir(downloads) else os.path.expanduser("~")
        path = filedialog.asksaveasfilename(
            title="Guardar código del ejemplo",
            defaultextension=ext, initialfile=default, initialdir=initialdir,
            filetypes=[ftype])
        if not path:
            return
        try:
            text = export.annotated_source(self.current, self.lang, os.path.basename(path))
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            messagebox.showinfo("Guardado", f"Código guardado en:\n{path}")
        except Exception as e:  # noqa: BLE001
            messagebox.showerror("Error al guardar", str(e))

    def _load_code(self):
        if not self.current:
            return
        code = self.current.code.get(self.lang, "") or "// (sin código)"
        highlight_into(self.code, code, self.lang)

    def _on_desc_configure(self, evt):
        # re-renderiza (re-escala el diagrama) solo si cambió el ancho notablemente
        if abs(evt.width - self._desc_w) > 30:
            self._desc_w = evt.width
            self._render_desc()

    def _render_desc(self):
        t = self.desc
        t.configure(state="normal")
        t.delete("1.0", "end")
        self._embed_diagram(t)
        if self.current:
            render_markdown(t, self.current.desc_md)
        t.configure(state="disabled")

    def _embed_diagram(self, t: tk.Text):
        self._diag_photo = None
        cur = self.current
        if not cur or not cur.diagram or cur.diagram.suffix != ".png":
            return
        avail = self.desc.winfo_width() - 30
        w = min(max(240, avail), 820) if avail > 1 else 480
        try:
            from PIL import Image, ImageTk
            img = Image.open(cur.diagram)
            ratio = img.height / img.width
            img = img.resize((w, int(w * ratio)))
            self._diag_photo = ImageTk.PhotoImage(img)
            t.tag_config("diag", justify="center", spacing1=4, spacing3=8)
            t.insert("end", "\n", ("diag",))
            t.image_create("end", image=self._diag_photo)
            t.insert("end", "\n\n", ("diag",))
        except Exception as e:  # noqa: BLE001
            t.insert("end", f"(diagrama: {e})\n\n")

    # ---- ejecución ----
    def _run(self):
        if self.worker and self.worker.is_alive():
            return
        self._clear_output()
        self.stop_event.clear()
        self.run_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        ex, lang = self.current, self.lang

        def work():
            runner.run(ex.id, lang, lambda s, txt: self.q.put((s, txt)),
                       timeout_s=ex.timeout_s, expect_hang=ex.expect_hang,
                       stop_event=self.stop_event)
            self.q.put(("__done__", ""))

        self.worker = threading.Thread(target=work, daemon=True)
        self.worker.start()

    def _stop(self):
        self.stop_event.set()

    def _poll(self):
        try:
            while True:
                stream, txt = self.q.get_nowait()
                if stream == "__done__":
                    self.run_btn.configure(state="normal")
                    self.stop_btn.configure(state="disabled")
                else:
                    self._append(stream, txt)
        except queue.Empty:
            pass
        self.after(40, self._poll)

    def _append(self, stream: str, txt: str):
        self.out.configure(state="normal")
        tag = stream if stream in ("err", "sys") else None
        self.out.insert("end", txt + "\n", (tag,) if tag else ())
        self.out.see("end")
        self.out.configure(state="disabled")

    def _clear_output(self):
        self.out.configure(state="normal")
        self.out.delete("1.0", "end")
        self.out.configure(state="disabled")


def launch():
    App().mainloop()


if __name__ == "__main__":
    launch()
