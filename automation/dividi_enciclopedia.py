# -*- coding: utf-8 -*-
# GUIDA-SVILUPPO: divide l'Enciclopedia di otakupaper in DUE collezioni: `persone` (/persone/) e `opere` (/opere/).
# Riusa tutto: stessa include (ora con parametri coll/titolo/desc), stesso admin (collezioni.js e' guidato da dati), stessa logica `voce:` = categoria.
import os, re, shutil, unicodedata
D = r"C:\Users\mirco\Desktop\repository\otakupaper"
P = lambda *a: os.path.join(D, *a)
def rd(p): return open(p, encoding="utf-8").read()
def wr(p, t): open(p, "w", encoding="utf-8", newline="\n").write(t)

# 1) sposta le voci: personaggi/titoli (Superman, Spider-Man) vanno in opere, il resto in persone
os.makedirs(P("_persone"), exist_ok=True); os.makedirs(P("_opere"), exist_ok=True)
OPERE = {"superman", "spider-man"}
if os.path.isdir(P("_enciclopedia")):
    for f in os.listdir(P("_enciclopedia")):
        slug = f[len("2026-12-06-"):-3]
        dest = "_opere" if slug in OPERE else "_persone"
        t = rd(P("_enciclopedia", f)).replace("/enciclopedia/", "/%s/" % dest[1:])
        wr(P(dest, f), t)
    shutil.rmtree(P("_enciclopedia"))

# 2) nuove voci (solo titolo): persone e opere
def slug(t):
    s = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")
NUOVE = {
 "_persone": {"Supereroi": ["Jack Kirby"]},
 "_opere": {"Anime": ["La città incantata", "Neon Genesis Evangelion"], "Manga": ["Dragon Ball", "Naruto"],
            "Supereroi": ["Watchmen"], "Fumetti": ["Tintin", "Asterix"]},
}
for d, cats in NUOVE.items():
    for voce, titoli in cats.items():
        for t in titoli:
            s = slug(t)
            wr(P(d, "2026-12-06-%s.md" % s),
               '---\nlayout: single\ntitle: "%s"\ndate: 2026-12-06\npermalink: /%s/%s/\nlang: it\nvoce: %s\n---\n' % (t, d[1:], s, voce))

# 3) include parametrica (coll, titolo, desc)
p = P("_includes", "lista-enciclopedia.html"); t = rd(p)
if "include.coll" not in t:
    t = t.replace("site.enciclopedia", "site[include.coll]")
    t = t.replace('<h1 class="cl-h1">Enciclopedia</h1>', '<h1 class="cl-h1">{{ include.titolo | default: "Enciclopedia" }}</h1>')
    t = t.replace("{%- assign voci_l = site[include.coll] | where:", '{%- comment -%} PARAMETRI: coll = collezione (persone/opere), titolo = H1, desc = descrizione. {%- endcomment -%}\n{%- assign t_desc = include.desc | default: t_desc -%}\n{%- assign voci_l = site[include.coll] | where:', 1)
    wr(p, t)

# 4) pagine: lista persone, lista opere, landing enciclopedia
def pagina(ref, permalink, titolo, coll, desc):
    return ('---\nref: %s\nlayout: single\ntitle: %s\npermalink: %s\nauthor_profile: false\nclasses: wide\nshare: false\n---\n'
            '{%% include lista-enciclopedia.html coll="%s" titolo="%s" desc="%s" %%}\n') % (ref, titolo, permalink, coll, titolo, desc)
