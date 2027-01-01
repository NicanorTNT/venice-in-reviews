# Quanti luoghi fanno Venezia?

Nel 2012 metà delle recensioni TripAdvisor su Venezia e la sua costa riguardava 4 luoghi. Nel 2019 ne servivano 14, nel 2023 ne servono 34. Questa infografica racconta come ci si è arrivati, con 355.254 recensioni di attrazioni, tour e servizi.

![Ogni palo è un luogo: 4 nel 2012, 14 nel 2019, 34 nel 2023](docs/immagini/pali.jpg)

La pagina è [docs/index.html](docs/index.html): un unico file, da scaricare e aprire nel browser. Funziona anche offline e senza JavaScript.

## The story, in English

It started with a simple question: how many places does it take to make Venice?

I had more than 630,000 rows of TripAdvisor reviews, collected in May and June 2024. Many were the same review read more than once. Then one number looked wrong: a free walking tour had 16,575 reviews in my old database, while TripAdvisor showed 8,005. Half of them were about the Peggy Guggenheim Collection, saved under the wrong name. I went back to the raw files, fixed the mix-ups and checked every total against the one TripAdvisor showed. That left 381,462 reviews, 355,254 of them for visits between 2012 and 2023.

Then I counted. In 2012, four places were enough to cover half of the reviews: the Grand Canal, St Mark's Square, the Basilica and the Doge's Palace. In 2019 it took 14 places. In 2023 it took 34, and most of them were tours.

I tried to prove myself wrong. I took the tours out, I gave every year the same number of reviews, I counted a quarter and three quarters instead of half. The numbers changed, the direction did not.

Reviews are not visits. A tour guide can ask for a review; a square cannot. So this is not proof that people stopped going to St Mark's. It is the trail Venice's reviewers left behind.

*The page shows totals only: no reviews, no users, and tour operators are not named.*

## Risultati

I luoghi sono divisi in quattro zone: **San Marco** (la piazza e gli edifici che vi si affacciano), il **resto della città**, **tour e mezzi**, che non hanno un posto fisso, e **costa e terraferma** (Jesolo, Chioggia, Mira e dintorni).

![Luoghi necessari anno per anno, e zone su 100 recensioni](docs/immagini/anni.jpg)

- **Il salto arriva con la pandemia.** Fino al 2018 bastano al massimo 9 luoghi, nel 2019 sono 14, nel 2020 27. Dal 2021 non si scende più sotto 34.
- **I tour superano tutto il resto.** Passano dal 7% delle recensioni del 2012 al 31% del 2019 e al 61% del 2023. San Marco scende dal 40% al 25% e poi al 7%.
- **Chi recensisce un tour scrive sempre meno del resto.** Nel 2018-2019 il 18% recensiva anche un'altra zona, nel 2022-2023 il 5%.
- **Venezia tutto l'anno, la costa d'estate.** Giugno, luglio e agosto valgono il 69% delle recensioni sulla costa e il 29% di quelle su San Marco.
- **Nel 2021 quasi metà di chi scrive è italiano.** È il 48% di chi indica la provenienza, contro il 17% del 2019 e il 18% del 2023.

### Il risultato regge?

Quanti luoghi servono, cambiando il modo di contare:

| Prova | 2012 | 2019 | 2023 |
|---|---:|---:|---:|
| Metà delle recensioni | 4 | 14 | 34 |
| Senza tour e mezzi | 4 | 6 | 30 |
| Con 6.548 recensioni estratte a caso per ogni anno (media di 50 estrazioni) | 4 | 14 | 34 |
| Un quarto delle recensioni | 2 | 4 | 7 |
| Tre quarti delle recensioni | 14 | 59 | 135 |

6.548 sono le recensioni del 2021, l'anno che ne ha meno. Senza i tour l'aumento c'è lo stesso, ma quasi tutto dopo il 2019.

## Scelte sui dati

