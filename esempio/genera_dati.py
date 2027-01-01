"""Crea un piccolo database di luoghi, utenti e recensioni inventati, in esempio/dati.

Uso:
    python esempio/genera_dati.py

Serve a provare il codice senza distribuire recensioni reali. Le tabelle hanno le stesse colonne usate con
i dati veri. Esistono solo i codici delle località e quelli dell'area di San Marco, perché servono ad assegnare
la zona, e i Paesi. Tutto il resto è inventato.
"""
import random
import sqlite3
from contextlib import closing
from pathlib import Path

DATABASE = Path(__file__).resolve().parent / "dati" / "recensioni.db"
VENEZIA, JESOLO = 187870, 580246

# zona: (località, primo e ultimo peso negli anni, peso dei mesi, luoghi con categoria ed eventuale codice)
ZONE = {
    "San Marco": (VENEZIA, 40, 10, [5, 7, 8, 9, 10, 9, 9, 10, 11, 10, 6, 5], [
        ("Piazza dei Segnaposto", "Points of Interest & Landmarks", 191175),
        ("Palazzo Immaginario", "Speciality Museums", 194251), ("Campanile Storto", "Historic Sites", 194332),
        ("Ponte dei Respiri", "Bridges", 191185), ("Museo della Prova", "Art Museums", 191184)]),
    "Resto della città": (VENEZIA, 45, 30, [5, 7, 8, 10, 10, 9, 9, 10, 11, 10, 6, 5], [
        ("Canale Piccolissimo", "Points of Interest & Landmarks", None), ("Teatro del Collaudo", "Theaters", None),
        ("Chiesa della Bozza", "Churches & Cathedrals", None), ("Bacaro Ipotetico", "Bars & Clubs", None),
        ("Libreria Asciutta", "Speciality & Gift Shops", None), ("Galleria Variabile", "Art Museums", None)]),
    "Tour e mezzi": (VENEZIA, 10, 45, [3, 5, 6, 9, 11, 11, 11, 11, 13, 11, 5, 4], [
        ("Giro a Piedi Inventato", "Walking Tours", None), ("Gondola Simulata", "Gondola Cruises", None),
        ("Battello Fittizio", "Ferries", None), ("Tour del Dato Mancante", "Food Tours", None),
        ("Laguna in Teoria", "Boat Tours", None)]),
    "Costa e terraferma": (JESOLO, 5, 15, [2, 1, 2, 4, 6, 14, 22, 32, 10, 3, 1, 3], [
        ("Spiaggia Apparente", "Beaches", None), ("Acquapark Inesistente", "Water Parks", None),
        ("Faro delle Bozze", "Lighthouses", None), ("Discoteca Alfa Beta", "Dance Clubs & Discos", None)]),
}
VUOTO = "Museo Senza Recensioni"
FUORI_ZONA = "Castello Fuori Zona"
PERSONE = 3200
COPIE = 15
ANNI = {2011: 1, 2012: 4, 2013: 5, 2014: 8, 2015: 14, 2016: 17, 2017: 14, 2018: 12, 2019: 10, 2020: 4, 2021: 4,
        2022: 6, 2023: 6, 2024: 2}
PROVENIENZE = {"Verona, Italy": 17, "Leeds, UK": 13, "Boston, MA": 14, "Lyon, France": 7, "Madrid, Spain": 4,
               "Berlin, Germany": 3, "Sao Paulo, SP": 4, "Oslo, Norway": 18, None: 20}


def genera(database):
    caso = random.Random(42)
    luoghi, recensioni, per_zona = [], [], {}

    def aggiungi(nome, categoria, localita, codice=None):
        id_ = codice or len(luoghi) + 1
        luoghi.append((id_, nome, localita, categoria, 100))
        return id_

    def recensione(luogo, utente, anno, mese, provenienza, copia=0):
        voto = caso.choices([1, 2, 3, 4, 5], [4, 4, 10, 27, 55])[0]
        recensioni.append((luogo, utente, provenienza, voto, "Titolo inventato", "Testo inventato.", anno, mese, copia))

    for zona, (localita, *_, voci) in ZONE.items():
        per_zona[zona] = [aggiungi(nome, categoria, localita, codice) for nome, categoria, codice in voci]
    aggiungi(VUOTO, "Art Museums", VENEZIA)
    recensione(aggiungi(FUORI_ZONA, "Castles", 0), "utente_inventato_fuori", 2019, 5, "Verona, Italy")

    primo, ultimo = min(ANNI), max(ANNI)
    for numero in range(PERSONE):
        anno = caso.choices(list(ANNI), ANNI.values())[0]
        passo = (anno - primo) / (ultimo - primo)
        zona = caso.choices(list(ZONE), [a + (b - a) * passo for _, a, b, *_ in ZONE.values()])[0]
        mese = caso.choices(range(1, 13), ZONE[zona][3])[0]
        provenienza = caso.choices(list(PROVENIENZE), PROVENIENZE.values())[0]
        scelti = caso.sample(per_zona[zona], caso.choice([1, 1, 2, 3]))
        if caso.random() < 0.15:
            scelti.append(caso.choice(per_zona[caso.choice([z for z in ZONE if z != zona])]))
        for luogo in scelti:
            recensione(luogo, f"utente_inventato_{numero:05d}", anno, mese, provenienza)
    for _ in range(COPIE):
        recensione(per_zona["Tour e mezzi"][0], "utente_inventato_copia", 2018, 6, "Verona, Italy", copia=1)
    recensione(per_zona["San Marco"][0], "utente_inventato_senza_data", None, None, "Verona, Italy")
    recensione(per_zona["San Marco"][0], None, 2018, 6, None)

    database = Path(database)
    database.parent.mkdir(parents=True, exist_ok=True)
    database.unlink(missing_ok=True)
    with closing(sqlite3.connect(database)) as db, db:
        db.execute("CREATE TABLE luoghi (id INTEGER PRIMARY KEY, nome TEXT, localita_id INTEGER, categoria TEXT, "
                   "recensioni_dichiarate INTEGER)")
        db.execute("CREATE TABLE recensioni (luogo_id INTEGER, utente TEXT, provenienza TEXT, voto INTEGER, "
                   "titolo TEXT, testo TEXT, anno_visita INTEGER, mese_visita INTEGER, copia INTEGER)")
        db.executemany("INSERT INTO luoghi VALUES (?, ?, ?, ?, ?)", luoghi)
        db.executemany("INSERT INTO recensioni VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", recensioni)


if __name__ == "__main__":
    genera(DATABASE)
    print(f"Creato {DATABASE}")
