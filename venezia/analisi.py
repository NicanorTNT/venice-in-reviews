"""Riduce le recensioni ai totali dell'infografica, in risultati/venezia.json.

Il file non contiene recensioni né utenti. Gli organizzatori di tour non sono nominati, perché a volte sono
singole persone: compaiono solo i nomi scritti in config/nomi.csv.

Uso:
    python -m venezia.analisi --db FILE
"""
import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

from . import concentrazione, dati

RADICE = Path(__file__).resolve().parent.parent
RISULTATI = RADICE / "risultati" / "venezia.json"

MINIMO = 10  # sotto questa soglia un numero potrebbe descrivere poche persone
PRIMA, DOPO = (2018, 2019), (2022, 2023)
GENERICI = {dati.GIRI: "Tour o trasporto", "Eventi e spettacoli": "Spettacolo", "Shopping e locali": "Negozio o locale"}


def leggi_nomi(cartella):
    with open(Path(cartella) / "nomi.csv", encoding="utf-8", newline="") as f:
        return {int(r["codice"]): r["nome"] for r in csv.DictReader(f)}


def percentuale(parte, totale, decimali=1):
    return round(100 * parte / totale, decimali) if totale else 0.0


def anche_altrove(recensioni, luoghi, zona, periodo):
    """Tra chi ha recensito una zona, quanti in % ne hanno recensita anche un'altra nello stesso periodo."""
    zone = defaultdict(set)
    for r in recensioni:
        if r.utente and periodo[0] <= r.anno <= periodo[1]:
            zone[r.utente].add(luoghi[r.luogo].zona)
    scelti = [z for z in zone.values() if zona in z]
    return percentuale(sum(len(z) > 1 for z in scelti), len(scelti))


def descrivi_anno(conteggi, luoghi, nomi, campione):
    """I numeri di un anno. `meta` elenca i luoghi che fanno metà delle recensioni: [nome, zona, quota]."""
    totale = sum(conteggi.values())
    scelti = concentrazione.luoghi_necessari(conteggi)
    if min(n for _, n in scelti) < MINIMO:
        raise ValueError("un luogo ha troppo poche recensioni per comparire nei risultati")
    zone = Counter()
    for id_, n in conteggi.items():
        zone[luoghi[id_].zona] += n
    senza_tour = {id_: n for id_, n in conteggi.items() if luoghi[id_].zona != dati.TOUR}
    return {
        "recensioni": totale,
        "luoghi": len(conteggi),
        "meta": [[nomi.get(id_) or GENERICI.get(luoghi[id_].tipo, "Altro luogo"), dati.ZONE.index(luoghi[id_].zona),
                  percentuale(n, totale)] for id_, n in scelti],
        "zone": [percentuale(zone[z], totale) for z in dati.ZONE],
        "senza_tour": len(concentrazione.luoghi_necessari(senza_tour)),
        "stesso_numero": round(concentrazione.con_lo_stesso_numero(conteggi, campione), 1),
        "quarto": len(concentrazione.luoghi_necessari(conteggi, 0.25)),
        "tre_quarti": len(concentrazione.luoghi_necessari(conteggi, 0.75)),
    }


def analizza(database, cartella_config):
    luoghi, tutte = dati.leggi(database, dati.leggi_config(cartella_config))
    nomi = leggi_nomi(cartella_config)
    recensioni = [r for r in tutte if r.nel_periodo]
    anni = concentrazione.per_anno(recensioni)
    campione = min(sum(c.values()) for c in anni.values())
    mesi = Counter((luoghi[r.luogo].zona, r.mese) for r in recensioni)
    per_zona = Counter(luoghi[r.luogo].zona for r in recensioni)
    paesi = Counter((r.anno, r.paese) for r in recensioni if r.paese != dati.NON_INDICATO)
    con_paese = Counter(r.anno for r in recensioni if r.paese != dati.NON_INDICATO)
    return {
        "recensioni": len(recensioni),
        "luoghi": len({r.luogo for r in recensioni}),
        "campione": campione,
        "anni": {str(a): descrivi_anno(c, luoghi, nomi, campione) for a, c in anni.items()},
        "mesi": {z: [percentuale(mesi[z, m], per_zona[z], 2) for m in range(1, 13)] for z in dati.ZONE},
        "paesi": {str(a): {p: percentuale(paesi[a, p], con_paese[a]) for p in (dati.ITALIA, "Stati Uniti")}
                  for a in anni},
        "senza_paese": {str(a): percentuale(sum(c.values()) - con_paese[a], sum(c.values()))
                        for a, c in anni.items()},
        "tour_e_altro": [anche_altrove(recensioni, luoghi, dati.TOUR, p) for p in (PRIMA, DOPO)],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", type=Path, required=True, help="database SQLite")
    parser.add_argument("--config", type=Path, default=RADICE / "config")
    parser.add_argument("--out", type=Path, default=RISULTATI)
    args = parser.parse_args()
    if not args.db.is_file():
        parser.error(f"{args.db} non esiste")
    risultati = analizza(args.db, args.config)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(risultati, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"Creato {args.out}: {risultati['recensioni']} recensioni ridotte a "
          f"{args.out.stat().st_size / 1e3:.0f} KB di totali")


if __name__ == "__main__":
    main()
