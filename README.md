# Torentje van Van Genk, Bergen op Zoom – FreeCAD-model

<a href="https://nelleke-3d-modelleke.github.io/stationsstraat-12/"><img src="https://raw.githubusercontent.com/nelleke-3d-modelleke/.github/main/profile/beeld/logo.png" align="right" width="130" alt="Nelleke 3D Modelleke"></a>

**[Vlieg rond dit model in je browser](https://nelleke-3d-modelleke.github.io/stationsstraat-12/)**

![Torentje van Van Genk](renders/geheel.png)

Dubbel woonhuis op de hoek van de Stationsstraat (12-12a) en de Wassenaarstraat (2) in Bergen op Zoom, bekend als het [torentje van Van Genk](https://willemvangenk.net/2019/11/18/grootouders/). Architect C.P. van Genk bouwde het in 1884 als zijn eigen huis, in neorenaissance met chaletstijl: een achtkante hoektoren met naaldspits, bogen met geel en rood steenmozaïek en sluitstenen met koppen. Rijksmonument 517145. Van Genk ontwierp later ook de [Sint-Catharinakapel](https://nelleke-3d-modelleke.github.io/sint-catharinakapel/). Het model toont de buitenkant zoals op foto's uit 2010, zonder reclame. Het interieur zit er niet in.

- `model/Stationsstraat_12.FCStd` – mm, x = oost, y = noord, z = 0 = NAP +6,16 m (straat), oorsprong = midden van de omtrek.
- `scripts/`: `bouw.sh`, `inkleuren.py`, `renders.sh`.

## Bronnen
Omschrijving in het Rijksmonumentenregister, foto's op Wikimedia Commons van Paul van Galen (1978) en J. de Koning (1996) voor de Rijksdienst voor het Cultureel Erfgoed, Michiel1972 (2010) en Sneeuwvlakte (2026), laserhoogte, luchtfoto's en gebouwenregister. De volledige lijst met makers, licenties en ophaaldatum staat in [`referentie/RECHTEN.md`](referentie/RECHTEN.md).

## Maten
- Gevels, toren en spits: vier foto's samen teruggerekend, 2 tot 5 pixels verschil. Dat is enkele centimeters.
- Omtrek: gebouwenregister (BAG). Helling en hoogte van het dak: laserhoogte (AHN).

## Aangenomen
- De achtergevel en de lage uitbouw van nummer 12: geen foto gevonden. Het register noemt daar rijen vensters met segmentbogen; aantal en maat zijn geschat.
- De winkelpui van nummer 12 volgt de foto uit 2010, zonder reclame. De verdeling van de ramen is vereenvoudigd.
- De koppen in de sluitstenen zijn vrij geboetseerd in drie soorten. In het echt kunnen ze meer van elkaar verschillen.
- Het patroon van het mozaïek volgt de foto's, het aantal stenen niet precies.
- De deuren en puien op de begane grond zijn zoals in 2010, niet zoals in 1996.
- Rolgordijnen, het verloop van stoep en fietspad en de diepte van de kozijnen.

## Licentie
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.nl): vrij te gebruiken en aan te passen met naamsvermelding (*nelleke-3d-modelleke*), niet commercieel. Gemaakt met hulp van Claude.

Uitgezonderd zijn gegevens van anderen, die hun eigen voorwaarden houden: hoogtekaart AHN en BAG (open data), luchtfoto's van Beeldmateriaal.nl via PDOK (CC BY 4.0, uitsnede) en buurpanden 3DBAG (CC BY 4.0, 3D geoinformation / 3DGI). Foto's van anderen zijn niet opgenomen.

## Bijwerken
Het FreeCAD-bestand in `model/` is de bron. Na een push leest GitHub het opnieuw in en werkt het de [pagina op de site](https://nelleke-3d-modelleke.github.io/stationsstraat-12/) bij. De beelden in `renders/` maak je zelf opnieuw met de [tooling](https://github.com/nelleke-3d-modelleke/tooling). Let op: `bouw` maakt het model opnieuw uit de scripts en overschrijft wijzigingen die met de hand in FreeCAD zijn gedaan.