- **Luoghi scambiati.** Una parte delle recensioni della Collezione Guggenheim era registrata sotto un tour gratuito. L'ho riportata al luogo giusto: ora i due totali distano da quelli di TripAdvisor di 10 recensioni e di 1.
- **Recensioni ripetute.** TripAdvisor mostra la stessa recensione sotto un tour e sotto chi lo organizza. 24.863 recensioni comparivano così una seconda volta: contano una volta sola, dove le recensioni sono di più.
- **Zone.** Dipendono dalla [località](config/zone.csv), da un [elenco](config/san_marco.csv) di luoghi dell'area di San Marco e dal tipo, che riconosce tour e mezzi.
- **Tipi.** Le categorie TripAdvisor sono ricondotte a 9 tipi con una [tabella](config/tipi.csv). Per alcuni luoghi la categoria era fuorviante e il tipo è [corretto a mano](config/correzioni.csv): il Canal Grande, per esempio, risultava tra gli specchi d'acqua.
- **Provenienze.** I profili indicano città, stati o sigle, ricondotti ai Paesi con una [tabella](config/paesi.csv). Alcune sigle, come SC, valgono sia per gli Stati Uniti sia per il Brasile: decide la città.
- **Periodo.** L'analisi usa le 355.254 recensioni di visite tra il 2012 e il 2023. Il 2024 è escluso perché la raccolta è finita all'inizio di giugno.
- **Nomi.** L'infografica nomina solo i luoghi in un [elenco scritto a mano](config/nomi.csv). I tour non sono nominati, perché a volte chi li organizza è una singola persona.

## Come funziona

| File | Cosa fa |
|---|---|
| [dati.py](venezia/dati.py) | Legge il database SQLite e assegna zona, tipo e Paese |
| [concentrazione.py](venezia/concentrazione.py) | Conta i luoghi necessari e ripete il conto su campioni della stessa grandezza |
| [analisi.py](venezia/analisi.py) | Riduce le recensioni ai totali in [risultati/venezia.json](risultati/venezia.json) |
| [testi.py](venezia/testi.py) | Scrive le frasi con i numeri calcolati e si ferma se una conclusione non è più vera |
| [infografica.py](venezia/infografica.py) | Disegna la pagina dai totali e dai file in [web](web) |

La pagina pubblicata si rigenera dai totali, senza le recensioni:

```
python -m venezia.infografica
```

## Provare il codice con dati inventati

I totali non si possono ricalcolare, perché le recensioni reali non sono incluse. Si può però vedere tutto il codice in funzione con luoghi, utenti e recensioni **inventati**. Serve Python 3.11 o successivo:

```
pip install -r requirements.txt
python esempio/genera_dati.py
python -m venezia.infografica --esempio
python -m pytest
```

Il risultato è in `esempio/dati/index.html`. La pagina pubblicata non cambia.

## Dati, diritti e privacy

- Le recensioni sono state raccolte da TripAdvisor tra maggio e giugno 2024. I termini del sito non permettono di raccoglierle in automatico né di ridistribuirle senza autorizzazione, quindi **qui non ci sono** né i dati né gli script di raccolta.
- Dei dati reali restano solo i totali, le tabelle di configurazione e i nomi dei luoghi che vi compaiono. Nessun totale di un singolo luogo riguarda meno di 10 recensioni.
- Il progetto non ha alcun legame con TripAdvisor.

## Limiti

- Una recensione non è una visita: chi recensisce non rappresenta tutti i turisti.
- Il numero di recensioni dipende anche da quanto si usa TripAdvisor e da chi invita a scriverne. Chi organizza tour può farlo, una piazza no.
- La provenienza manca nel 14% delle recensioni del 2012 e nel 49% di quelle del 2023: gli ultimi anni sono meno sicuri.
- Per i luoghi di Murano, Burano e Torcello non sono state raccolte quasi recensioni.
- Per 17.872 recensioni manca la data della visita: non sono contate.
- La lingua non è analizzata, perché molti testi raccolti erano già tradotti da TripAdvisor.
- Le pagine TripAdvisor di ristoranti e hotel non sono comprese.
- La raccolta è del 2024: i luoghi e i tour chiusi prima possono mancare, e i primi anni sembrare un po' più concentrati di com'erano.

## Licenza

Il codice è distribuito con [licenza MIT](LICENSE). La licenza non riguarda i dati di TripAdvisor.
