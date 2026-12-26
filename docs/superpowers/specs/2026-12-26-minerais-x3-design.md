# Minerais ×3 — conception du datapack `atelier_minerais`

- **Date** : 2026-12-26
- **Statut** : approuvée le 2026-12-26 (multiplicateur ×3 validé par l'utilisateur)
- **Projet** : Atelier des Saisons (modpack Minecraft 1.21.1, NeoForge 21.1.268, Java 21, 203 mods)
- **Base de code** : dépôt `atelier-des-saisons-launcher`, branche `main`, commit `8eb20d0`
- **Périmètre principal** : `tools/build_overrides.py` → `build_ore_datapack()` + `pack_overrides/config/paxi/datapacks/atelier_minerais/`
- **Hors périmètre strict** : instance Beyond Depth, serveur VeryCloud, `tools/build_server_pack.py`, `dist/AtelierDesSaisons-Server-v1.5.0.zip` (+ `.sha256`), release `v1.5.0`, versions Minecraft/NeoForge et liste des 203 mods, 16 chapitres / 163 quêtes

---

## 1. Intention & pourquoi

Le pack génère les minerais avec les réglages par défaut de Minecraft et des mods. La demande explicite est d'**augmenter le taux d'apparition des minerais** ; après échange, l'utilisateur a retenu un **multiplicateur ×3** pour **tous les minerais** (vanilla + mods) dans l'**Overworld** et le **Nether**.

Objectif : générer **3 fois plus de tentatives de dépôts de minerais** par chunk, en préservant les blocs, tailles de filons, hauteurs, biomes et modificateurs de biomes existants.

## 2. Objectifs / non-objectifs / anti-objectifs

### Objectifs

1. Multiplier par **3** l'apparition de tous les minerais réels : vanille, Terralith, Create (zinc), Iron's Spellbooks (mithril), Born in Chaos (diamant infecté), Spelunkery (diamant de lave, aquifère, grandes veines), sels (Expanded Delight, Cultural Delights, Spelunkery).
2. Ne modifier que les **`placed_feature`** : préfixer la liste `placement` d'un `{"type": "minecraft:count", "count": 3}`.
3. Ne toucher ni aux `configured_feature` (blocs, tailles, cibles), ni aux `biome` / `biome_modifier` (biomes et étapes inchangés), ni aux structures.
4. Datapack Paxi autonome, généré par `tools/build_overrides.py`, sans nouveau mod ni nouvelle dépendance (203 mods).
5. Livrer **v1.7.0** (overrides, manifeste, Setup, site, README) en conservant les 163 quêtes / 16 chapitres à l'octet.

### Non-objectifs

- Pas de nouveaux filons, pas de nouvelles structures, pas de nouveaux biomes.
- Pas de changement du taux de géodes (structures rares), des strates décoratives Create, ni des bruitages de pierre (`spelunkery:noise_*`).
- Pas de modification du pack serveur v1.5.0 (`AtelierDesSaisons-Server-v1.5.0.zip` reste intact).
- Pas de changement de version Minecraft/NeoForge, ni de la liste des 203 mods.

### Anti-objectifs (pièges à éviter)

- **Ne pas** surcharger les `configured_feature` : les blocs non-minerais companions (dirt, gravel, tuff, granite, etc.) ne doivent pas changer.
- **Ne pas** utiliser `rarity_filter` ou un count sur un `block_stripe` (`spelunkery:noise_iron`, `noise_salt`, …) : le placement est vide et la feature est déterministe par chunk ; un `count` n'aurait aucun effet et triplerait le coût CPU.
- **Ne pas** toucher aux `deeperdarker:*` (dimension Autre Côté), aux `terralith:skylands/*`, `terralith:volcano/top_secret_do_not_touch`, `taiga/mega/boulders` ni aux géodes.
- **Ne pas** coder en dur une liste incomplète : chaque feature retenue est vérifiée dans les jars réels (source effective : vanilla, Incendium, Terralith, Create, Iron's Spellbooks, Born in Chaos, Expanded Delight, Cultural Delights, Spelunkery).
- **Ne pas** dépendre des jars à l'exécution de `tools/build_overrides.py` : les payloads d'origine sont embarqués dans le script ; un test de parité vérifie qu'ils correspondent aux jars du pack.
- **Ne pas** changer les 60 anciennes quêtes ni les 9 anciens chapitres ; vérifier les 163 quêtes / 16 chapitres après régénération.

## 3. Méthode

Pour chaque `placed_feature` ciblé, Minecraft exécute les modificateurs de `placement` dans l'ordre. En préfixant `{"type": "minecraft:count", "count": 3}` :

- chaque tentative d'origine est répliquée 3 fois avant `in_square`, `height_range`, `biome`, `rarity_filter`/`noise_based_count`, etc. ;
- les tirages aléatoires (position X/Z, hauteur, filtre de biome) sont **indépendants** pour chaque copie ;
- les `configured_feature` (taille, blocs, minerais voisins) restent **identiques** ;
- l'effet attendu est un taux ×3 pour les minerais concernés, dans les seuls **nouveaux chunks**.

Quand la source actuelle du pack est déjà un override (Incendium pour `minecraft:ore_gold_deltas`, `ore_gold_nether`, `ore_quartz_deltas`, `ore_quartz_nether`, `ore_debris_small` ; Terralith pour `ore_diamond_medium`), le payload embarqué reprend la version effective (liste `placement` actuelle incluse) puis ajoute `count(3)` en tête, ce qui multiplie bien le comportement **actuel** par 3.

## 4. Liste définitive des 39 `placed_feature`

### Vanilla — Overworld (19)

`minecraft:ore_coal_lower`, `ore_coal_upper`, `ore_copper`, `ore_copper_large`, `ore_diamond`, `ore_diamond_buried`, `ore_diamond_large`, `ore_diamond_medium`, `ore_emerald`, `ore_gold`, `ore_gold_extra`, `ore_gold_lower`, `ore_iron_middle`, `ore_iron_small`, `ore_iron_upper`, `ore_lapis`, `ore_lapis_buried`, `ore_redstone`, `ore_redstone_lower`.

### Vanilla / Incendium — Nether (6)

`minecraft:ore_gold_deltas`, `ore_gold_nether`, `ore_quartz_deltas`, `ore_quartz_nether`, `ore_ancient_debris_large`, `ore_debris_small`.

### Mods (14)

- **Terralith** : `terralith:cave/fungal/ore_coal_extra`.
- **Create** : `create:zinc_ore`.
- **Iron's Spellbooks** : `irons_spellbooks:ore_mithril_placement`.
- **Born in Chaos** : `born_in_chaos_v1:infected_diamond_ore_feature`, `born_in_chaos_v1:infected_deepslate_diamond_ore_feature`.
- **Expanded Delight** : `expandeddelight:salt_ore`.
- **Cultural Delights** : `culturaldelights:salt_placed`.
- **Spelunkery** : `spelunkery:diamond_ore_lava`, `spelunkery:ore_aquifer`, `spelunkery:large_coal_vein`, `spelunkery:large_emerald_vein`, `spelunkery:large_gold_vein`, `spelunkery:large_lapis_vein`, `spelunkery:rock_salt`.

### Exclusions documentées

| Élément | Raison |
|---|---|
| `spelunkery:magnetite_geode`, `quartz_geode`, `nephrite_geode`, `terralith:mountains/emerald/emerald_geode` | Géodes : structures rares, pas des filons de minerai. |
| `terralith:skylands/*/floating_islands`, `terralith:volcano/top_secret_do_not_touch`, `terralith:taiga/mega/boulders` | Décorations / structures Terralith. |
| `deeperdarker:gloomslate_*`, `deeperdarker:sculk_*`, `deeperdarker:*` | Dimension Autre Côté uniquement (hors Overworld/Nether). |
| `create:striated_ores_overworld`, `create:striated_ores_nether` | Strates de pierre décoratives (`create:layered_ore`), aucun bloc de minerai. |
| `spelunkery:noise_iron`, `noise_salt`, `noise_*` | `spelunkery:block_stripe` déterministe (seed/position, `placement: []`) : `count` sans effet, coût ×3 inutile. |
| `geophilic:rock/ore`, `surface_ore/*`, `_experimental/*` | Aucun `placed_feature` ne les référence (vérifié dans les jars). |
| Features de roche/biome (basalt, blobs, améthyste, etc.) | Blocs de roche/décor, pas des minerais. |
| Blocs non-minerais dans les features vanilla `ore_*` (dirt, gravel, clay, tuff, granite, andésite, black argillite, soul sand, magma, netherrack…) | Inchangés : les `configured_feature` ne sont jamais surchargées. |
| `minecraft:ore_gold_extra` / `ore_gold_lower` (biomes Nether inclus) | Conservés tels quels : le `count(3)` s'applique aux biomes qui référencent la feature. |

## 5. Invariants

| Élément | Invariant |
|---|---|
| 203 mods | Aucun mod ajouté/retiré, versions inchangées. |
| 16 chapitres / 163 quêtes | Fichiers `config/questlog` identiques à la v1.6.0 (contrôle par empreinte). |
| `atelier_compat` | Inchangé (recettes/tags identiques). |
| `configured_feature`, `biome`, `biome_modifier` | Aucun fichier généré/touché. |
| Datapack `atelier_minerais` | Exactement 39 `placed_feature` + `pack.mcmeta` (`pack_format: 48`). |
| Serveur VeryCloud | `dist/AtelierDesSaisons-Server-v1.5.0.zip`, `.sha256`, `tools/build_server_pack.py` intacts. |

## 6. Architecture

Dans `tools/build_overrides.py` :

- `ORE_MULTIPLIER = 3` ;
- `ORE_PLACED_FEATURES: dict[str, dict]` : payloads d'origine embarqués (`feature` + `placement`) ;
- `build_ore_datapack()` : écrit `config/paxi/datapacks/atelier_minerais/pack.mcmeta` et `data/<ns>/worldgen/placed_feature/<path>.json` pour chaque entrée, avec `{"type": "minecraft:count", "count": ORE_MULTIPLIER}` en tête de `placement` ;
- `main()` : ajoute `config/paxi/datapacks/atelier_minerais` à la liste de nettoyage et appelle `build_ore_datapack()` avant `build_compat_datapack()`.

## 7. Validation

1. **Statique** : 39 fichiers `placed_feature`, `pack.mcmeta` format 48, JSON valides, premier modificateur `count(3)`, reste de `placement` et `feature` identiques aux payloads/jars, aucun `configured_feature`/`biome`, exclusions absentes, parité avec les jars du pack.
2. **Régression** : `config/questlog` (16 chapitres / 163 quêtes) et `atelier_compat` identiques avant/après régénération ; 203 fichiers dans `pack/manifest.json`.
3. **Serveur NeoForge 1.21.1 dédié** (`build/server_zip_verify_v15`) : datapack `atelier_minerais (paxi)` activé, aucune erreur de parsing/validation, priorité Paxi confirmée sur les features `minecraft:*` et moddées ; arrêt propre.
4. **Publication** : overrides zip + `pack/manifest.json` 1.7.0 sur `pack-v1`, Setup v1.7.0 + `.sha256` sur la release `v1.7.0`, site/docs à jour.

### Limite serveur dédié (VeryCloud)

Le datapack `atelier_minerais` vit dans les overrides **client** (`config/paxi/datapacks/`). En **solo/LAN**, il suffit côté client. Sur un **serveur dédié** (VeryCloud), la génération du monde est faite par le serveur : le dossier `config/paxi/datapacks/atelier_minerais` devra aussi être copié côté serveur, avec l'accord explicite de l'utilisateur (le pack serveur v1.5.0 et VeryCloud restent hors périmètre de cette itération).
