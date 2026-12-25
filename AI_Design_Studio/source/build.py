"""Junta template.html e os wireframes de wireframes.py em ../index.html.

Uso: python3 source/build.py
"""
from pathlib import Path

from wireframes import P

here = Path(__file__).parent
html = (here / "template.html").read_text(encoding="utf-8")
for name, svg in P.items():
    slot = "{{" + name + "}}"
    if slot not in html:
        raise SystemExit(f"Falta {slot} em template.html")
    html = html.replace(slot, svg)
(here.parent / "index.html").write_text(html, encoding="utf-8")
print("index.html atualizado")
