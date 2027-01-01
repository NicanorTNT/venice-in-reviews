"""Frasi dell'infografica. I numeri vengono dai risultati; `verifica` ferma tutto se una conclusione non è più vera."""

SAN_MARCO, _, TOUR, COSTA = range(4)
ANNI = ("2012", "2019", "2023")
SEGNAPOSTO = ("__APERTURA__", "__SALTO__", "__CENTO__", "__TENUTA__", "__MAREA__", "__ITALIANI__")


def verifica(condizione, conclusione):
    if not condizione:
        raise ValueError(f"i dati non confermano più «{conclusione}»: aggiorna testi.py")


def intero(n):
    return f"{n:,.0f}".replace(",", ".")


def estate(mesi):
    return sum(mesi[5:8])


def frasi(r):
    anni = r["anni"]
    prima, meta, dopo = (len(anni[a]["meta"]) for a in ANNI)
    serie = {int(a): len(v["meta"]) for a, v in anni.items()}
    verifica(prima < meta < dopo and dopo > 5 * prima, "servono sempre più luoghi")

    fino_2018, dal_2021 = max(n for a, n in serie.items() if a <= 2018), min(n for a, n in serie.items() if a >= 2021)
    verifica(fino_2018 < 10 and serie[2020] > 1.7 * meta and dal_2021 > 2 * meta, "il salto arriva con la pandemia")

    marco, tour = ([anni[a]["zone"][z] for a in ANNI] for z in (SAN_MARCO, TOUR))
    verifica(marco[0] > marco[1] > marco[2] and tour[0] < tour[1] < tour[2] and tour[2] > 50, "dai palazzi ai tour")
    verifica(r["tour_e_altro"][0] > 3 * r["tour_e_altro"][1], "chi recensisce un tour scrive sempre meno di altro")

    for prova in ("senza_tour", "stesso_numero", "quarto", "tre_quarti"):
        a, b, c = (anni[x][prova] for x in ANNI)
        verifica(a < b < c and c > 3 * a, f"il risultato regge anche con la prova «{prova}»")

    nomi = list(r["mesi"])
    d_estate = [estate(r["mesi"][nomi[z]]) for z in (COSTA, SAN_MARCO)]
    verifica(d_estate[0] > 2 * d_estate[1], "la costa vive d'estate, Venezia tutto l'anno")

    italia = [r["paesi"][a]["Italia"] for a in ("2019", "2021", "2023")]
    america = [r["paesi"][a]["Stati Uniti"] for a in ("2019", "2023")]
    verifica(italia[1] > 45 and max(italia[0], italia[2]) < 20, "gli italiani pesano solo nella pandemia")
    verifica(america[1] > america[0] + 10, "gli americani pesano più di prima")
    return dict(zip(SEGNAPOSTO, (
        f"Nel 2012 metà delle recensioni sulla città e la sua costa riguardava {prima} luoghi. Nel 2023 ne servono "
        f"{dopo}.",
        f"Fino al 2018 bastavano al massimo {fino_2018} luoghi, nel 2019 erano {meta}. Con la pandemia diventano "
        f"{serie[2020]}, e dal 2021 non si scende più sotto {dal_2021}.",
        f"Su 100 recensioni del 2012, {marco[0]:.0f} riguardavano San Marco e {tour[0]:.0f} un tour o un mezzo. "
        f"Nel 2023 sono {marco[2]:.0f} e {tour[2]:.0f}. E chi recensisce un tour scrive sempre meno del resto: nel "
        f"2018-2019 lo faceva il {r['tour_e_altro'][0]:.0f}%, nel 2022-2023 il {r['tour_e_altro'][1]:.0f}%.",
        "Ho rifatto il conto in altri modi. I numeri cambiano, la direzione no.",
        f"Giugno, luglio e agosto raccolgono il {d_estate[0]:.0f}% delle recensioni sulla costa e il "
        f"{d_estate[1]:.0f}% di quelle su San Marco.",
        f"Erano il {italia[0]:.0f}% nel 2019 e tornano al {italia[2]:.0f}% nel 2023. Gli americani intanto passano dal "
        f"{america[0]:.0f}% al {america[1]:.0f}%.",
    ), strict=True))


def frasi_esempio(_):
    """Con dati inventati non c'è nessuna conclusione da trarre."""
    return dict.fromkeys(SEGNAPOSTO, "Con i dati reali qui compare un'osservazione.")
