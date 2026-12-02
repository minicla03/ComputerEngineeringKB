"""Crea lo scheletro della KB (cartelle e MOC) dentro docs/.

Non sovrascrive mai file esistenti: si può rilanciare senza rischi.
"""

import os

ROOT = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(ROOT, "docs")

# { "cartella relativa a docs/": ["file1.md", ...] }
STRUCTURE = {
    "00_Inbox": ["README.md"],
    "10_Theory": ["Theory_MOC.md"],
    "20_Languages": ["Languages_MOC.md"],
    "30_Frameworks_Tools": ["Frameworks_Tools_MOC.md"],
    "40_Software_Engineering": ["Software_Engineering_MOC.md"],
    "50_Artificial_Intelligence": ["Artificial_Intelligence_MOC.md"],
    "98_Project_Journal": ["2026_Learning_Log.md"],
    "Templates": ["Technical_Note_Template.md"],
}

NOTE = "# {title}\n\n> Stato: #seed\n\n## Note\n\n- Inizia a scrivere qui...\n"


def create_kb_structure():
    print("🚀 Inizializzazione Engineering Knowledge Base in docs/ ...")

    for folder, files in STRUCTURE.items():
        path = os.path.join(DOCS, folder)
        os.makedirs(path, exist_ok=True)
        print(f"📁 Cartella: docs/{folder}")
        for name in files:
            file_path = os.path.join(path, name)
            if not os.path.exists(file_path):
                title = name.removesuffix(".md").replace("_", " ")
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(NOTE.format(title=title))
                print(f"  📄 Creato: {name}")

    index = os.path.join(DOCS, "index.md")
    if not os.path.exists(index):
        with open(index, "w", encoding="utf-8") as f:
            f.write("# 🧠 Engineering Knowledge Base\n\nBenvenuto nel tuo secondo cervello.\n")
        print("📝 Creato: docs/index.md")

    print("\n✅ Struttura completata. Poi: python kb_site.py nav per aggiornare il menu.")


if __name__ == "__main__":
    create_kb_structure()
