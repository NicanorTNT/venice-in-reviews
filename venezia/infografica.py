"""Disegna l'infografica in un unico file HTML, senza JavaScript, a partire dai totali.

Uso:
    python -m venezia.infografica               risultati reali, in docs/index.html
    python -m venezia.infografica --esempio     dati inventati, in esempio/dati/index.html (esclusa da Git)
"""
import argparse
import json
import re
from html import escape
from pathlib import Path

from . import analisi, dati, testi

RADICE = Path(__file__).resolve().parent.parent
ESEMPIO = RADICE / "esempio" / "dati"
AVVISO = '<p class="avviso"><strong>Dati inventati.</strong> Questa pagina serve solo a provare il codice.</p>'
MESI = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"]
SENZA_NOME = {*analisi.GENERICI.values(), "Altro luogo"}


def decimale(n):
    return f"{n:.1f}".replace(".", ",")


def pali(anno, risultati):
    """Una laguna: un palo per luogo, alto quanto la sua quota di recensioni."""
    luoghi = risultati["anni"][anno]["meta"]
    righe, ultimo = [], -9
    for i, (nome, zona, quota) in enumerate(luoghi):
        etichetta = ""
        if nome not in SENZA_NOME:
            # Sugli schermi stretti i pali si avvicinano: resta un'etichetta ogni quattro pali al massimo,
            # e nessuna sugli ultimi, dove uscirebbe dal bordo.
            fitta = len(luoghi) > 20 and i - ultimo < 4 or len(luoghi) > 10 and i > 0.75 * len(luoghi)
            ultimo = ultimo if fitta else i
            etichetta = f'<b aria-hidden="true"{" class=fitta" if fitta else ""}>{escape(nome)}</b>'
        righe.append(f'<li class="z{zona}" style="--q:{quota}" title="{escape(nome)}, {decimale(quota)}%">{etichetta}'
                     f"<span>{escape(nome)}, {decimale(quota)}%</span></li>")
    return (f'<section class="laguna"><h2><span>{anno}</span> <strong>{len(luoghi)}</strong> <span>luoghi</span></h2>\n'
            f'<ol class="pali">{"".join(righe)}</ol></section>')


def anno_per_anno(risultati):
    """Una colonna per anno: ogni tacca è un luogo, raggruppato per zona."""
    colonne = []
    for anno, v in risultati["anni"].items():
        zone = sorted(zona for _, zona, _ in v["meta"])
        colonne.append(f'<li><strong>{len(zone)}</strong> <i>{"".join(f"<b class=z{z}></b>" for z in zone)}</i>'
                       f"<span><small>{anno[:2]}</small>{anno[2:]}</span></li>")
    return f'<ol class="anni">{"".join(colonne)}</ol>'


def su_cento(quote):
    """Arrotonda le quote a numeri interi che sommano a 100: i resti più grandi salgono di uno."""
    interi = [int(q) for q in quote]
    for i in sorted(range(len(quote)), key=lambda i: interi[i] - quote[i])[:100 - sum(interi)]:
        interi[i] += 1
    return interi


def cento_recensioni(anno, risultati):
    quante = su_cento(risultati["anni"][anno]["zone"])
    caselle = "".join(f"<b class=z{z}></b>" * n for z, n in enumerate(quante))
    descrizione = ", ".join(f"{zona} {n}" for zona, n in zip(dati.ZONE, quante, strict=True))
    return (f'<figure><div class="cento" role="img" aria-label="{anno}, su 100 recensioni: {descrizione}">{caselle}'
            f"</div><figcaption>{anno}</figcaption></figure>")


def prove(risultati):
    voci = [("Come sopra", lambda v: len(v["meta"])),
            ("Senza tour e mezzi", lambda v: v["senza_tour"]),
            (f"Con {testi.intero(risultati['campione'])} recensioni estratte a caso per ogni anno",
             lambda v: round(v["stesso_numero"])),
            ("Per arrivare a un quarto delle recensioni", lambda v: v["quarto"]),
            ("Per arrivare a tre quarti", lambda v: v["tre_quarti"])]
    return "".join(f'<tr><th scope="row">{voce}</th>'
                   + "".join(f"<td>{conta(risultati['anni'][a])}</td>" for a in testi.ANNI) + "</tr>"
                   for voce, conta in voci)


