# Tableau de bord — Congestion du réseau électrique (France vs Allemagne vs UE)

Équivalent français et européen du graphique *Congestion management* du [dashboard Neon](https://neon.energy/en/dashboard/) (qui couvre l'Allemagne via SMARD / netztransparenz.de).

**Page publiée :** https://mb0102.github.io/Tableau-de-bord-Congestion/ (déploiement GitHub Pages automatique via `.github/workflows/pages.yml`).

## Ce que montre la page

Page statique **zéro CDN**, style inspiré de [Tableau-de-bord-TBx](../Tableau-de-bord-TBx) (index/pre) : serif, encre minimale, contrôles au fil de l'eau. Graphiques **SVG interactifs** générés en JS vanilla : infobulles au survol, **zoom au clic-gissé** (double-clic pour revenir), légendes cliquables, **sélecteur de période** (30 j / 90 j / 1 an / année civile / tout + dates libres) et granularité (15 min / horaire / jour), export CSV.

- **Prix day-ahead FR et DE-LU** (courbe, zone négative en rouge, min/max annotés)
- **Calendrier des prix** : carte thermique jour × heure (Europe/Paris), rouge = prix négatif
- **Profil horaire moyen par année** : déplacement du creux vers le milieu de journée solaire
- **Prix médian par décile de production solaire** : au-delà d'un seuil de GW solaire, le prix s'effondre
- **Mix EnR** : aires empilées solaire + éolien, ligne de consommation
- **Coûts de congestion comparés** FR / DE / UE par année (barres, sources en infobulle)
- **À retenir** : insights recalculés sur la période sélectionnée (heures négatives, heure médiane des négatifs, effet solaire, coûts)
- **Agrégats mensuels** FR (moy, min, max, heures < 0)

## Données

- `data/prix_da.json` : prix DA 15 min (fenêtre récente ~400 j) + horaires backfillés depuis 2023, zones FR et DE-LU, et production solaire/éolienne + consommation France — via [energy-charts.info](https://api.energy-charts.info) (`/price`, `/public_power`; données SMARD / Bundesnetzagentur, **CC BY 4.0**), collectés par `scripts/fetch_prix.py` (workflow `update-data.yml`, cron 2×/jour + auto-commit). La page recharge aussi ces séries **en direct** côté client (CORS ouvert) avec cache `localStorage` 1 h, donc elle fonctionne même avant le premier run du workflow.
- `data/couts_congestion.json` : coûts annuels FR / DE / UE et indicateurs publiés FR (heures négatives, écrêtement EnR, modulation, coûts, recettes de congestion), sources citées inline.
- `data/*.csv` : indicateurs annuels FR et comparatif des coûts (versions tabulaires).

## Sources principales

- Prix : [energy-charts.info](https://api.energy-charts.info) (SMARD / Bundesnetzagentur, CC BY 4.0) ; équivalent ENTSO-E pour la zone FR : [ENTSO-E Transparency Platform](https://transparency.entsoe.eu), zone `10YFR-RTE------C` (Redispatch 14.1.10, Countertrading 13.1.B, CC BY 4.0, API REST à jeton gratuit ou CSV File Library)
- France : [data.rte-france.com](https://data.rte-france.com/catalog), [analysesetdonnees.rte-france.com](https://analysesetdonnees.rte-france.com), [ODRÉ](https://opendata.reseaux-energies.fr), [CRE — rapport n°2026-03 recettes de congestion 2025](https://www.cre.fr/fileadmin/Documents/Rapports_et_etudes/2026/260407_Rapport_Utilisation_recettes_congestion_2025.pdf), [CRE — Éclairage n°2 prix négatifs](https://www.cre.fr/fileadmin/Documents/Rapports_et_etudes/2026/Eclairage_2_Prix-negatifs.pdf), [Bilan électrique RTE 2025](https://assets.rte-france.com/prod/public/pdf/web_download/public/2026-03/Bilan-electrique-2025-principaux-resultats.pdf)
- Allemagne : [SMARD](https://www.smard.de/en), [Bundestag hib 1210750](https://www.bundestag.de/presse/hib/kurzmeldungen-1210750) (Netzengpassmanagement : 3,3 Md€ 2023, 2,95 Md€ 2024, 3,08 Md€ 2025 / 30,3 TWh)
- UE : [ACER Monitoring Report 2026](https://www.acer.europa.eu/sites/default/files/documents/Publications/ACER-2026-Monitoring-Report-energy-infrastructure-development.pdf) (4,0 Md€ 2023 ; 4,3 Md€ / 60 TWh 2024 ; 5,4 Md€ / 70 TWh 2025)

## Limites

La France ne publie pas le détail ouvrage par ouvrage des mesures de redispatch (contrairement à netztransparenz.de en Allemagne) : les séries ENTSO-E zone FR et les bilans RTE/CRE sont agrégées. Les « recettes de congestion » (enchères d'interconnexions, ~2,05 Md€ en 2025) sont un indicateur frontière, distinct du coût des redispatch internes (~1,59 Md€ d'actions correctives en 2025).

## Développement local

Servir le dossier en HTTP (ex. `python -m http.server`) : la page lit `data/*.json` en same-origin et appelle energy-charts.info en direct. En `file://`, seuls les appels live fonctionnent.
