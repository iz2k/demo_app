"""Descubre y carga los ejemplos desde examples/<id>/ (meta.json, desc.md, código)."""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from pathlib import Path


def project_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)  # type: ignore[attr-defined]
    return Path(__file__).resolve().parent.parent


@dataclass
class Example:
    id: str
    title: str
    topic: str
    order: int
    timeout_s: float
    expect_hang: bool
    folder: Path
    desc_md: str = ""
    code: dict = field(default_factory=dict)   # {"cpp": str, "py": str}
    diagram: Path | None = None

    @property
    def label(self) -> str:
        return self.title


def _read(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8")
    except FileNotFoundError:
        return ""


def load_examples() -> list[Example]:
    base = project_root() / "examples"
    out: list[Example] = []
    for meta_path in sorted(base.glob("*/meta.json")):
        folder = meta_path.parent
        m = json.loads(meta_path.read_text(encoding="utf-8"))
        diagram = None
        for cand in ("diagram.png", "diagram.svg"):   # PNG es el asset de runtime
            if (folder / cand).exists():
                diagram = folder / cand
                break
        out.append(Example(
            id=m["id"],
            title=m.get("title", m["id"]),
            topic=m.get("topic", ""),
            order=m.get("order", 999),
            timeout_s=float(m.get("timeout_s", 20)),
            expect_hang=bool(m.get("expect_hang", False)),
            folder=folder,
            desc_md=_read(folder / "desc.md"),
            code={"cpp": _read(folder / "main.cpp"), "py": _read(folder / "main.py")},
            diagram=diagram,
        ))
    out.sort(key=lambda e: e.order)
    return out
