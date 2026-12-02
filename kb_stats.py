"""Aggiorna la tabella delle statistiche nel README (tra i marcatori STATS)."""

import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"
README = ROOT / "README.md"
START, END = "<!-- STATS:START -->", "<!-- STATS:END -->"


def count_notes(folder: Path) -> int:
    """Note .md nella cartella e nelle sottocartelle, MOC esclusi."""
    return sum(
        1
        for _, _, files in os.walk(folder)
        for f in files
        if f.endswith(".md") and "moc" not in f.lower()
    )


def update_readme_stats() -> None:
    categories = sorted(d for d in DOCS.iterdir() if d.is_dir() and d.name[0].isdigit())

    rows = ["| Categoria | Note | Stato |", "| :--- | ---: | :---: |"]
    total = 0
    for cat in categories:
        n = count_notes(cat)
        total += n
        progress = "🟢" if n > 10 else "🟡" if n > 0 else "⚪"
        rows.append(f"| {cat.name.replace('_', ' ')} | {n} | {progress} |")
    rows.append(f"| **TOTALE** | **{total}** | 🚀 |")
    table = "\n".join(rows)

    content = README.read_text(encoding="utf-8")
    block = f"{START}\n{table}\n{END}"
    if START in content and END in content:
        content = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: block, content, flags=re.S)
    else:
        content = content.rstrip() + "\n\n" + block + "\n"
    README.write_text(content, encoding="utf-8")
    print(f"📊 Statistiche aggiornate: {total} note totali.")


if __name__ == "__main__":
    update_readme_stats()