wr(P("_pages", "persone.md"), pagina("persone", "/persone/", "Persone", "persone", "Autori, registi, mangaka e creatori: le persone dietro anime, manga, supereroi e fumetti."))
wr(P("_pages", "opere.md"), pagina("opere", "/opere/", "Opere", "opere", "Serie, film, manga e fumetti: i titoli che hanno fatto la storia."))
wr(P("_pages", "enciclopedia.md"),
   '---\nref: enciclopedia\nlayout: single\ntitle: Enciclopedia\npermalink: /enciclopedia/\nauthor_profile: false\nclasses: wide\nshare: false\n---\n'
   '<div class="gc"><section class="gc-sec"><div class="gc-wrap"><p class="gc-eyebrow">Enciclopedia</p><h2 class="gc-h2">Persone e opere</h2>'
   '<div class="gc-plat ent-4"><div class="gc-pl ent-pl"><b>Persone</b><ul><li>Autori, registi, mangaka</li></ul><a class="gc-link" href="{{ \'/persone/\' | relative_url }}">Vai alle persone</a></div>'
   '<div class="gc-pl ent-pl"><b>Opere</b><ul><li>Serie, film, manga, fumetti</li></ul><a class="gc-link" href="{{ \'/opere/\' | relative_url }}">Vai alle opere</a></div></div></div></section></div>\n')

# 5) _config.yml: due collezioni e due default
p = P("_config.yml"); c = rd(p)
c = re.sub(r"  enciclopedia:\n    output: true\n(?:    #.*\n)?    permalink: /enciclopedia/:title/\n",
           "  # persone / opere -> schede in _persone/ e _opere/ (stile blog, separate dal blog vero). Categoria = campo `voce:`.\n"
           "  persone:\n    output: true\n    permalink: /persone/:title/\n  opere:\n    output: true\n    permalink: /opere/:title/\n", c)
c = re.sub(r"  # BEGIN ENCICLOPEDIA-DEFAULTS.*?  # END ENCICLOPEDIA-DEFAULTS\n",
           "  # BEGIN ENCICLOPEDIA-DEFAULTS: front matter automatico di persone e opere. Niente related/commenti: leggono i post del blog. RIMOZIONE: cancellare il blocco.\n"
           + "".join("  - scope:\n      path: \"\"\n      type: %s\n    values:\n      layout: single\n      author_profile: false\n      read_time: true\n      share: true\n      related: false\n      comments: false\n" % k for k in ("persone", "opere"))
           + "  # END ENCICLOPEDIA-DEFAULTS\n", c, flags=re.S)
wr(p, c)

# 6) menu: Persone e Opere (la landing /enciclopedia/ resta raggiungibile dalla home)
p = P("_data", "navigation.yml"); t = rd(p)
t = t.replace('  - title: "Enciclopedia"\n    url: /enciclopedia/\n', '  - title: "Persone"\n    url: /persone/\n  - title: "Opere"\n    url: /opere/\n')
wr(p, t)

# 7) admin: due collezioni (stesso gruppo Enciclopedia)
p = P("admin", "js", "collezioni.js"); t = rd(p)
t = re.sub(r"enciclopedia:\{dir:'_enciclopedia'[^\n]*\n",
  "persone:{dir:'_persone',nome:'Persona',plur:'Persone',icon:'\U0001F464',ord:'ordine',ordLabel:'Ordine (facoltativo, vuoto = alfabetico)',voce:true,gruppo:'Enciclopedia'},\n"
  "  opere:{dir:'_opere',nome:'Opera',plur:'Opere',icon:'\U0001F4DA',ord:'ordine',ordLabel:'Ordine (facoltativo, vuoto = alfabetico)',voce:true,gruppo:'Enciclopedia'}\n", t)
t = t.replace("enciclopedia:{path:null}", "persone:{path:null},opere:{path:null}")
t = t.replace("admin/js/collezioni.js?v=", "admin/js/collezioni.js?v=")
wr(p, t)
p = P("admin", "index.html"); t = rd(p)
t = re.sub(r"collezioni\.js\?v=\d+", "collezioni.js?v=20261206b", t); wr(p, t)

# 8) nota in CLAUDE.md
p = P("CLAUDE.md"); t = rd(p)
t += "\n**Aggiornamento 06/12/2026**: l'Enciclopedia e' divisa in `_persone/` (/persone/) e `_opere/` (/opere/), stessa include parametrica `lista-enciclopedia.html` (coll, titolo, desc); `/enciclopedia/` e' solo la landing. Admin: stesso gruppo, due voci.\n"
wr(p, t)
print("ok", len(os.listdir(P("_persone"))), "persone,", len(os.listdir(P("_opere"))), "opere")
