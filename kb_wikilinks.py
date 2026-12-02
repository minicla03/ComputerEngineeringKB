"""Estensione Python-Markdown: wikilink stile Foam/Obsidian per Zensical.

Sintassi supportate:
    [[Nota]]                 -> link alla nota Nota.md (cercata in tutta docs/)
    [[Nota|testo]]           -> link con testo personalizzato
    [[Nota#Sezione]]         -> link a un titolo della nota
    [[#Sezione]]             -> link a un titolo della pagina corrente
    [[Cartella]]             -> link a Cartella/index.md o Cartella/README.md

Il nome si confronta ignorando maiuscole, spazi/underscore/trattini ed estensione.
Se più note hanno lo stesso nome, vince quella più vicina alla pagina corrente.
I link non risolti restano testo, con classe CSS "wikilink-missing", e vengono
segnalati in console durante la build.

Il link generato è un normale link relativo a un file .md, quindi Zensical lo
converte poi nell'URL della pagina come qualsiasi altro link.
"""

from __future__ import annotations

import logging
import os
import posixpath
import re
import time
import xml.etree.ElementTree as etree

from markdown import Extension
from markdown.extensions.toc import slugify
from markdown.inlinepatterns import InlineProcessor

log = logging.getLogger("kb_wikilinks")

WIKILINK_RE = r"\[\[([^\[\]|#\n]*)(?:#([^\[\]|\n]+))?(?:\|([^\[\]\n]+))?\]\]"
INDEX_NAMES = ("index.md", "README.md")
PREFIX_RE = re.compile(r"^\d+(?:[._\-]\d+)*[._\-]")
FALLBACK = "\0"

_cache: dict = {"time": 0.0, "root": None, "index": {}}


def _key(name: str) -> str:
    name = name.strip()
    if name.lower().endswith(".md"):
        name = name[:-3]
    name = name.replace("\\", "/").rstrip("/").split("/")[-1]
    return re.sub(r"[\s_\-]+", "_", name).lower()


def _docs_dir() -> str:
    try:
        from zensical.config import get_config

        cfg = get_config()
        docs = cfg.get("docs_dir", "docs")
        if not os.path.isabs(docs) and cfg.get("config_file_path"):
            docs = os.path.join(os.path.dirname(cfg["config_file_path"]), docs)
        return os.path.abspath(docs)
    except Exception:  # noqa: BLE001 - fuori da Zensical
        return os.path.abspath("docs")


def _build_index(root: str) -> dict[str, list[str]]:
    """Mappa nome normalizzato -> percorsi relativi a docs/ (stile POSIX)."""
    index: dict[str, list[str]] = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not d.startswith(".")]
        rel_dir = os.path.relpath(dirpath, root).replace(os.sep, "/")
        rel_dir = "" if rel_dir == "." else rel_dir
        for fn in filenames:
            if fn.lower().endswith(".md"):
                rel = posixpath.join(rel_dir, fn) if rel_dir else fn
                index.setdefault(_key(fn), []).append(rel)
        # una cartella punta al suo index.md / README.md, altrimenti alla sua
        # unica nota *MOC*.md
        if rel_dir:
            entry = next((n for n in INDEX_NAMES if n in filenames), None)
            if entry is None:
                mocs = [f for f in filenames if f.lower().endswith(".md") and "moc" in f.lower()]
                entry = mocs[0] if len(mocs) == 1 else None
            if entry:
                index.setdefault(_key(rel_dir), []).append(posixpath.join(rel_dir, entry))
    # seconda scelta: nome senza prefisso numerico ("0_Graph_Analytics_MOC" -> "graph_analytics_moc")
    for key, paths in list(index.items()):
        short = PREFIX_RE.sub("", key)
        if short and short != key and short not in index:
            index.setdefault(FALLBACK + short, []).extend(paths)
    return index


def _get_index() -> dict[str, list[str]]:
    root = _docs_dir()
    now = time.monotonic()
    # ricalcola ogni pochi secondi, così `zensical serve` vede le note nuove
    if _cache["root"] != root or now - _cache["time"] > 3:
        _cache.update(time=now, root=root, index=_build_index(root))
    return _cache["index"]


def _current_page() -> str | None:
    """Percorso (relativo a docs/) della pagina in rendering."""
    try:
        from zensical.compat.autorefs import get_autorefs_plugin

        page = get_autorefs_plugin().current_page
        return str(page.path).replace("\\", "/") if page else None
    except Exception:  # noqa: BLE001
        return None


def _closest(candidates: list[str], page: str | None) -> str:
    if len(candidates) == 1 or not page:
        return sorted(candidates)[0]
    page_parts = posixpath.dirname(page).split("/")

    def shared(c: str) -> tuple[int, int]:
        parts = posixpath.dirname(c).split("/")
        n = 0
        for a, b in zip(parts, page_parts):
            if a != b:
                break
            n += 1
        return (-n, len(parts))

    return sorted(candidates, key=lambda c: (shared(c), c))[0]


def resolve(target: str, page: str | None, index: dict[str, list[str]]) -> str | None:
    """Percorso (relativo a docs/) della nota a cui punta [[target]], o None."""
    key = _key(target)
    candidates = index.get(key) or index.get(FALLBACK + PREFIX_RE.sub("", key))
    return _closest(candidates, page) if candidates else None


class WikiLinkProcessor(InlineProcessor):
    def handleMatch(self, m, data):  # noqa: N802
        target, heading, label = (g.strip() if g else "" for g in m.groups())
        page = _current_page()
        anchor = "#" + slugify(heading, "-") if heading else ""
        text = label or (f"{target} › {heading}" if target and heading else target or heading)

        if not target:  # [[#Sezione]] nella stessa pagina
            el = etree.Element("a", {"href": anchor, "class": "wikilink"})
            el.text = text
            return el, m.start(0), m.end(0)

        dest = resolve(target, page, _get_index())
        if dest is None:
            log.warning("wikilink non risolto: [[%s]] in %s", target, page or "?")
            el = etree.Element("span", {"class": "wikilink-missing", "title": "Nota non trovata"})
            el.text = text
            return el, m.start(0), m.end(0)

        if page:
            href = posixpath.relpath(dest, posixpath.dirname(page) or ".")
        else:
            href = dest
        el = etree.Element("a", {"href": href + anchor, "class": "wikilink"})
        el.text = text
        return el, m.start(0), m.end(0)


class WikiLinkExtension(Extension):
    def extendMarkdown(self, md):  # noqa: N802
        # priorità > link standard (160), così [[..]] non viene letto come [..]
        md.inlinePatterns.register(WikiLinkProcessor(WIKILINK_RE, md), "kb_wikilink", 175)


def makeExtension(**kwargs):  # noqa: N802
    return WikiLinkExtension(**kwargs)
