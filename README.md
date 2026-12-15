# Tableau de bord Congestion — France

Page statique (zéro CDN, JS vanilla, SVG interactifs) focalisée sur la **gestion de la congestion du réseau électrique français** : prix day-ahead et heures à prix négatifs, lien avec la production solaire, production EnR et consommation, et coûts / recettes de congestion publiés par la CRE et RTE.

**En ligne :** https://mb0102.github.io/Tableau-de-bord-Congestion/

## Contenu de la page

- Sélecteur de période (30 j, 90 j, 1 an, années 2023 à 2026, tout, dates libres), granularité 15 min / horaire / jour, export CSV. Zoom au clic-glissé sur les courbes, double-clic pour revenir, infobulles au survol, légendes cliquables.
- Prix day-ahead France (zone rouge sous zéro), heatmap jour × heure, profil horaire moyen par année, prix médian par décile de production solaire, mix solaire + éolien + consommation.
- Indicateurs publiés : heures à prix négatifs par année, volume de modulation/écrêtement des EnR, recettes et coûts de congestion (art. 19 du règlement (UE) 2019/943, frontières UE), détail 2025 (postes de coûts, recettes par frontière).
- Section « À retenir » recalculée à chaque changement de période, KPIs, tableau mensuel, diagnostic des sources.

## Données

- `data/prix_da.json` : prix DA FR (15 min récent + horaire historique backfillé vers 2023) et production EnR / consommation FR, collectés automatiquement par `scripts/fetch_prix.py` via l'API [energy-charts.info](https://api.energy-charts.info) (données SMARD / Bundesnetzagentur, licence CC BY 4.0) dans le workflow `.github/workflows/update-data.yml` (cron + commit auto). La page recharge aussi les données en direct côté client, avec cache `localStorage` d'1 h.
- `data/congestion_fr.json` et `data/congestion-france.csv` : chiffres publiés (CRE, RTE), édités à la main. Voir le champ `sources` du JSON pour les liens exacts.
- Détail redispatch / countertrading ouvrage par ouvrage : [ENTSO-E Transparency Platform](https://transparency.entsoe.eu), zone `10YFR-RTE------C` (CC BY 4.0), [data.rte-france.com](https://data.rte-france.com/catalog) et le [dataset « Congestion » sur data.gouv.fr](https://www.data.gouv.fr/datasets/congestion/).

## Développement local

Servir le dépôt en HTTP (ex. `python3 -m http.server`) puis ouvrir `index.html`. Ne pas ouvrir la page en `file://` : les `fetch` same-origin échouent (voir la section « Diagnostic des sources » de la page).

## Licence des données

Prix et production : SMARD / Bundesnetzagentur via energy-charts.info, CC BY 4.0. Coûts et recettes de congestion : rapports publics de la CRE (art. 19§5 du règlement (UE) 2019/943). Heures à prix négatifs et modulation EnR : CRE et RTE (bilans et baromètres publics).
