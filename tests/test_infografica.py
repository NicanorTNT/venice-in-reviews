import copy
import json
import re
from collections import Counter

import genera_dati
import pytest

from venezia import analisi, concentrazione, dati, infografica, testi


@pytest.fixture(scope="module")
def database(tmp_path_factory):
    percorso = tmp_path_factory.mktemp("esempio") / "recensioni.db"
    genera_dati.genera(percorso)
    return percorso


@pytest.fixture(scope="module")
def letti(database):
    return dati.leggi(database, dati.leggi_config(infografica.RADICE / "config"))


@pytest.fixture(scope="module")
def reali():
    return json.loads(analisi.RISULTATI.read_text(encoding="utf-8"))


def da(utente, id_, anno=2019):
    return dati.Recensione(id_, utente, anno, 5, 5, "Italia")


def test_luoghi_letti_con_zona_e_tipo(letti):
    luoghi = {x.nome: x for x in letti[0].values()}
    for zona, (*_, voci) in genera_dati.ZONE.items():
        assert all(luoghi[nome].zona == zona for nome, *_ in voci)
    assert luoghi["Palazzo Immaginario"].tipo == "Musei"
    assert luoghi["Gondola Simulata"].tipo == "Tour e trasporti"
    assert genera_dati.FUORI_ZONA not in luoghi


def test_copie_escluse(letti):
    assert not any(r.utente == "utente_inventato_copia" for r in letti[1])


def test_il_database_non_viene_modificato(database):
    prima = database.read_bytes()
    dati.leggi(database, dati.leggi_config(infografica.RADICE / "config"))
    assert database.read_bytes() == prima
    assert [f.name for f in database.parent.iterdir()] == [database.name]


def test_luoghi_necessari():
    conteggi = Counter({1: 40, 2: 10, 3: 30, 4: 20})
    assert concentrazione.luoghi_necessari(conteggi) == [(1, 40), (3, 30)]
    assert concentrazione.luoghi_necessari(conteggi, 0.4) == [(1, 40)]
    assert len(concentrazione.luoghi_necessari(conteggi, 1)) == 4
    # A parità di recensioni vale l'ordine dei codici.
    assert concentrazione.luoghi_necessari(Counter({9: 5, 2: 5})) == [(2, 5)]


def test_con_lo_stesso_numero_di_recensioni():
    conteggi = Counter(dict.fromkeys(range(10), 100))
    assert concentrazione.con_lo_stesso_numero(conteggi, 1000, prove=2) == 5
    assert 3.5 < concentrazione.con_lo_stesso_numero(conteggi, 300, prove=5) <= 5


def test_anche_altrove():
    luoghi = {i: dati.Luogo(i, "", "", zona, None) for i, zona in ((1, dati.SAN_MARCO), (2, dati.TOUR), (3, dati.TOUR))}
    recensioni = [da("a", 1), da("a", 2), da("b", 2), da("b", 3), da("c", 1), da("d", 2), da("d", 1, 2023), da(None, 2)]
    assert analisi.anche_altrove(recensioni, luoghi, dati.TOUR, (2018, 2019)) == 33.3


def test_i_nomi_pubblicati_sono_solo_quelli_previsti(reali):
    previsti = set(analisi.leggi_nomi(infografica.RADICE / "config").values()) | infografica.SENZA_NOME
    for anno in reali["anni"].values():
        assert {nome for nome, *_ in anno["meta"]} <= previsti


def test_i_pali_fanno_meta_delle_recensioni(reali):
    for anno in reali["anni"].values():
        quote = [q for *_, q in anno["meta"]]
        assert quote == sorted(quote, reverse=True)
        assert sum(quote) > 49 and sum(quote[:-1]) < 51
        assert min(quote) * anno["recensioni"] / 100 >= analisi.MINIMO
        assert sum(anno["zone"]) == pytest.approx(100, abs=0.3)
    assert sum(a["recensioni"] for a in reali["anni"].values()) == reali["recensioni"]


def test_pagina_pubblicata_aggiornata(reali):
    pagina = (infografica.RADICE / "docs" / "index.html").read_text(encoding="utf-8")
    assert pagina == infografica.crea(reali), "rigenera la pagina con: python -m venezia.infografica"
    assert pagina.count('style="--q:') == sum(len(reali["anni"][a]["meta"]) for a in testi.ANNI)


def test_pagina_senza_script_e_risorse_esterne(reali):
    assert not re.search(r'<script|(?:src|href)=(?!"data:image/svg\+xml,)|@import|url\(', infografica.crea(reali))


def test_esempio(database):
    risultati = analisi.analizza(database, infografica.RADICE / "config")
    pagina = infografica.crea(risultati, esempio=True)
    assert "Dati inventati" in pagina and not re.search(r"__[A-Z]+__", pagina)
    for vietato in ("utente_", "Testo inventato", "Gondola Simulata", "Leeds"):
        assert vietato not in pagina + json.dumps(risultati)


def test_su_cento():
    assert infografica.su_cento([39.5, 51.7, 6.6, 2.1]) == [39, 52, 7, 2]
    assert sum(infografica.su_cento([33.3, 33.3, 33.3])) == 100


def test_una_conclusione_falsa_ferma_la_pagina(reali):
    cambiati = copy.deepcopy(reali)
    cambiati["anni"]["2023"]["senza_tour"] = 4
    with pytest.raises(ValueError, match="senza_tour"):
        testi.frasi(cambiati)


def test_riempi_non_tocca_i_testi_inseriti():
    assert infografica.riempi("__A__ __B__", {"__A__": "scrivo __B__", "__B__": "fine"}) == "scrivo __B__ fine"
    with pytest.raises(ValueError, match="__B__"):
        infografica.riempi("__A__ __B__", {"__A__": ""})
