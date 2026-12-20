# Hjemmesentral

Familietavle for iPad: klokke, ukens huskelapp, handleliste, vær for Bodø, nyheter (VG, Avisa Nordland, NRK, TV 2), lekser og Evas blodsukker fra Nightscout.

## Slik henger det sammen

| Del | Kilde | Oppdateres |
|---|---|---|
| Blodsukker | Nightscout, hentet direkte av siden | hvert 2. minutt |
| Vær og nyheter | `data/feed.json`, skrevet av GitHub Actions (`scripts/hent.py`) | hver time |
| Lekser | `data/lekser.json`, oppdatert fra bilde av ukeplanen | én gang i uka |
| Huskelapp og handleliste | lagres bare på iPaden | når du skriver |

Nightscout-adresse og token ligger **bare** på iPaden (⚙︎ på blodsukkerkortet), aldri i dette repoet.

## Oppsett på iPaden

1. Åpne siden i Safari, trykk Del › Legg til på Hjem-skjerm, og start den derfra (fullskjerm).
2. Trykk ⚙︎ og legg inn Nightscout-adresse og et token med kun lesetilgang.
3. Innstillinger › Skjerm og lysstyrke › Autolås › Aldri. Ha iPaden på lader.

Tavla er ikke en alarm. Varsler på telefon og i Evas egen app er det dere stoler på.
