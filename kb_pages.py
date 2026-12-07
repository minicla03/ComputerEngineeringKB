"""Estensione Python-Markdown: arricchisce le pagine del sito della KB.

In ogni nota (tranne la home):
  * sotto il primo titolo: stato (seed/growing/evergreen), tempo di lettura,
    data dell'ultima modifica (da git);
  * in fondo: "Citata in", cioè le note che la collegano (backlink).

Nella home (o in qualsiasi pagina) sostituisce i segnaposto:
  <!-- kb:stats -->    numero di note, aree e collegamenti
  <!-- kb:recent -->   elenco delle note modificate di recente
  <!-- kb:areas -->    un box per ogni sotto-area della cartella della pagina (MOC)
                       con le prime note; `description:` nel front matter del
                       MOC della sotto-area diventa la descrizione del box

Lo stato si legge da `status:` nel front matter oppure da una riga "> Stato: #seed".
"""

from __future__ import annotations

import datetime as dt
import os
import posixpath
import re
import subprocess
import xml.etree.ElementTree as etree

from markdown import Extension
from markdown.preprocessors import Preprocessor
from markdown.treeprocessors import Treeprocessor

import kb_wikilinks as wl

MONTHS = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"]
STATUS = {
    "seed": ("🌱", "Seed"),
    "growing": ("🌿", "Growing"),
    "evergreen": ("🌳", "Evergreen"),
    "active": ("⚡", "Active"),
}
FRONT_RE = re.compile(r"\A---\s*\n(.*?)\n(?:---|\.\.\.)\s*\n", re.S)
LINK_MD_RE = re.compile(r"\]\(\s*<?([^)\s>]+\.md)(?:#[^)\s>]*)?>?\s*\)")
FENCE_RE = re.compile(r"^\s*(```|~~~).*?^\s*\1", re.S | re.M)

_state: dict = {"sig": None}


# --------------------------------------------------------------------------- dati


def _signature(root: str) -> tuple:
    n, latest = 0, 0.0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not d.startswith(".")]
        for f in filenames:
            if f.endswith(".md"):
                n += 1
                latest = max(latest, os.path.getmtime(os.path.join(dirpath, f)))
    return (root, n, latest)


def _read(path: str) -> str:
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def _git_dates(root: str) -> dict[str, str]:
    """Data (YYYY-MM-DD) dell'ultimo commit per ogni file, relativa a docs/."""
    dates: dict[str, str] = {}
    try:
        out = subprocess.run(
            ["git", "log", "--format=%x00%cs", "--name-only", "--", "."],
            cwd=root, capture_output=True, text=True, encoding="utf-8", check=True,
        ).stdout
    except Exception:  # noqa: BLE001 - niente git: si usa la data del file
        return dates
    top = subprocess.run(["git", "rev-parse", "--show-prefix"], cwd=root,
                         capture_output=True, text=True).stdout.strip()
    date = None
    for line in out.splitlines():
        if line.startswith("\0"):
            date = line[1:]
        elif line and date:
            rel = line[len(top):] if top and line.startswith(top) else line
            dates.setdefault(rel, date)
    return dates


def _title(path: str) -> str:
    try:
        import kb_site

        from pathlib import Path

        return kb_site.note_title(Path(path))
    except Exception:  # noqa: BLE001
        return os.path.splitext(os.path.basename(path))[0].replace("_", " ")


def _data() -> dict:
    root = wl._docs_dir()
    sig = _signature(root)
    if _state["sig"] == sig:
        return _state
    index = wl._build_index(root)
    try:
        import kb_site

        private = kb_site.private_dirs()
        is_private = kb_site.is_private
    except Exception:  # noqa: BLE001
        private, is_private = [], (lambda rel, p: False)
    notes: dict[str, str] = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not d.startswith(".")]
        for f in filenames:
            if f.endswith(".md"):
                full = os.path.join(dirpath, f)
                rel = os.path.relpath(full, root).replace(os.sep, "/")
                if not is_private(rel, private):  # come sul sito pubblicato
                    notes[rel] = full

    backlinks: dict[str, set[str]] = {}
    n_links = 0
    for rel, full in notes.items():
        text = FENCE_RE.sub("", _read(full))
        targets = set()
        for m in re.finditer(wl.WIKILINK_RE, text):
            if m.group(1) and m.group(1).strip():
                dest = wl.resolve(m.group(1).strip(), rel, index)
                if dest:
                    targets.add(dest)
        for link in LINK_MD_RE.findall(text):
            if "://" not in link:
                dest = posixpath.normpath(posixpath.join(posixpath.dirname(rel), link.replace("%20", " ")))
                if dest in notes:
                    targets.add(dest)
        targets.discard(rel)
        n_links += len(targets)
        for dest in targets:
            backlinks.setdefault(dest, set()).add(rel)

    dates = _git_dates(root)
    for rel, full in notes.items():
        if rel not in dates:  # file nuovi non ancora committati
            dates[rel] = dt.date.fromtimestamp(os.path.getmtime(full)).isoformat()

    _state.update(sig=sig, root=root, notes=notes, backlinks=backlinks,
                  dates=dates, n_links=n_links, titles={})
    return _state


