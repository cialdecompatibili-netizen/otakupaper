# -*- coding: utf-8 -*-
# GUIDA-SVILUPPO: porta l'Enciclopedia (collezione, pagina lista con pillole+conteggi, admin) da museumshop a otakupaper
# e crea le prime voci minimal (solo titolo) per categoria. Idempotente: salta cio' che c'e' gia'.
import os, re, shutil
S = r"C:\Users\mirco\Desktop\repository\museumshop"
D = r"C:\Users\mirco\Desktop\repository\otakupaper"
def rd(p): return open(p, encoding="utf-8").read()
def wr(p, t): open(p, "w", encoding="utf-8", newline="\n").write(t)

# 1) file copiati identici (admin con voce Enciclopedia, include lista, pagina lista)
for rel in [r"admin\js\collezioni.js", r"admin\index.html", r"_includes\lista-enciclopedia.html", r"_pages\enciclopedia.md"]:
    os.makedirs(os.path.dirname(os.path.join(D, rel)), exist_ok=True)
    shutil.copyfile(os.path.join(S, rel), os.path.join(D, rel))

# 2) _config.yml: collezione + default front matter
c = rd(os.path.join(D, "_config.yml"))
if "enciclopedia:" not in c:
    coll = ("  # enciclopedia -> schede (personaggi, opere) in _enciclopedia/, stile blog ma separata dal blog vero (_posts/).\n"
            "  enciclopedia:\n    output: true\n"
            "    # :title toglie il prefisso data dal nome file. L'admin scrive comunque `permalink:` esplicito nel front matter.\n"
            "    permalink: /enciclopedia/:title/\n")
    c = c.replace("    permalink: /progetti/:name/\n", "    permalink: /progetti/:name/\n" + coll, 1)
    dfl = ("  # BEGIN ENCICLOPEDIA-DEFAULTS: front matter automatico delle voci (_enciclopedia/). Niente related/commenti: leggono i post del blog.\n"
           "  # RIMOZIONE: cancellare questo blocco.\n"
           "  - scope:\n      path: \"\"\n      type: enciclopedia\n    values:\n"
           "      layout: single\n      author_profile: false\n      read_time: true\n      share: true\n"
           "      related: false\n      comments: false\n  # END ENCICLOPEDIA-DEFAULTS\n")
    c = c.replace("defaults:\n", "defaults:\n" + dfl, 1)
    wr(os.path.join(D, "_config.yml"), c)

# 3) menu: voce Enciclopedia dopo Blog
n = rd(os.path.join(D, "_data", "navigation.yml"))
if "Enciclopedia" not in n:
    n = n.replace('  - title: "Blog"\n    url: /blog/\n', '  - title: "Blog"\n    url: /blog/\n  - title: "Enciclopedia"\n    url: /enciclopedia/\n', 1)
    wr(os.path.join(D, "_data", "navigation.yml"), n)

# 4) prime voci minimal: categoria -> titoli
DATI = {"Anime": ["Hayao Miyazaki", "Satoshi Kon"], "Manga": ["Osamu Tezuka", "Akira Toriyama"],
        "Supereroi": ["Superman", "Spider-Man"], "Fumetti": ["Stan Lee", "Hergé"]}
import unicodedata
def slug(t):
    s = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")
os.makedirs(os.path.join(D, "_enciclopedia"), exist_ok=True)
for voce, nomi in DATI.items():
    for t in nomi:
        s = slug(t)
        wr(os.path.join(D, "_enciclopedia", "2026-12-06-%s.md" % s),
           '---\nlayout: single\ntitle: "%s"\ndate: 2026-12-06\npermalink: /enciclopedia/%s/\nlang: it\nvoce: %s\n---\n' % (t, s, voce))

# 5) nota in CLAUDE.md
p = os.path.join(D, "CLAUDE.md")
t = rd(p)
if "ENCICLOPEDIA" not in t:
    t += ("\n\n## ENCICLOPEDIA (otakupaper, 06/12/2026)\n"
          "Collezione `_enciclopedia/` separata dal blog: voci con campo `voce:` = categoria (Anime, Manga, Supereroi, Fumetti...). "
          "Una categoria nasce con la prima voce che la nomina. Lista: `_includes/lista-enciclopedia.html` (pillole con conteggio automatico, ordine alfabetico). "
          "Admin: gruppo Enciclopedia (`admin/js/collezioni.js`). Codice commentato con BEGIN/END e RIMOZIONE. Portata da museumshop.\n")
    wr(p, t)
print("ok")
