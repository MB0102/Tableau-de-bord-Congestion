# Tableau de bord — Congestion du réseau électrique français

Équivalent français du graphique *Congestion management* du [dashboard de Neon](https://neon.energy/en/dashboard/) (qui couvre l'Allemagne via SMARD / netztransparenz.de). Page statique de style Tufte (tufte-css) : `index.html`.

## Contenu

- `index.html` — page du tableau de bord (ouvrir directement, ou activer GitHub Pages sur la branche `main` pour la servir en ligne)
- `charts/*.svg` — graphiques SVG statiques (style Tufte : axes à cadre de plage, étiquettes directes, encre minimale)
- `data/congestion-france.csv` — indicateurs annuels France 2023-2025
- `data/couts-congestion-comparatif.csv` — coûts des actions correctives FR / DE / UE
- `assets/tufte.css` — feuille de style tufte-css (MIT)

## Indicateurs (France)

| Année | Heures à prix négatif | Puissance EnR écrêtée (moy.) | Modulation EnR | Ordres de sauvegarde RTE | Coûts actions correctives | Recettes congestion frontières UE |
|---|---|---|---|---|---|---|
| 2023 | 147 h | 3,7 GW | — | — | — | — |
| 2024 | 352 h | 4,3 GW | 1,5 TWh | 8 GWh | — | — |
| 2025 | 513 h | 5,2 GW | 3,0 TWh | 100 GWh | 1 590,5 M€ | 2 050,3 M€ |

## Sources

- RTE : bilans électriques, bilans de sûreté, [portail data](https://data.rte-france.com/catalog), [analysesetdonnees.rte-france.com](https://analysesetdonnees.rte-france.com)
- CRE : [rapport n°2026-03 sur les recettes de congestion](https://www.cre.fr/fileadmin/Documents/Rapports_et_etudes/2026/260407_Rapport_Utilisation_recettes_congestion_2025.pdf), [Éclairage n°2 prix négatifs](https://www.cre.fr/fileadmin/Documents/Rapports_et_etudes/2026/Eclairage_2_Prix-negatifs.pdf)
- ACER : [Monitoring Report 2026 — energy infrastructure](https://www.acer.europa.eu/sites/default/files/documents/Publications/ACER-2026-Monitoring-Report-energy-infrastructure-development.pdf) (UE : 60 TWh / 4,3 Md€ en 2024 ; 70 TWh / 5,4 Md€ en 2025)
- Allemagne (référence Neon) : [SMARD](https://www.smard.de/en) / Bundesnetzagentur — Netzengpassmanagement 2,95 Md€ (2024), 3,07 Md€ (2025)
- Série détaillée au pas 15 min pour la France : [ENTSO-E Transparency Platform](https://transparency.entsoe.eu), zone `10YFR-RTE------C`, items Redispatch [14.1.10] et Countertrading [13.1.B], licence CC BY 4.0 (API REST avec jeton gratuit, ou CSV File Library)

## Limites

La France ne publie pas le détail ouvrage par ouvrage des mesures de redispatch (contrairement à netztransparenz.de en Allemagne) : les données ENTSO-E zone FR et les bilans RTE/CRE sont agrégées. Les « recettes de congestion » sont les enchères d'interconnexions (indicateur frontière), distinctes du coût des redispatch internes.