def _note_title(state: dict, rel: str) -> str:
    if rel not in state["titles"]:
        state["titles"][rel] = _title(state["notes"][rel])
    return state["titles"][rel]


def _fmt_date(iso: str) -> str:
    try:
        d = dt.date.fromisoformat(iso)
        return f"{d.day} {MONTHS[d.month - 1]} {d.year}"
    except ValueError:
        return iso


def _is_moc(rel: str) -> bool:
    name = posixpath.basename(rel).lower()
    return "moc" in name or name in ("index.md", "readme.md")


def _status(text: str) -> str | None:
    fm = FRONT_RE.match(text)
    if fm:
        m = re.search(r"^status:\s*['\"]?(\w+)", fm.group(1), re.M)
        if m:
            return m.group(1).lower()
    m = re.search(r"^>\s*Stato:\s*#(\w+)", text, re.M | re.I)
    return m.group(1).lower() if m else None


def _reading_minutes(text: str) -> int:
    text = FENCE_RE.sub("", FRONT_RE.sub("", text))
    text = re.sub(r"\$\$.*?\$\$", "", text, flags=re.S)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)|<[^>]+>", "", text)
    return max(1, round(len(re.findall(r"\w+", text)) / 200))


# --------------------------------------------------------------------------- formule $$...$$

# prefisso di una riga: rientro, citazioni ">" e marcatore di elenco
LINE_PREFIX_RE = re.compile(r"^(\s*(?:>\s?)*)((?:[-*+]|\d+[.)])\s+)?")


def _mask_code(line: str) -> str:
    """Stessa riga con il contenuto del codice inline sostituito (posizioni invariate)."""
    return re.sub(r"(`+)(.+?)\1", lambda m: m.group(1) + "\x00" * len(m.group(2)) + m.group(1), line)


