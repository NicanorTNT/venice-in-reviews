"""Legge luoghi e recensioni dal database e assegna a ogni luogo una zona e un tipo, a ogni recensione un Paese.

Il database SQLite ha due tabelle, `luoghi` e `recensioni`. La colonna `copia` vale 1 quando la stessa
recensione compare già sotto un altro luogo, per esempio un tour e chi lo organizza: le copie non vengono lette.
"""
import csv
import re
import sqlite3
from pathlib import Path
from typing import NamedTuple

# Prima del 2012 le recensioni sono poche; il 2024 è incompleto perché la raccolta è finita all'inizio di giugno.
PRIMO_ANNO, ULTIMO_ANNO = 2012, 2023

SAN_MARCO, CITTA, TOUR, COSTA = ZONE = ["San Marco", "Resto della città", "Tour e mezzi", "Costa e terraferma"]
VENEZIA = "Venezia"  # in zone.csv: qui la zona dipende dal luogo, non dalla località
GIRI, ALTRO = "Tour e trasporti", "Natura e altro"
TIPI = ["Monumenti e piazze", "Chiese", "Musei", GIRI, "Eventi e spettacoli", "Shopping e locali",
        "Parchi e benessere", "Mare e spiagge", ALTRO]
# Se un luogo ha più categorie vale la più specifica: prima quelle in cima a questo elenco.
PRECEDENZA = ["Musei", "Chiese", "Parchi e benessere", "Mare e spiagge", GIRI, "Eventi e spettacoli",
              "Shopping e locali", "Monumenti e piazze", ALTRO]

ITALIA, ALTRI_PAESI, NON_INDICATO = "Italia", "Altri Paesi", "Non indicata"
PAESI = [ITALIA, "Regno Unito", "Stati Uniti", "Francia", "Spagna", "Germania", "Brasile", ALTRI_PAESI, NON_INDICATO]


class Luogo(NamedTuple):
    id: int
    nome: str
    tipo: str
    zona: str
    recensioni_dichiarate: int | None


class Recensione(NamedTuple):
    luogo: int
    utente: str | None
    anno: int | None
    mese: int | None
    voto: int
    paese: str

    @property
    def nel_periodo(self):
        return self.anno is not None and PRIMO_ANNO <= self.anno <= ULTIMO_ANNO


class Configurazione(NamedTuple):
    tipi: dict[str, str]
    correzioni: dict[int, str]
    zone: dict[int, str]
    san_marco: set[int]
    paesi: dict[str, str]


def leggi_config(cartella):
    """Legge le tabelle scritte a mano e controlla che usino solo tipi, zone e Paesi previsti."""
    def righe(nome):
        with open(Path(cartella) / nome, encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))

    config = Configurazione(
        {r["categoria_tripadvisor"]: r["tipo"] for r in righe("tipi.csv")},
        {int(r["codice"]): r["tipo"] for r in righe("correzioni.csv")},
        {int(r["codice_localita"]): r["zona"] for r in righe("zone.csv")},
        {int(r["codice"]) for r in righe("san_marco.csv")},
        {r["provenienza"]: r["paese"] for r in righe("paesi.csv")})
    sconosciuti = (set(config.tipi.values()) | set(config.correzioni.values())) - set(TIPI)
    sconosciuti |= set(config.zone.values()) - {VENEZIA, COSTA}
    sconosciuti |= set(config.paesi.values()) - set(PAESI)
    if sconosciuti:
        raise ValueError(f"tipi, zone o Paesi non previsti: {sorted(sconosciuti)}")
    return config


def tipo_luogo(categorie, tipi):
    """'Historic Sites - Castles' -> il tipo più specifico tra quelli delle categorie."""
    trovati = [tipi[c.strip()] for c in re.split(r"\s+-\s+", categorie or "") if c.strip() in tipi]
    return min(trovati, key=PRECEDENZA.index, default=ALTRO)


def zona_luogo(id_, localita, tipo, config):
    """I tour e i mezzi attraversano la città: non appartengono a un posto preciso, quindi hanno una zona loro."""
    if config.zone[localita] == COSTA:
        return COSTA
    if id_ in config.san_marco:
        return SAN_MARCO
    return TOUR if tipo == GIRI else CITTA


def paese(provenienza, paesi):
    """'Boston, MA' -> 'Stati Uniti'. Chi scrive solo una città poco nota o un testo libero resta non indicato."""
    if not provenienza:
        return NON_INDICATO
    parti = [p.strip() for p in provenienza.split(",")]
    # Alcune sigle, come SC, valgono per gli Stati Uniti e per il Brasile: decide la città.
    for chiave in (", ".join(parti[-2:]), parti[-1]):
        if chiave in paesi:
            return paesi[chiave]
    return ALTRI_PAESI if len(parti) > 1 else NON_INDICATO


def leggi(database, config):
    """Restituisce ({id: Luogo}, [Recensione]) per i luoghi delle località in config."""
    # Sola lettura: il database originale non può essere modificato per errore.
    connessione = sqlite3.connect(f"{Path(database).resolve().as_uri()}?mode=ro&immutable=1", uri=True)
    try:
        luoghi = {}
        for id_, nome, localita, categoria, dichiarate in connessione.execute(
                "SELECT id, nome, localita_id, categoria, recensioni_dichiarate FROM luoghi"):
            if localita in config.zone:
                tipo = config.correzioni.get(id_) or tipo_luogo(categoria, config.tipi)
                luoghi[id_] = Luogo(id_, nome, tipo, zona_luogo(id_, localita, tipo, config), dichiarate)
        noti = {p: paese(p, config.paesi) for p, in connessione.execute("SELECT DISTINCT provenienza FROM recensioni")}
        recensioni = [
            Recensione(*riga[:5], noti[riga[5]]) for riga in connessione.execute(
                "SELECT luogo_id, utente, anno_visita, mese_visita, voto, provenienza FROM recensioni WHERE copia = 0")
            if riga[0] in luoghi]
    finally:
        connessione.close()
    return luoghi, recensioni
