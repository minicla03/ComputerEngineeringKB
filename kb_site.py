"""Strumenti di manutenzione del sito della KB.

Uso:
    python kb_site.py nav                 rigenera il menu in zensical.toml
    python kb_site.py check [file.md ...] controlla link, immagini, wikilink, admonition
    python kb_site.py images [file.png ...]  comprime le immagini PNG
    python kb_site.py alt [file.md ...]   sostituisce "alt text" con il titolo di sezione
    python kb_site.py graph               genera docs/assets/graph.json per la mappa in home
    python kb_site.py precommit          tutto quanto sopra sui file in stage (hook git)
    python kb_site.py prune               (solo CI) elimina le cartelle private da docs/

Opzioni di `check`:  --github  annotazioni per GitHub Actions
                     --strict  esce con errore anche per i soli avvisi
"""

from __future__ import annotations

import io
import os
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / "zensical.toml"
DOCS = ROOT / "docs"
NAV_START = "# --- nav:start ---"
NAV_END = "# --- nav:end ---"
SKIP_DIRS = {"javascripts", "stylesheets", "assets", "img", "images", "__pycache__"}

PREFIX_RE = re.compile(r"^(\d+(?:[._\-]\d+)*)[._\-\s]+")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
FRONT_RE = re.compile(r"\A---\s*\n(.*?)\n(?:---|\.\.\.)\s*\n", re.S)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


# --------------------------------------------------------------------------- utilità


def load_config() -> dict:
    with open(CONFIG, "rb") as f:
        return tomllib.load(f)


def private_dirs() -> list[str]:
    return [p.strip("/") for p in load_config().get("extra", {}).get("kb_private", [])]


def is_private(rel: str, private: list[str]) -> bool:
    rel = rel.replace("\\", "/")
    return any(rel == p or rel.startswith(p + "/") for p in private)


def rel_docs(p: Path) -> str:
    return p.resolve().relative_to(DOCS.resolve()).as_posix()


def strip_code(lines: list[str]) -> list[str]:
    """Righe con i blocchi di codice e il codice inline svuotati (numeri riga invariati)."""
    out, in_fence = [], False
    for line in lines:
        if FENCE_RE.match(line):
            in_fence = not in_fence
            out.append("")
            continue
        out.append("" if in_fence else re.sub(r"`[^`\n]*`", "``", line))
    return out


def natural_key(name: str) -> tuple:
    m = PREFIX_RE.match(name)
    nums = tuple(int(n) for n in re.split(r"[._\-]", m.group(1))) if m else (float("inf"),)
    return (nums, name.lower())


def pretty(name: str) -> str:
    name = re.sub(r"\.md$", "", name, flags=re.I)
    name = PREFIX_RE.sub("", name) or name
    return re.sub(r"[_\-]+", " ", name).strip()


def note_title(path: Path) -> str:
    text = path.read_text(encoding="utf-8", errors="replace")
    fm = FRONT_RE.match(text)
    if fm:
        m = re.search(r"^title:\s*['\"]?(.+?)['\"]?\s*$", fm.group(1), re.M)
        if m:
            return m.group(1)
        text = text[fm.end():]
    for line in strip_code(text.splitlines()):
        m = re.match(r"^#\s+(.+?)\s*#*\s*$", line)
        if m:
            title = re.sub(r"[*`]", "", m.group(1)).replace("_", " ").strip()
            # titoli usati per errore come elenchi ("# 1. Aggiungere ...") o troppo lunghi
            if re.match(r"^\d+\.\s", title) or len(title) > 70:
                break
            return title
    return pretty(path.name)


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout


# --------------------------------------------------------------------------- nav


def _is_moc(name: str) -> bool:
    return "moc" in name.lower() or name in ("index.md", "README.md")


def _nav_dir(folder: Path, private: list[str]) -> list[tuple[str, object]]:
    entries = []
    items = sorted(folder.iterdir(), key=lambda p: (0 if _is_moc(p.name) else 1, natural_key(p.name)))
    for p in items:
        rel = rel_docs(p)
        if p.name.startswith(".") or is_private(rel, private):
            continue
        if p.is_dir():
            if p.name in SKIP_DIRS or p.name.endswith("_images"):
                continue
            children = _nav_dir(p, private)
            if children:
                entries.append((pretty(p.name), children))
        elif p.suffix.lower() == ".md":
            entries.append((note_title(p), rel))
    return entries


