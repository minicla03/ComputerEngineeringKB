# 🧠 Engineering Knowledge Base

Benvenuto nella tua **Knowledge Base (KB)** tecnica. Questo repository è un ecosistema interconnesso progettato per ridurre il debito tecnico mentale e centralizzare tutto ciò che impari nel mondo dell'informatica, della programmazione e dei sistemi.

Basato sulla metodologia **Zettelkasten**, scritto con **Foam** in Visual Studio Code e pubblicato come sito con **[Zensical](https://zensical.org)** su
👉 **<https://minicla03.github.io/ComputerEngineeringKB/>**

---

## 📂 Architettura della Conoscenza

Tutte le note sono in `docs/`. La struttura segue una tassonomia numerica per garantire un ordine logico e gerarchico:

```plaintext
EngineeringKB/
├── docs/
│   ├── index.md                    # Home del sito (Master MOC)
│   ├── 00_Inbox/                   # Note rapide e bozze da elaborare.          (privata)
│   ├── 10_Theory/                  # Algoritmi, Strutture Dati, Reti, Sicurezza.
│   ├── 20_Languages/               # Java, Python, ...
│   ├── 30_Frameworks_Tools/        # Android, Spring, Building Tools.
│   ├── 40_Software_Engineering/    # Software Design, DevOps, MLOps, Versioning.
│   ├── 50_Artificial_Intelligence/ # Agentic AI, Computer Vision, DL, Graph Analytics, ML.
│   ├── 60_AIBio/                   # AI per la biologia e la patologia computazionale.
│   ├── 98_Project_Journal/         # Log di apprendimento e progetti.
│   └── Templates/                  # Template delle note.                       (privata)
├── zensical.toml                   # Configurazione del sito (menu generato in automatico)
├── kb_site.py                      # Menu, controlli, immagini, pre-commit
├── kb_wikilinks.py                 # Supporto [[wikilink]] sul sito
└── kb_*.py                         # Script di automazione (vedi sotto)
```

Le cartelle **private** sono elencate in `zensical.toml` (`[extra] kb_private`): restano nel repository ma **non vengono pubblicate** sul sito.

---

## 🛠️ Comandi di Automazione (CLI)

### 1. `new-kb` (`python kb_wizard.py`)

Avvia il wizard interattivo per espandere la tua conoscenza.

* **Funzioni:** Crea nuove Macro-Aree, nuovi Moduli e genera le Note Atomiche (con front matter) e il relativo MOC dentro `docs/`.

### 2. `kb-sync` (`python kb_sync.py ["messaggio"]`)

Sincronizza la base di conoscenza con GitHub.

* **Funzioni:** Aggiorna le statistiche qui sotto, poi esegue `git add`, `git commit` (messaggio automatico o personalizzato) e `git push`.

### 3. `python kb_site.py <comando>`

| Comando | Cosa fa |
| :--- | :--- |
| `nav` | Rigenera il menu del sito in `zensical.toml` (ordine numerico, MOC per primo) |
| `check` | Controlla immagini/link rotti (errori), wikilink a note mancanti e admonition malformate (avvisi) |
| `images` | Comprime i PNG (palette a 256 colori se non si nota la differenza, altrimenti senza perdita) |
| `alt` | Sostituisce le descrizioni segnaposto delle immagini (`alt text`) con il titolo della sezione |

### 4. Anteprima del sito

```bash
python -m zensical serve      # anteprima live su http://localhost:8000
python -m zensical build --clean
```

In VS Code: `Ctrl+Shift+B`.

---

## 🔁 Automazioni

* **Hook pre-commit** (`.githooks/pre-commit`), attivato una volta con
  `git config core.hooksPath .githooks`. A ogni commit:
  comprime le immagini in stage, sistema le descrizioni segnaposto, aggiorna il menu e
  controlla le note modificate. **Blocca il commit solo per errori** (immagini o link rotti);
  per saltarlo: `git commit --no-verify`.
* **GitHub Actions** (`.github/workflows/deploy.yml`) a ogni push su `main`:
  controlla le note (gli avvisi compaiono come annotazioni), esclude le cartelle private,
  rigenera il menu, costruisce il sito e lo pubblica su GitHub Pages.

---

## 🚀 Workflow e Best Practices

* **Note Atomiche:** Ogni nota deve trattare un solo concetto. Se è troppo lunga, dividila.
* **Wiki-Links:** Collega le note con `[[Nome_Nota]]`, `[[Nome_Nota|testo]]` o `[[Nome_Nota#Sezione]]`. Funzionano sia in Foam sia sul sito.
* **MOC (Map of Content):** Ogni modulo ha un file `*_MOC.md` che funge da indice; nel menu del sito appare per primo.
* **Titoli:** Il menu usa `title:` del front matter, altrimenti il primo titolo `#` della nota.
* **Immagini:** Incollale direttamente in VS Code: finiscono in `assets/<nome-nota>/` nella cartella della nota.
* **Admonition:** `!!! note "Titolo"` con il contenuto indentato di 4 spazi (snippet `!note`, `!tip`, `!warn` in VS Code).
* **Nomi dei file:** Senza spazi (usa `_`), così gli URL del sito restano puliti.

---

## 🔧 Stack Tecnologico

| Componente | Strumento |
| :--- | :--- |
| **Editor** | Visual Studio Code |
| **Estensioni Core** | Foam, Markdown All in One, Markdown Preview Enhanced, markdownlint, Code Spell Checker |
| **Sito** | Zensical (tema Material) su GitHub Pages |
| **Versionamento** | Git (GitHub come storage remoto) |
| **Automazione** | Python 3.11+ (Pillow per le immagini) |

## 📊 Statistiche KB

<!-- STATS:START -->
| Categoria | Note | Stato |
| :--- | ---: | :---: |
| 00 Inbox | 10 | 🟡 |
| 10 Theory | 2 | 🟡 |
| 20 Languages | 0 | ⚪ |
| 30 Frameworks Tools | 17 | 🟢 |
| 40 Software Engineering | 6 | 🟡 |
| 50 Artificial Intelligence | 54 | 🟢 |
| 60 AIBio | 9 | 🟡 |
| 98 Project Journal | 12 | 🟢 |
| **TOTALE** | **110** | 🚀 |
<!-- STATS:END -->

---

## 🤝 Contribuire

* 💡 **Proponi un argomento** nelle [Discussions → Idee](https://github.com/minicla03/ComputerEngineeringKB/discussions/categories/ideas) e vota con 👍 quelli già proposti.
* 🐞 **Segnala un errore** con una [issue](https://github.com/minicla03/ComputerEngineeringKB/issues/new?template=errore-nota.yml).
* ✏️ **Correggi direttamente** con la matita in alto in ogni pagina del sito.

Regole e dettagli in [CONTRIBUTING.md](CONTRIBUTING.md).

## 📄 Licenza

I contenuti sono pubblicati con licenza [CC BY 4.0](LICENSE): puoi riusarli e modificarli citando la fonte.

Il codice (script `kb_*.py`, JavaScript e CSS del sito) è rilasciato con licenza [MIT](LICENSE-CODE).
