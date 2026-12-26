# Plan d'implémentation — Parcours élargi de l'Atelier (v1.6.0)

- **Source de vérité** : `docs/superpowers/specs/2026-12-25-parcours-elargi-design.md` (approuvé par l'utilisateur).
- **Objectif** : passer le Questlog de 9 chapitres / 60 quêtes à **16 chapitres / 163 quêtes** en préservant intégralement les 60 quêtes et 9 chapitres existants, puis livrer la **v1.6.0** (overrides, manifest, Setup, site, README).
- **Hors périmètre** : Beyond Depth, `AtelierDesSaisons-Server-v1.5.0.zip` et son `.sha256`, VeryCloud, `tools/build_server_pack.py`, versions Minecraft/NeoForge et mods.

## Architecture

Tout le contenu Questlog est généré par `build_questlog()` dans `tools/build_overrides.py` via des appels `quest(...)` et des helpers d'objectifs. On conserve les 9 tuples de chapitres et les 60 appels existants inchangés ; on ajoute :

1. 7 tuples de chapitres (`order` 9 à 15) et 6 helpers (`obj_kill`, `obj_visit_biome`, `obj_visit_structure`, `obj_stat`, `req_quests`, `obj_obtain`/`obj_craft`/`obj_breed`/`obj_dim` existants réutilisés).
2. 31 appels `quest(...)` à la suite des blocs existants de 8 chapitres.
3. 72 appels `quest(...)` dans 7 nouveaux blocs de chapitres.
4. Les descriptions françaises sont rédigées à partir du titre, des objectifs et de la colonne « Lien / note ».

Le pipeline existant fait le reste : `build_overrides.py` régénère `pack_overrides/` (suppression puis réécriture de `config/questlog`), `publish_pack.py` construit et upload l'archive d'overrides + le manifest, `build_exe.ps1` produit l'exécutable PyInstaller.

## Tâches

### Tâche 1 — Sauvegarde de référence et helpers/chapitres

- **Fichiers** : `tools/build_overrides.py`, sauvegarde temporaire de `pack_overrides/config/questlog` dans `C:\Users\El Hadji\AppData\Local\Temp\opencode\questlog_baseline_v151`.
- Copier la baseline actuelle (60 quêtes, 9 chapitres) avant toute régénération.
- Dans `build_questlog()` :
  - mettre à jour la docstring (« 16 chapitres et 163 quêtes ») ;
  - ajouter les 7 chapitres à la suite de `navigation` :

```python
("quotidien", "Quotidien & confort", "comforts:hammock_white", 9, False),
("metiers", "Métiers & artisanat", "chipped:alchemy_bench", 10, False),
("batisseurs", "Bâtisseurs", "constructionwand:diamond_wand", 11, False),
("explorateurs", "Explorateurs", "explorerscompass:explorerscompass", 12, False),
("profondeurs", "Profondeurs", "spelunkery:depth_gauge", 13, False),
("armurerie", "Armurerie", "simplyswords:diamond_claymore", 14, False),
("boss", "Boss & légendes", "born_in_chaos_v1:lord_pumpkinheads_lamp", 15, False),
```

  - ajouter les helpers après `req_quest` :

```python
def req_quests(*qids: str) -> list[dict]:
    return [req_quest(qid) for qid in qids]

def obj_kill(entity: str, label: str, icon: str, count: int = 1) -> dict:
    return {
        "type": "questlog:entity_kill",
        "entity": entity,
        "required_amount": count,
        "display": {"name": label, "icon": {"item": icon}, "translatable": False},
    }

def obj_visit_biome(biome: str, label: str, icon: str) -> dict:
    return {
        "type": "questlog:visit_biome",
        "biome": biome,
        "required_amount": 1,
        "display": {"name": label, "icon": {"item": icon}, "translatable": False},
    }

def obj_visit_structure(structure: str, label: str, icon: str) -> dict:
    return {
        "type": "questlog:visit_structure",
        "structure": structure,
        "required_amount": 1,
        "display": {"name": label, "icon": {"item": icon}, "translatable": False},
    }

def obj_stat(stat: str, label: str, icon: str, count: int = 1,
             retroactive: bool = True) -> dict:
    return {
        "type": "questlog:stat",
        "stat": stat,
        "retroactive": retroactive,
        "required_amount": count,
        "display": {"name": label, "icon": {"item": icon}, "translatable": False},
    }
```

- **Vérification** : `python -c "import ast; ast.parse(open('tools/build_overrides.py', encoding='utf-8').read())"` sans erreur.

### Tâche 2 — Extensions des 8 chapitres existants (31 quêtes)

- **Fichier** : `tools/build_overrides.py` dans `build_questlog()`.
- Après le dernier appel de chaque chapitre existant, ajouter les quêtes des sections 7.1 à 7.8 du design :
  - `eau_pure` : `e07_source` (ordre 7).
  - `cuisine` : `c09_boulangerie` … `c12_douceurs_verger` (ordres 9–12).
  - `ferme_saisons` : `f08_pressoir` … `f11_potager` (ordres 8–11).
  - `compagnons` : `a06_oiseaux` … `a11_menagerie` (ordres 6–11).
  - `create` : `cr08_fer_industriel` … `cr13_railways` (ordres 8–13).
  - `magie` : `m07_alchimie` … `m11_mithril_boussole` (ordres 7–11).
  - `au_dela` : `x07_netherite_avancee`, `x08_netherite_fer_or` (ordres 7–8).
  - `navigation` : `n09_boussoles`, `n10_flottille`, `n11_altimetre` (ordres 9–11).
- Respect strict pour chaque quête : titre, icône d'objectif/libellé/cible/nombre, prérequis multiples via `req_quests(...)`, récompenses XP/item, `retroactive=True` sur les 3 objectifs `S`, aucun objectif `F` sur `scarecrow`/`globe`.
- Icône de quête : reprendre l'icône du premier objectif (item valide) ou un item thématique vérifié.
- Rédiger 2–4 phrases françaises par description à partir du titre, des objectifs et de la note.

### Tâche 3 — Nouveaux chapitres (72 quêtes)

- **Fichier** : `tools/build_overrides.py`, à la suite du bloc `navigation`.
- Ajouter les blocs `quotidien` (10), `metiers` (12), `batisseurs` (9), `explorateurs` (9), `profondeurs` (8), `armurerie` (9), `boss` (15), en suivant les tableaux 8.1 à 8.7 du design.
- Première quête de chaque nouveau chapitre à `order=1` (le helper `quest()` met alors `toast_on_unlock=True`), suivantes `toast_on_unlock=False`.
- Vérifier les prérequis inter-chapitres (ex. `ar07_abyssal` dépend de `ar06_diamant`, `ex07_oceans` ; `bo15_legende` dépend des cinq capstones).

### Tâche 4 — Validation statique complète

- **Script temporaire** : `C:\Users\El Hadji\AppData\Local\Temp\opencode\validate_questlog_v160.py` (non commité).
- Régénérer : `python tools/build_overrides.py`.
- Contrôles :
  1. 16 chapitres, 163 quêtes, IDs uniques, 7 nouveaux chapitres `hidden:false`, `order` 9–15.
  2. Baseline vs généré : les 60 quêtes existantes et 9 chapitres existants sont **identiques** (octets ou JSON).
  3. `sort_order` contigu 1..N par chapitre ; prérequis existants ; aucun cycle (Kahn) ; `chapter` valide.
  4. Objectifs : types supportés, `required_amount >= 1`, `display.name` non vide, `display.icon.item` valide, `translatable:false`.
  5. IDs moddés présents dans `mods_index.pkl` (items/blocks/entities/structures/biomes) ou vanilla 1.21.1 valides.
  6. `visit_biome`/`visit_structure` : IDs bruts sans `#`.
  7. 3 objectifs `stat` avec `"retroactive": true` explicite ; aucun `retroactive:false`.
  8. Recettes `F` : type standard (`crafting_shaped`, `crafting_shapeless`, `smelting`, `blasting`), pas de dépendance circulaire ; `scarecrow` et `globe` absents des cibles `F`.
  9. Récompenses uniquement `questlog:experience` et `questlog:item`.
- Corriger toute erreur avant de continuer.

### Tâche 5 — Validation serveur dédié

- Préparer une copie de test (ex. `build/server_test_questlog`) ou remplacer temporairement `config/questlog` dans une copie du pack serveur v1.5.0 ; **ne pas modifier** `dist/AtelierDesSaisons-Server-v1.5.0.zip`.
- Lancer Java 21 avec `@libraries/net/neoforged/neoforge/21.1.268/win_args.txt nogui`.
- Attendre `Done (...)`, vérifier dans `logs/latest.log` :
  - `Loaded 163 quests and 16 chapters from config.` ;
  - zéro `QUESTLOG ERROR` / `Broken Quest`.
- Envoyer `questlog reload` sur l'entrée standard, vérifier l'absence d'erreur, puis `stop` et attendre l'arrêt propre.
- Comparer l'absence de régression critique (0 crash lié Questlog).

### Tâche 6 — Version v1.6.0 et publication des overrides

- Bumper `APP_VERSION = "1.6.0"` et `PACK_VERSION = "1.6.0"` dans `app/sources.py`.
- Bumper `PACK_VERSION = "1.6.0"` dans `tools/publish_pack.py`.
- Régénérer les overrides : `python tools/build_overrides.py`.
- Publier : `python tools/publish_pack.py --workers 5` (réutilise les assets mods inchangés, upload le nouvel `ads_overrides_<sha12>.zip` et réécrit `pack/manifest.json` en 1.6.0).
- Vérifier via API GitHub : nouvel asset overrides présent, taille/sha256 conformes au manifest, `pack_version` 1.6.0, 203 fichiers mods, asset `ads_overrides_21a653425d83.zip` et assets serveur v1.5.0 toujours présents.

### Tâche 7 — Setup v1.6.0 et release GitHub

- Construire : `powershell -ExecutionPolicy Bypass -File tools/build_exe.ps1`.
- Vérifier `dist/AtelierDesSaisons.exe --version` → `Atelier des Saisons 1.6.0 — pack 1.6.0`.
- Copier `dist/AtelierDesSaisons.exe` → `dist/AtelierDesSaisons-Setup.exe` et produire `dist/AtelierDesSaisons-Setup.exe.sha256` (format `<sha>  AtelierDesSaisons-Setup.exe`, 94 octets comme v1.5.1).
- Créer la release GitHub `v1.6.0` (titre « Atelier des Saisons — v1.6.0 (Parcours élargi) »), uploader `AtelierDesSaisons-Setup.exe` et `AtelierDesSaisons-Setup.exe.sha256`.
- Vérifier via API : release publiée, tailles, digest sha256, corps de release correct.

### Tâche 8 — Documentation et commit final

- Mettre à jour :
  - `README.md` : version 1.6.0, 16 chapitres / 163 quêtes, actes, 7 nouveaux chapitres, ponts inter-mods, commandes de validation.
  - `docs/index.html` : versions, compteurs (16 chapitres, 163 quêtes), chapitres/actes, notes de version.
  - `docs/pack_data.json` : `"version": "1.6.0"` ; ajouter/mettre à jour les métadonnées Questlog (16 chapitres, 163 quêtes) si le schéma le permet sans casser le site.
- Ne pas modifier `tools/build_server_pack.py`, les zips serveur, Beyond Depth.
- Commiter les changements (`build_overrides.py`, `app/sources.py`, `publish_pack.py`, `pack/manifest.json`, docs, plan) et pousser `main`.
- Vérifier `git status` propre, `gh`/API release, et absence de modification hors périmètre (Beyond Depth, serveur v1.5.0).
