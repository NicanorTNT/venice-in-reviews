import pytest

from venezia.analisi import RADICE
from venezia.dati import (
    ALTRI_PAESI,
    COSTA,
    GIRI,
    NON_INDICATO,
    PRECEDENZA,
    TIPI,
    Configurazione,
    leggi_config,
    paese,
    tipo_luogo,
    zona_luogo,
)


def scrivi_config(cartella, tipi="Castles,Musei", zone="1,Prova,Venezia", paesi="UK,Regno Unito"):
    for nome, testo in {
        "tipi": f"categoria_tripadvisor,tipo\n{tipi}\n", "zone": f"codice_localita,localita,zona\n{zone}\n",
        "paesi": f"provenienza,paese\n{paesi}\n", "correzioni": "codice,nome,tipo\n", "san_marco": "codice,nome\n",
    }.items():
        (cartella / f"{nome}.csv").write_text(testo, encoding="utf-8")


def test_vince_il_tipo_piu_specifico():
    tipi = {"Historic Sites": "Monumenti e piazze", "Speciality Museums": "Musei"}
    assert tipo_luogo("Historic Sites - Speciality Museums", tipi) == "Musei"
    assert tipo_luogo("Mai vista - Historic Sites ", tipi) == "Monumenti e piazze"
    assert tipo_luogo("Mai vista", tipi) == tipo_luogo(None, tipi) == "Natura e altro"


def test_zona():
    config = Configurazione({}, {}, {1: "Venezia", 2: COSTA}, {10, 11}, {})
    assert zona_luogo(10, 1, "Musei", config) == "San Marco"
    assert zona_luogo(12, 1, "Musei", config) == "Resto della città"
    assert zona_luogo(12, 1, GIRI, config) == "Tour e mezzi"
    assert zona_luogo(12, 2, GIRI, config) == COSTA


@pytest.mark.parametrize("testo, atteso", [
    ("Venice, Italy", "Italia"), ("Boston, MA", "Stati Uniti"), ("New York", "Stati Uniti"),
    ("Greenville, SC", "Stati Uniti"), ("Florianopolis, SC", "Brasile"), ("Curitiba, PR", "Brasile"),
    ("Oslo, Norway", ALTRI_PAESI), ("Japan", ALTRI_PAESI), ("Posto Qualunque", NON_INDICATO), (None, NON_INDICATO),
])
def test_paese(testo, atteso):
    assert paese(testo, leggi_config(RADICE / "config").paesi) == atteso


def test_configurazione_reale_valida():
    config = leggi_config(RADICE / "config")
    assert set(config.zone.values()) == {"Venezia", COSTA}
    assert set(PRECEDENZA) == set(TIPI)
    assert len(config.tipi) > 100 and len(config.san_marco) > 10


@pytest.mark.parametrize("errore", [{"tipi": "Castles,Castelli"}, {"zone": "1,Prova,Montagna"}, {"paesi": "UK,Marte"}])
def test_voci_sconosciute_rifiutate(tmp_path, errore):
    scrivi_config(tmp_path)
    assert leggi_config(tmp_path).tipi == {"Castles": "Musei"}
    scrivi_config(tmp_path, **errore)
    with pytest.raises(ValueError, match=next(iter(errore.values())).split(",")[-1]):
        leggi_config(tmp_path)
