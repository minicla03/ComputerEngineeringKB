# Contribuire alla Engineering KB

Questa knowledge base è il mio *secondo cervello*: le note riflettono il modo in cui studio e collego gli argomenti. Per questo accetto volentieri **segnalazioni e correzioni**, mentre le **note nuove** partono sempre da una proposta.

## 💡 Proporre un argomento

Apri una discussione nella categoria **[Idee](https://github.com/minicla03/ComputerEngineeringKB/discussions/categories/ideas)** e compila il modulo. Prima controlla se l'argomento è già stato proposto: in quel caso votalo con 👍. Le idee più votate sono le prime che prendo in considerazione.

## 🐞 Segnalare un errore

Apri una **[issue "Errore in una nota"](https://github.com/minicla03/ComputerEngineeringKB/issues/new?template=errore-nota.yml)**: concetti o formule sbagliati, refusi, link o immagini rotti, spiegazioni poco chiare.

## ✏️ Proporre una correzione

Per le correzioni piccole (refusi, formule, link) usa la matita ✏️ in alto a destra di ogni pagina del sito: GitHub crea una copia del repository e apre una pull request per te.

Cosa accetto in una pull request:

- ✅ correzioni di errori, refusi, formule, link e immagini rotti
- ✅ chiarimenti brevi, meglio se con una fonte
- ❌ note nuove o riscritture estese senza una proposta discussa prima
- ❌ modifiche alla struttura delle cartelle o agli script, senza una issue

### Regole di scrittura

- Le note sono in `docs/`, una nota = un concetto. I collegamenti tra note si scrivono come `[[Nome_Nota]]`.
- Le admonition usano la sintassi `!!! tipo "Titolo"` con il contenuto indentato di **4 spazi**.
- Le immagini vanno in `assets/<nome-nota>/` accanto alla nota, con percorsi che usano `/`.
- Le formule si scrivono in LaTeX: `$...$` in linea, `$$...$$` a blocco.

Se hai Python, prima di aprire la pull request esegui:

```bash
pip install -r requirements.txt
python kb_site.py check      # link, immagini, wikilink e admonition
python -m zensical serve     # anteprima del sito su http://localhost:8000
```

La GitHub Action ripete lo stesso controllo: se trova **errori** blocca la pubblicazione.

## 📄 Licenza

I contenuti sono pubblicati con licenza **[CC BY 4.0](LICENSE)**: puoi riusarli e modificarli liberamente, anche per scopi commerciali, citando la fonte. Il codice (script `kb_*.py`, JavaScript e CSS del sito) è invece rilasciato con licenza **[MIT](LICENSE-CODE)**. Contribuendo accetti che il tuo contributo sia pubblicato con la licenza corrispondente.
