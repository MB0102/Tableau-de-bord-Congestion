# Tableau de bord — Coût du redispatching de RTE

Page statique (zéro CDN) qui chiffre ce que coûte à **RTE** le **redispatching** (modification du plan de production pour gérer les congestions du réseau de transport d'électricité en France) et montre le signal qui l'alimente : le prix de gros négatif les heures de forte production solaire.

Déployée sur GitHub Pages : **https://mb0102.github.io/Tableau-de-bord-Congestion/**

## Contenu

- **KPIs** : coût total du redispatch RTE 2024 (~150 M€, ~2 TWh, SDDR 2025), poste « mesures de fermeté dont redispatching et countertrading » de la CRE (65,9 M€ en 2023, 36,8 M€ en 2024, 99,6 M€ en 2025), projections SDDR 2035 (300-500 M€/an en stratégie de référence, ~3 Md€/an sans renforcement du réseau), heures à prix négatif sur la période affichée.
- **Graphiques principaux** (deux panneaux mono-axe, façon Tufte : barres depuis zéro, valeurs directes, hachures pour les projections) : coût des parades de congestion en M€/an (2023-2025 CRE + total RTE 2024 SDDR + projection 2035) et volume en TWh/an (écrêtement EnR + volume total RTE + projections 2035).
- **Signal prix** (données live [energy-charts](https://api.energy-charts.info), CC BY 4.0) : prix day-ahead France avec zoom au clic-glissé, heatmap jour × heure, profil horaire par année, prix par décile de production solaire, production EnR vs consommation.
- **À grain mensuel, à jour** (calculé en direct depuis prix DA FR 15 min + production horaire, de janv. 2023 à aujourd'hui) : heures de prix négatifs par mois, prix médian mensuel, part des heures de midi solaire (10h-15h UTC) à prix négatif. Les coûts de redispatch publiés ne sont annuels ; l'API RTE « Congestion » (pas 15 min) demande un jeton gratuit.
- **Contexte publié** : heures de prix négatifs par an (147 → 361 → 513 h, record 568 h au 08/10/2026) et modulation/écrêtement des EnR (0,5 → 1,5 → ~3 TWh).
- Tableau mensuel des prix sur la fenêtre affichée, export CSV, diagnostic des sources. Période par défaut : année 2026.

## Sources

- RTE, **SDDR 2025** : [fiche 12 (exploitation du système électrique)](https://assets.rte-france.com/prod/public/2025-03/2025-03-21-sddr-fiche-12-exploitation-du-systeme-electrique.pdf) (coût/volume redispatch 2024, projections 2035) et [fiche 10 (renforcement de la structure)](https://assets.rte-france.com/prod/public/2025-03/2025-03-07-sddr-fiche-10-renforcement-de-la-structure.pdf) (~3 Md€/an sans renforcement, répercussion dans le TURPE).
- CRE, rapports annuels art. 19§5 règlement (UE) 2019/943 : [28/03/2024](https://www.cre.fr/fileadmin/Documents/Rapports_et_etudes/2024/240328_Rapport_Utilisation_recettes_congestion_2023.pdf), [n°2025-01](https://www.cre.fr/fileadmin/Documents/Rapports_et_etudes/2025/250327_Rapport_Utilisation_recettes_congestion_2024.pdf), [n°2026-03](https://www.cre.fr/fileadmin/Documents/Rapports_et_etudes/2026/260407_Rapport_Utilisation_recettes_congestion_2025.pdf) ; [Éclairage n°2 — prix négatifs](https://www.cre.fr/fileadmin/Documents/Rapports_et_etudes/2026/Eclairage_2_Prix-negatifs.pdf).
- RTE, [bilan électrique 2025](https://assets.rte-france.com/prod/public/2026-03/Bilan-electrique-2025-rapport-complet_0.pdf) (modulation/écrêtement EnR, heures négatives).
- Redispatch détaillé (clé API gratuite) : [data.gouv.fr — API RTE « Congestion »](https://www.data.gouv.fr/datasets/congestion/) ([doc API](https://data.rte-france.com/documents/20182/224298/EN_GU_API_Congestion_v01.02.pdf)) et [ENTSO-E Transparency](https://transparency.entsoe.eu) zone `10YFR-RTE------C` (14.1.10 redispatch, 13.1.B countertrading, CC BY 4.0).
- Prix day-ahead et production : [api.energy-charts.info](https://api.energy-charts.info) (données SMARD/entsoe, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)).

## Fonctionnement technique

- `index.html` : page unique, aucun framework, SVG rendus en JS vanilla (infobulles, zoom clic-glissé, double-clic reset).
- `data/redispatch_fr.json` : chiffres publiés (RTE SDDR 2025, rapports CRE) avec leurs sources.
- `data/prix_da.json` : prix DA FR 15 min (fenêtre ~400 j) + horaire backfillé, production EnR/conso horaires (`enr_h`, [t, solaire GW, éolien GW, conso GW]), remplis automatiquement chaque nuit par `.github/workflows/update-data.yml` (`scripts/fetch_prix.py`, endpoint `/public_power?country=fr` en minuscules) ; la page tente aussi un fetch live energy-charts côté navigateur (cache localStorage 1 h).
- `.github/workflows/pages.yml` : déploiement GitHub Pages automatique à chaque push sur `main`.

<!-- v6 le 2026-12-16 : panneau "à grain mensuel, à jour" (heures < 0 / mois depuis 2023, prix médian mensuel, % midi solaire < 0), KPI 2026 à ce jour, période par défaut = 2026 ; v5 : deux graphiques redispatch mono-axe (Tufte), percentiles p1/p99, EnR réparés (country=fr + production_types) -->
