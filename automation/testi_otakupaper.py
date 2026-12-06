# -*- coding: utf-8 -*-
# GUIDA-SVILUPPO: sostituisce i testi segnaposto del template con i testi di Otakupaper (solo campo `html`/`enabled`, mai la struttura) e pulisce il menu.
import json, re, os
D = r"C:\Users\mirco\Desktop\repository\otakupaper"
def jl(p): return json.load(open(p, encoding="utf-8"))
def js(p, d): open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")

# --- HOME ---
HOME = {
"hero": '<div class="gc"><section class="ent-hero"><div class="gc-wrap gc-hero-in"><div><p class="gc-eyebrow">Anime, manga e supereroi</p><h1 class="gc-h1">Tutto sul mondo otaku e pop, <em>in un solo posto.</em></h1><p class="gc-lead">Schede su autori, personaggi e opere di anime, manga, supereroi e fumetti. Semplici da leggere, ordinate per categoria.</p><div class="gc-act"><a class="gc-btn gc-btn-a" href="__BASEURL__/enciclopedia/">Esplora l\'enciclopedia</a><a class="gc-btn gc-btn-o" href="__BASEURL__/blog/">Leggi il blog</a></div></div><div class="ent-cycle"><div><b>Anime</b><span>Registi, studi e serie che hanno fatto la storia</span></div><div><b>Manga</b><span>Autori e opere dal Giappone</span></div><div><b>Supereroi</b><span>Eroi, creatori e universi del fumetto americano</span></div><div><b>Fumetti</b><span>Dai classici europei ai giorni nostri</span></div></div></div></section></div>',
"servizi": '<div class="gc"><section class="gc-sec gc-soft" id="servizi"><div class="gc-wrap"><p class="gc-eyebrow">Enciclopedia</p><h2 class="gc-h2">Scegli da dove cominciare</h2><div class="gc-plat ent-4"><div class="gc-pl ent-pl"><span class="n">01</span><b>Anime</b><ul><li>Registi e studi</li><li>Serie e film</li></ul></div><div class="gc-pl ent-pl"><span class="n">02</span><b>Manga</b><ul><li>Mangaka</li><li>Opere e generi</li></ul></div><div class="gc-pl ent-pl"><span class="n">03</span><b>Supereroi</b><ul><li>Personaggi</li><li>Autori e universi</li></ul></div><div class="gc-pl ent-pl"><span class="n">04</span><b>Fumetti</b><ul><li>Autori</li><li>Classici</li></ul></div></div><p style="margin-top:1.6rem"><a class="gc-link" href="__BASEURL__/enciclopedia/">Vai all\'enciclopedia</a></p></div></section></div>',
"avvisi": '<div class="gc"><section class="gc-sec" id="avvisi"><div class="gc-wrap gc-2c"><div><p class="gc-eyebrow">Dal blog</p><h2 class="gc-h2">Novit&agrave; e approfondimenti</h2><p class="gc-lead">Articoli su anime, manga e supereroi, scritti in modo semplice.</p><a class="gc-btn gc-btn-k" href="__BASEURL__/blog/">Vai al blog</a></div></div></section></div>',
"contatti": '<div class="gc"><section class="gc-sec gc-dark" id="contatti"><div class="gc-wrap"><p class="gc-eyebrow">Contatti</p><h2 class="gc-h2">Scrivici</h2><p class="gc-lead">Hai un suggerimento o vuoi proporre una scheda? Scrivici.</p><a class="gc-btn" href="__BASEURL__/contatti/">Contattaci</a></div></section></div>',
}
OFF_HOME = {"contesto", "perchi", "metodo"}  # fasce con dati/testi da inventare: spente finche' non servono
p = os.path.join(D, "_data", "blocks_home.json")
d = jl(p)
for b in d:
    if b["id"] in HOME: b["html"] = HOME[b["id"]]
    if b["id"] in OFF_HOME: b["enabled"] = False
js(p, d)
d = jl(p); print("home:", [(b["id"], b["enabled"]) for b in d])

# --- CHI SIAMO: un solo blocco, gli altri spenti ---
p = os.path.join(D, "_data", "blocks_azienda.json")
d = jl(p)
for i, b in enumerate(d):
    if i == 0:
        b["html"] = '<div class="gc"><section class="gc-sec"><div class="gc-wrap"><p class="gc-eyebrow">Chi siamo</p><h2 class="gc-h2">Otakupaper</h2><p class="gc-lead">Otakupaper raccoglie schede su autori, personaggi e opere di anime, manga, supereroi e fumetti. L\'obiettivo: spiegare tutto in modo chiaro, senza dare nulla per scontato.</p></div></section></div>'
        b["enabled"] = True
    else:
        b["enabled"] = False
js(p, d)
print("azienda:", [(b["id"], b["enabled"]) for b in jl(p)])

# --- MENU: via Servizi e Shop (shop spento, nessun servizio) ---
p = os.path.join(D, "_data", "navigation.yml")
t = open(p, encoding="utf-8").read()
t = re.sub(r'  - title: "Servizi"\n    url: /servizi/\n', '', t)
t = re.sub(r'  - title: "Shop"\n    url: /negozio/\n', '', t)
open(p, "w", encoding="utf-8", newline="\n").write(t)
print("menu:", re.findall(r'title: "([^"]+)"', t))