class DisplayMathPreprocessor(Preprocessor):
    """Mette ogni $$...$$ su righe proprie, separate da righe vuote.

    Arithmatex riconosce le formule a blocco solo come paragrafo a sé: scritte
    attaccate al testo ("definita come:$$ x $$ dove") restano testo grezzo.
    Il rientro della riga (admonition, elenchi, citazioni) viene mantenuto.
    """

    def run(self, lines):
        out: list[str] = []
        i = 0
        while i < len(lines):
            line = lines[i]
            masked = _mask_code(line)
            start = masked.find("$$")
            if start < 0 or (start > 0 and masked[start - 1] == "\\"):
                out.append(line)
                i += 1
                continue

            # cerca la chiusura $$ (stessa riga o righe successive)
            end_line, end_col = None, None
            j, from_col = i, start + 2
            while j < len(lines) and j - i < 200:
                pos = _mask_code(lines[j]).find("$$", from_col)
                if pos >= 0:
                    end_line, end_col = j, pos
                    break
                if j > i and not lines[j].strip() and j + 1 < len(lines) and not lines[j + 1].strip():
                    break  # due righe vuote: formula non chiusa
                j, from_col = j + 1, 0
            if end_line is None:
                out.append(line)
                i += 1
                continue

            m = LINE_PREFIX_RE.match(line)
            lead, marker = m.group(1), m.group(2) or ""
            if ">" not in lead:
                # Python-Markdown ragiona a multipli di 4 spazi: 1-3 spazi in più
                # non sono né contenuto di elenco né blocco, e la formula resta testo
                lead = " " * (len(lead.expandtabs(4)) // 4 * 4)
            # rientro del contenuto: negli elenchi Python-Markdown vuole 4 spazi
            indent = lead + ("    " if marker else "")
            blank = lead.rstrip() if ">" in lead else ""  # riga "vuota" (dentro una citazione: ">")
            before = line[:start]
            text_before = before[len(lead) + len(marker):] if before.startswith(lead + marker) else before
            if end_line == i:
                body = [line[start + 2:end_col]]
            else:
                body = [line[start + 2:]] + lines[i + 1:end_line] + [lines[end_line][:end_col]]
            after = lines[end_line][end_col + 2:]
            content = [b.strip() for b in body if b.strip()]

            if text_before.strip():
                # testo prima della formula: resta un paragrafo, poi riga vuota
                out += [before.rstrip(), blank]
                first = indent
            elif marker:
                # la formula apre un elemento di elenco: il marcatore resta sulla prima riga
                first = lead + marker
            else:
                if out and out[-1].strip():
                    out.append(blank)
                first = indent
            out.append(first + "$$")
            out += [indent + c for c in content]
            out.append(indent + "$$")
            out.append(blank)
            if after.strip() and "$$" in _mask_code(after):
                lines[end_line] = indent + after.lstrip()  # altra formula sulla stessa riga
                i = end_line
                continue
            if after.strip():
                out.append(indent + after.lstrip())
                nxt = lines[end_line + 1] if end_line + 1 < len(lines) else ""
                if nxt.strip() and LINE_PREFIX_RE.match(nxt).group(2):
                    out.append(blank)  # separa dal prossimo elemento di elenco
            i = end_line + 1
        return out


# --------------------------------------------------------------------------- segnaposto


class PlaceholderPreprocessor(Preprocessor):
    def run(self, lines):
        if not any("<!-- kb:" in l for l in lines):
            return lines
        state = _data()
        page = wl._current_page() or "index.md"
        out = []
        for line in lines:
            if "<!-- kb:stats -->" in line:
                notes = [r for r in state["notes"] if not _is_moc(r)]
                areas = {r.split("/")[0] for r in notes if "/" in r and r[0].isdigit()}
                line = line.replace(
                    "<!-- kb:stats -->",
                    f'<span>📝 {len(notes)} note</span><span>🗂️ {len(areas)} aree</span>'
                    f'<span>🔗 {state["n_links"]} collegamenti</span>',
                )
            if "<!-- kb:areas -->" in line:
                out += _area_cards(state, page)
                continue
            if "<!-- kb:recent -->" in line:
                recent = sorted(
                    (r for r in state["notes"] if not _is_moc(r) and "/" in r),
                    key=lambda r: (state["dates"].get(r, ""), os.path.getmtime(state["notes"][r])),
                    reverse=True,
                )[:6]
                for r in recent:
                    href = posixpath.relpath(r, posixpath.dirname(page) or ".")
                    area = re.sub(r"^\d+[._\-]", "", r.split("/")[0]).replace("_", " ")
                    out.append(
                        f"- [{_note_title(state, r)}](<{href}>)"
                        f" <small>{area} · {_fmt_date(state['dates'][r])}</small>"
                    )
                continue
            out.append(line)
        return out


AREA_NOTES = 4  # note elencate in ogni box
EMOJI_RE = re.compile(r"^([^\w\s\[\(]+)\s*")
GENERIC_ICONS = {"🗺️", "🗺"}  # l'icona "mappa" dei MOC: uguale per tutti, non distingue
# Icona del box per sotto-area (nome cartella senza prefisso, minuscolo).
# Si può sovrascrivere con `icon:` nel front matter del MOC della sotto-area.
AREA_ICONS = {
    "algorithms": "🧮", "data_structures": "🌳", "reti": "🌐", "sicurezza": "🔒",
    "java": "☕", "python": "🐍",
    "android": "📱", "building_tools": "🔨", "spring": "🍃",
    "devops": "♾️", "mlops": "⚙️", "software_design": "📐", "versioning": "🔀",
    "agentic_ai": "🤖", "computer_vision": "👁️", "deep_learning": "🧠",
    "graph_analytics": "🕸️", "machine_learning": "📊",
}


def _natural(name: str) -> tuple:
    m = re.match(r"^(\d+(?:[._\-]\d+)*)[._\-\s]+", name)
    nums = tuple(int(n) for n in re.split(r"[._\-]", m.group(1))) if m else (float("inf"),)
    return (nums, name.lower())


def _front_field(path: str, field: str) -> str:
    fm = FRONT_RE.match(_read(path))
    m = re.search(rf"^{field}:\s*['\"]?(.+?)['\"]?\s*$", fm.group(1), re.M) if fm else None
    return m.group(1) if m else ""


def _area_cards(state: dict, page: str) -> list[str]:
    """Box `grid cards` per le sotto-cartelle (e le note sciolte) della cartella di `page`."""
    folder = posixpath.dirname(page)
    prefix = folder + "/" if folder else ""
    here = posixpath.dirname(page) or "."

    def href(rel: str) -> str:
        return "<" + posixpath.relpath(rel, here) + ">"

    groups: dict[str, list[str]] = {}
    loose: list[str] = []
    for rel in state["notes"]:
        if not rel.startswith(prefix) or rel == page:
            continue
        rest = rel[len(prefix):]
        if "/" in rest:
            groups.setdefault(rest.split("/")[0], []).append(rel)
        elif not _is_moc(rel):
            loose.append(rel)

    def by_path(rel: str) -> tuple:
        return tuple(_natural(p) for p in rel.split("/"))

    cards = []
    for sub in sorted(groups, key=_natural):
        rels = sorted(groups[sub], key=by_path)
        mocs = [r for r in rels if _is_moc(r) and posixpath.dirname(r) == prefix + sub]
        notes = [r for r in rels if not _is_moc(r)]
        moc = mocs[0] if mocs else None
        title = _note_title(state, moc) if moc else re.sub(r"^\d+[._\-]", "", sub).replace("_", " ")
        title = re.sub(r"\s*\(?\bMOC\b\)?\s*$", "", title).strip() or sub
        m = EMOJI_RE.match(title)
        title_icon, title = (m.group(1).strip(), title[m.end():]) if m else ("", title)
        icon = (
            (_front_field(state["notes"][moc], "icon") if moc else "")
            or AREA_ICONS.get(re.sub(r"^\d+[._\-]", "", sub).lower())
            or (title_icon if title_icon not in GENERIC_ICONS else "")
            or "📂"
        )
        card = [f"-   ### {icon} {title}", "", "    ---", ""]
        desc = _front_field(state["notes"][moc], "description") if moc else ""
        if desc:
            card += [f"    {desc}", ""]
        for r in notes[:AREA_NOTES]:
            card.append(f"    - [{_note_title(state, r)}]({href(r)})")
        if notes:
            card.append("")
        n = len(notes)
        if moc and not n:
            card.append(f"    *Note in arrivo* · [Apri l'area →]({href(moc)})")
        elif moc:
            card.append(f"    [Apri l'area · {n} {'nota' if n == 1 else 'note'} →]({href(moc)})")
        elif n > AREA_NOTES:
            card.append(f"    *…e altre {n - AREA_NOTES} note*")
        cards.append(card)

    if loose:
        loose.sort(key=by_path)
        card = ["-   ### 📝 Note", "", "    ---", ""]
        card += [f"    - [{_note_title(state, r)}]({href(r)})" for r in loose]
        cards.append(card)

    if not cards:
        return ["*Ancora nessuna nota in quest'area.*"]
    out = ['<div class="grid cards" markdown>', ""]
    for card in cards:
        out += card + [""]
    return out + ["</div>", ""]


# --------------------------------------------------------------------------- meta + backlink


class PageTreeprocessor(Treeprocessor):
    def run(self, root):
        page = wl._current_page()
        if not page or page in ("index.md", "README.md"):
            return
        state = _data()
        full = state["notes"].get(page)
        if not full:
            return
        text = _read(full)

        # --- metadati sotto il primo h1
        meta = etree.Element("div", {"class": "kb-meta"})
        status = _status(text)
        if status in STATUS:
            icon, label = STATUS[status]
            s = etree.SubElement(meta, "span", {"class": f"kb-status kb-status--{status}"})
            s.text = f"{icon} {label}"
        r = etree.SubElement(meta, "span")
        r.text = f"⏱️ {_reading_minutes(text)} min di lettura"
        if page in state["dates"]:
            d = etree.SubElement(meta, "span")
            d.text = f"🕒 Aggiornata il {_fmt_date(state['dates'][page])}"
        children = list(root)
        h1 = next((i for i, el in enumerate(children) if el.tag == "h1"), None)
        root.insert(h1 + 1 if h1 is not None else 0, meta)

        # --- backlink in fondo
        sources = sorted(state["backlinks"].get(page, ()), key=lambda r: _note_title(state, r).lower())
        if not sources:
            return
        box = etree.SubElement(root, "div", {"class": "kb-backlinks"})
        title = etree.SubElement(box, "p", {"class": "kb-backlinks__title"})
        title.text = f"🔗 Citata in {len(sources)} {'nota' if len(sources) == 1 else 'note'}"
        ul = etree.SubElement(box, "ul")
        for src in sources:
            li = etree.SubElement(ul, "li")
            a = etree.SubElement(li, "a", {"href": posixpath.relpath(src, posixpath.dirname(page) or ".")})
            a.text = _note_title(state, src)


class KBPagesExtension(Extension):
    def extendMarkdown(self, md):  # noqa: N802
        # prima di html_block (20), così i segnaposto non vengono "congelati" come HTML
        md.preprocessors.register(PlaceholderPreprocessor(md), "kb_placeholders", 25)
        # dopo i blocchi di codice (superfences, 25): le formule nel codice non si toccano
        md.preprocessors.register(DisplayMathPreprocessor(md), "kb_display_math", 24)
        # dopo inline (20), prima di toc (5) e della risoluzione dei link .md (0)
        md.treeprocessors.register(PageTreeprocessor(md), "kb_page", 10)


def makeExtension(**kwargs):  # noqa: N802
    return KBPagesExtension(**kwargs)