def marea(risultati, larghezza=1100, altezza=300):
    """Due livelli dell'acqua, mese per mese: la costa e San Marco."""
    serie = [risultati["mesi"][z] for z in (dati.COSTA, dati.SAN_MARCO)]
    massimo = max(max(s) for s in serie) * 1.12

    def curva(valori):
        # Due mesi in più per lato, così agli estremi l'anno si richiude: dicembre confina con gennaio.
        p = [(larghezza * (i - 1.5) / 12, altezza * (1 - v / massimo))
             for i, v in enumerate([*valori[-2:], *valori, *valori[:2]])]
        pezzi = [f"M{p[1][0]:.0f} {p[1][1]:.0f}"]
        for (x0, y0), (x1, y1), (x2, y2), (x3, y3) in zip(p, p[1:], p[2:], p[3:], strict=False):
            pezzi.append(f"C{x1 + (x2 - x0) / 6:.0f} {y1 + (y2 - y0) / 6:.0f} "
                         f"{x2 - (x3 - x1) / 6:.0f} {y2 - (y3 - y1) / 6:.0f} {x2:.0f} {y2:.0f}")
        return " ".join(pezzi)

    costa, marco = map(curva, serie)
    fondo = f"L{larghezza * 1.05:.0f} {altezza} L{-larghezza * 0.05:.0f} {altezza}Z"
    alto_costa = max(zip(serie[0], range(12), strict=True))
    alto_marco = max(zip(serie[1][:5], range(5), strict=True))  # prima dell'estate, dove la costa non copre il nome
    etichette = []
    for (valore, mese), nome, classe in ((alto_costa, "Costa", "z3"), (alto_marco, "San Marco", "z0")):
        posizione = f"left:{100 * (mese + .5) / 12:.1f}%;top:{100 * (1 - valore / massimo):.1f}%"
        etichette.append(f'<p class="{classe}" style="{posizione}">{nome}<span>, {MESI[mese]}</span> '
                         f"{valore:.0f}%</p>")
    descrizione = "; ".join(f"{nome}: " + ", ".join(f"{m} {decimale(v)}%" for m, v in zip(MESI, s, strict=True))
                            for nome, s in (("Costa", serie[0]), ("San Marco", serie[1])))
    return (f'<div class="marea"><svg viewBox="0 0 {larghezza} {altezza}" preserveAspectRatio="none" role="img" '
            f'aria-label="Quota di recensioni per mese. {descrizione}"><path class="costa" d="{costa}{fondo}"/>'
            f'<path class="marco" d="{marco}"/></svg>{"".join(etichette)}</div>'
            f'<ol class="mesi">{"".join(f"<li>{m}</li>" for m in MESI)}</ol>')


def provenienze(risultati):
    righe = []
    for anno in ("2019", "2021", "2023"):
        italia, america = (round(risultati["paesi"][anno][p]) for p in ("Italia", "Stati Uniti"))
        parti = (("it", "Italia", italia), ("us", "Stati Uniti", america), ("al", "Altri", 100 - italia - america))
        barre = "".join(f'<b class="{c}" style="flex-grow:{n}"><i>{nome}</i> <strong>{n}%</strong></b>'
                        for c, nome, n in parti)
        righe.append(f"<li><span>{anno}</span>{barre}</li>")
    return f'<ol class="paesi">{"".join(righe)}</ol>'


def crea(risultati, esempio=False):
    web = RADICE / "web"
    parti = {
        "__CSS__": (web / "stile.css").read_text(encoding="utf-8"),
        "__AVVISO__": AVVISO if esempio else "",
        "__LAGUNE__": "\n".join(pali(a, risultati) for a in testi.ANNI),
        "__ANNI__": anno_per_anno(risultati),
        "__CASELLE__": "\n".join(cento_recensioni(a, risultati) for a in testi.ANNI),
        "__PROVE__": prove(risultati),
        "__MESI__": marea(risultati),
        "__PAESI__": provenienze(risultati),
        "__RECENSIONI__": testi.intero(risultati["recensioni"]),
        "__LUOGHI__": testi.intero(risultati["luoghi"]),
        "__SENZAPAESE__": f"{risultati['senza_paese']['2023']:.0f}",
        **(testi.frasi_esempio if esempio else testi.frasi)(risultati),
    }
    return riempi((web / "template.html").read_text(encoding="utf-8"), parti)


def riempi(modello, parti):
    """Sostituisce i segnaposto in un solo passaggio, senza toccare i testi appena inseriti."""
    presenti = set(re.findall(r"__[A-Z]+__", modello))
    if presenti != parti.keys():
        raise ValueError(f"segnaposto non corrispondenti: {sorted(presenti ^ parti.keys())}")
    return re.sub(r"__[A-Z]+__", lambda m: parti[m.group()], modello)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--esempio", action="store_true", help="usa il database di esempio/genera_dati.py")
    args = parser.parse_args()
    if args.esempio:
        database, uscita = ESEMPIO / "recensioni.db", ESEMPIO / "index.html"
        if not database.is_file():
            parser.error("prima va eseguito: python esempio/genera_dati.py")
        risultati = analisi.analizza(database, RADICE / "config")
    else:
        uscita = RADICE / "docs" / "index.html"
        risultati = json.loads(analisi.RISULTATI.read_text(encoding="utf-8"))
    uscita.parent.mkdir(parents=True, exist_ok=True)
    uscita.write_text(crea(risultati, args.esempio), encoding="utf-8", newline="\n")
    print(f"Creata {uscita} ({uscita.stat().st_size / 1e3:.0f} KB)")


if __name__ == "__main__":
    main()
