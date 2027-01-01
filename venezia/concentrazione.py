"""Quanti luoghi servono, partendo dai più recensiti, per arrivare a metà delle recensioni."""
from collections import Counter, defaultdict

import numpy as np

META = 0.5
PROVE = 50


def per_anno(recensioni):
    """{anno: Counter dei luoghi}"""
    anni = defaultdict(Counter)
    for r in recensioni:
        anni[r.anno][r.luogo] += 1
    return dict(sorted(anni.items()))


def luoghi_necessari(conteggi, quota=META):
    """I luoghi più recensiti che insieme raggiungono la quota: [(luogo, recensioni)]."""
    obiettivo, somma, scelti = quota * sum(conteggi.values()), 0, []
    # A parità di recensioni decide il codice, così il risultato è sempre lo stesso.
    for luogo, n in sorted(conteggi.items(), key=lambda x: (-x[1], x[0])):
        if somma >= obiettivo:
            break
        scelti.append((luogo, n))
        somma += n
    return scelti


def con_lo_stesso_numero(conteggi, quante, prove=PROVE):
    """Come `luoghi_necessari`, ma su `quante` recensioni estratte a caso: la media di più estrazioni.

    Serve a escludere che il risultato dipenda da quante recensioni ha un anno.
    """
    casuale = np.random.default_rng(1)
    luoghi = np.repeat(np.array(sorted(conteggi)), [conteggi[x] for x in sorted(conteggi)])
    estratti = (Counter(casuale.choice(luoghi, quante, replace=False).tolist()) for _ in range(prove))
    return sum(len(luoghi_necessari(c)) for c in estratti) / prove