def _toml_str(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _render_nav(entries, indent=1) -> list[str]:
    pad = "  " * indent
    out = []
    for title, value in entries:
        if isinstance(value, list):
            out.append(f"{pad}{{ {_toml_str(title)} = [")
            out += _render_nav(value, indent + 1)
            out.append(f"{pad}]}},")
        else:
            out.append(f"{pad}{{ {_toml_str(title)} = {_toml_str(value)} }},")
    return out


def build_nav() -> str:
    private = private_dirs()
    entries: list = []
    if (DOCS / "index.md").exists():
        entries.append(("Home", "index.md"))
    entries += [e for e in _nav_dir(DOCS, private) if e[1] != "index.md"]
    return "\n".join(["nav = [", *_render_nav(entries), "]"])


def cmd_nav() -> bool:
    """Aggiorna il menu; ritorna True se zensical.toml è cambiato."""
    text = CONFIG.read_text(encoding="utf-8")
    start, end = text.find(NAV_START), text.find(NAV_END)
    if start < 0 or end < 0:
        sys.exit(f"Marcatori '{NAV_START}' / '{NAV_END}' non trovati in zensical.toml")
    new = text[: start + len(NAV_START)] + "\n" + build_nav() + "\n" + text[end:]
    if new != text:
        CONFIG.write_text(new, encoding="utf-8", newline="\n")
        tomllib.loads(new)  # verifica che il TOML sia valido
        print("menu aggiornato in zensical.toml")
        return True
    return False


# --------------------------------------------------------------------------- check

LINK_RE = re.compile(r"!?\[(?:[^\[\]]|\[[^\]]*\])*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
IMG_TAG_RE = re.compile(r"<img[^>]+src=[\"']([^\"']+)[\"']", re.I)
WIKI_RE = re.compile(r"\[\[([^\[\]|#\n]*)(?:#[^\[\]|\n]*)?(?:\|[^\[\]\n]*)?\]\]")
ADM_START_RE = re.compile(r"^(\s*)(!!!|\?\?\?\+?)(.*)$")
ADM_VALID_RE = re.compile(r'^ ?([\w\-]+(?: +[\w\-]+)*)(?: +"(.*?)")? *$')


def check_file(path: Path, index: dict, private: list[str]) -> list[tuple[str, int, str]]:
    import kb_wikilinks

    issues = []
    page = rel_docs(path)
    raw = path.read_text(encoding="utf-8", errors="replace").splitlines()
    lines = strip_code(raw)
    for i, line in enumerate(lines, 1):
        # link e immagini relativi
        for target in [*LINK_RE.findall(line), *IMG_TAG_RE.findall(line)]:
            if re.match(r"^[a-z][a-z0-9+.\-]*:|^#|^/", target, re.I):
                continue
            t = unquote(target.split("#")[0].split("?")[0])
            if "\\" in t:
                # su Windows il file si trova, ma sul sito (Linux, browser) il link è rotto
                issues.append(("error", i, f"usa / invece di \\ nel percorso: {target}"))
            elif t and not (path.parent / t).exists():
                issues.append(("error", i, f"file non trovato: {target}"))
        # wikilink
        for target in WIKI_RE.findall(line):
            t = target.strip()
            if not t:
                continue
            dest = kb_wikilinks.resolve(t, page, index)
            if dest is None:
                issues.append(("warning", i, f"wikilink a nota inesistente: [[{t}]]"))
            elif is_private(dest, private) and not is_private(page, private):
                issues.append(("warning", i, f"wikilink a nota privata (non pubblicata): [[{t}]]"))
        # admonition
        m = ADM_START_RE.match(line)
        if m:
            rest = m.group(3)
            v = ADM_VALID_RE.match(rest)
            if not v:
                issues.append(("warning", i, f'admonition non riconosciuta, usa: {m.group(2)} tipo "Titolo"'))
            elif " " in v.group(1).strip() and v.group(2) is None:
                issues.append(("warning", i, f'titolo admonition senza virgolette (viene ignorato): {m.group(2)} {v.group(1).split()[0]} "..."'))
            nxt = next((l for l in raw[i:] if l.strip()), "")
            if v and not nxt.startswith(m.group(1) + "    ") and not nxt.startswith(m.group(1) + "\t"):
                issues.append(("warning", i, "il contenuto dell'admonition va indentato di 4 spazi"))
    return issues


def md_files(args: list[str], private: list[str]) -> list[Path]:
    if args:
        return [Path(a).resolve() for a in args if a.endswith(".md") and Path(a).exists()]
    return sorted(p for p in DOCS.rglob("*.md") if not is_private(rel_docs(p), private))


def cmd_check(args: list[str]) -> int:
    import kb_wikilinks

    github = "--github" in args
    strict = "--strict" in args
    files = [a for a in args if not a.startswith("--")]
    private = private_dirs()
    index = kb_wikilinks._build_index(str(DOCS))
    n_err = n_warn = 0
    for path in md_files(files, private):
        rel = path.relative_to(ROOT).as_posix()
        for level, line, msg in check_file(path, index, private):
            if level == "error":
                n_err += 1
            else:
                n_warn += 1
            if github:
                print(f"::{level} file={rel},line={line}::{msg}")
            else:
                print(f"{rel}:{line}: {'ERRORE' if level == 'error' else 'avviso'}: {msg}")
    print(f"\n{n_err} errori, {n_warn} avvisi")
    return 1 if n_err or (strict and n_warn) else 0


# --------------------------------------------------------------------------- images

MAX_MEAN_DIFF = 2.5   # differenza media tollerata (0-255) per la riduzione a 256 colori
MIN_SAVING = 0.10     # salva solo se il file si riduce almeno del 10%


def compress_png(path: Path) -> tuple[int, int]:
    from PIL import Image, ImageChops, ImageStat

    original = path.read_bytes()
    with Image.open(io.BytesIO(original)) as im:
        im.load()
        info = {k: v for k, v in im.info.items() if k in ("dpi",)}
        rgba = im.convert("RGBA")
    best = None
    # 1) palette a 256 colori, se visivamente equivalente
    q = rgba.quantize(256, method=Image.Quantize.FASTOCTREE)
    diff = ImageChops.difference(q.convert("RGBA"), rgba)
    if max(ImageStat.Stat(diff).mean) <= MAX_MEAN_DIFF:
        buf = io.BytesIO()
        q.save(buf, format="PNG", optimize=True, **info)
        best = buf.getvalue()
    # 2) altrimenti compressione senza perdita
    if best is None:
        buf = io.BytesIO()
        with Image.open(io.BytesIO(original)) as im:
            im.save(buf, format="PNG", optimize=True, **info)
        best = buf.getvalue()
    if len(best) <= len(original) * (1 - MIN_SAVING):
        path.write_bytes(best)
        return len(original), len(best)
    return len(original), len(original)


def cmd_images(args: list[str]) -> list[Path]:
    files = [Path(a).resolve() for a in args if a.lower().endswith(".png")] if args else sorted(DOCS.rglob("*.png"))
    before = after = 0
    changed = []
    for i, p in enumerate(files, 1):
        try:
            b, a = compress_png(p)
        except Exception as e:  # noqa: BLE001
            print(f"  saltata {p.relative_to(ROOT)}: {e}")
            continue
        before += b
        after += a
        if a < b:
            changed.append(p)
        if len(files) > 50 and i % 100 == 0:
            print(f"  {i}/{len(files)}...")
    if files:
        print(f"immagini: {len(changed)}/{len(files)} compresse, {before/1e6:.1f} MB -> {after/1e6:.1f} MB")
    return changed


# --------------------------------------------------------------------------- alt text

PLACEHOLDER_ALT = re.compile(r"^\s*(alt text|image|immagine|img|pasted image.*|image[\s_\-]*\d*|image: image[_\-]?\w*)\s*$", re.I)
IMG_MD_RE = re.compile(r"!\[([^\[\]]*)\]\(")


def fix_alt(path: Path) -> bool:
    with open(path, encoding="utf-8", errors="replace", newline="") as f:  # mantiene CRLF/LF
        lines = f.read().split("\n")
    clean = strip_code(lines)
    title = note_title(path)
    heading = title
    changed = False
    for i, line in enumerate(clean):
        h = HEADING_RE.match(line)
        if h:
            heading = re.sub(r"[*_`]|\{[^}]*\}", "", h.group(2)).strip() or title
            continue
        if "![" not in line:
            continue

        def repl(m):
            nonlocal changed
            if m.group(1) == "" or PLACEHOLDER_ALT.match(m.group(1)):
                changed = True
                return "![" + heading.replace("[", "(").replace("]", ")") + "]("
            return m.group(0)

        lines[i] = IMG_MD_RE.sub(repl, lines[i])
    if changed:
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write("\n".join(lines))
    return changed


def cmd_alt(args: list[str]) -> list[Path]:
    files = md_files(args, []) if args else sorted(DOCS.rglob("*.md"))
    changed = [p for p in files if fix_alt(p)]
    if changed:
        print(f"testo alternativo aggiornato in {len(changed)} note")
    return changed


# --------------------------------------------------------------------------- graph

GRAPH_JSON = DOCS / "assets" / "graph.json"


def _front(path: Path) -> str:
    m = FRONT_RE.match(path.read_text(encoding="utf-8", errors="replace"))
    return m.group(1) if m else ""


def page_url(rel: str) -> str:
    """URL della pagina (relativo alla radice del sito) per una nota in docs/."""
    if rel in ("index.md", "README.md"):
        return ""
    for name in ("/index.md", "/README.md"):
        if rel.endswith(name):
            return rel[: -len(name)] + "/"
    return re.sub(r"\.md$", "/", rel, flags=re.I)


def cmd_graph() -> None:
    """Scrive docs/assets/graph.json: note pubbliche (nodi) e link tra loro (archi)."""
    import json

    import kb_wikilinks

    private = private_dirs()
    index = kb_wikilinks._build_index(str(DOCS))
    # pagine non-nota (es. "Chi sono") escluse con `graph: false` nel front matter
    files = [p for p in md_files([], private) if not re.search(r"^graph:\s*false\s*$", _front(p), re.M)]
    known = {rel_docs(p) for p in files}

    nodes, links = [], set()
    for path in files:
        page = rel_docs(path)
        top = page.split("/")[0] if "/" in page else ""
        nodes.append({"id": page, "title": note_title(path), "area": pretty(top) if top else "Home", "url": page_url(page)})
        for line in strip_code(path.read_text(encoding="utf-8", errors="replace").splitlines()):
            targets = [kb_wikilinks.resolve(t.strip(), page, index) for t in WIKI_RE.findall(line) if t.strip()]
            for t in LINK_RE.findall(line):
                t = unquote(t.split("#")[0].split("?")[0])
                if t.lower().endswith(".md") and not re.match(r"^[a-z][a-z0-9+.\-]*:|^/", t, re.I):
                    dest = (path.parent / t).resolve()
                    if dest.is_relative_to(DOCS.resolve()):
                        targets.append(rel_docs(dest))
            for dest in targets:
                if dest in known and dest != page:
                    links.add((page, dest))

    GRAPH_JSON.parent.mkdir(parents=True, exist_ok=True)
    data = {"nodes": nodes, "links": [{"source": s, "target": t} for s, t in sorted(links)]}
    GRAPH_JSON.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"grafo: {len(nodes)} note, {len(links)} collegamenti -> {GRAPH_JSON.relative_to(ROOT).as_posix()}")


# --------------------------------------------------------------------------- prune (CI)


def cmd_prune() -> None:
    if os.environ.get("GITHUB_ACTIONS") != "true":
        sys.exit("prune elimina cartelle da docs/: si esegue solo in GitHub Actions.")
    for rel in private_dirs():
        p = DOCS / rel
        if p.is_dir():
            shutil.rmtree(p)
            print(f"esclusa dal sito: docs/{rel}")


# --------------------------------------------------------------------------- pre-commit


def cmd_precommit() -> int:
    staged = [l for l in git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z").split("\0") if l]
    docs = [ROOT / f for f in staged if f.startswith("docs/")]
    pngs = [str(p) for p in docs if p.suffix.lower() == ".png" and p.exists()]
    mds = [str(p) for p in docs if p.suffix.lower() == ".md" and p.exists()]

    to_add = [str(p) for p in cmd_images(pngs)] if pngs else []
    to_add += [str(p) for p in cmd_alt(mds)] if mds else []
    if any(f.startswith("docs/") for f in git("diff", "--cached", "--name-only", "-z").split("\0")) and cmd_nav():
        to_add.append(str(CONFIG))
    if to_add:
        subprocess.run(["git", "add", "--", *to_add], cwd=ROOT, check=True)

    if not mds:
        return 0
    rc = cmd_check(mds)
    if rc:
        print("\nCommit bloccato: correggi gli ERRORI sopra (oppure usa `git commit --no-verify`).")
    return rc


# --------------------------------------------------------------------------- main


def main(argv: list[str]) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd, args = argv[0], argv[1:]
    os.chdir(ROOT)
    sys.path.insert(0, str(ROOT))
    if cmd == "nav":
        cmd_nav()
    elif cmd == "check":
        return cmd_check(args)
    elif cmd == "images":
        cmd_images(args)
    elif cmd == "alt":
        cmd_alt(args)
    elif cmd == "graph":
        cmd_graph()
    elif cmd == "prune":
        cmd_prune()
    elif cmd == "precommit":
        return cmd_precommit()
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
