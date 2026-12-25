# Parcours élargi de l'Atelier — conception du Questlog « Parcours de l'Atelier »

- **Date** : 2026-12-25
- **Statut** : proposition soumise à approbation — **aucune implémentation avant validation explicite**
- **Projet** : Atelier des Saisons (modpack Minecraft 1.21.1, NeoForge 21.1.268, Java 21, 203 mods)
- **Base de code** : dépôt `atelier-des-saisons-launcher`, branche `main`, commit `9977c4e`
- **Périmètre principal** : `tools/build_overrides.py` → `build_questlog()` (et helpers associés)
- **Hors périmètre strict** : instance Beyond Depth, installateur/raccourci existants, serveur VeryCloud, zip serveur `AtelierDesSaisons-Server-v1.5.0.zip` (inchangé)

---

## 1. Intention & pourquoi

Le Questlog « Parcours de l'Atelier » compte aujourd'hui 9 chapitres et 60 quêtes. Il couvre les premiers pas, l'eau, la cuisine, la ferme, les compagnons, Create, la magie, le Nether/End et la navigation, mais :

- beaucoup de mods ajoutés au pack ne sont **jamais évoqués** (mobilier, comfort, métiers de village, construction, exploration, armurerie, boss, profondeurs) ;
- les quêtes existantes sont concentrées sur des chaînes isolées : peu de **ponts entre mods** ;
- il n'y a ni **structure par actes**, ni **progression lisible** vers les objectifs de fin (boss, abysses, légendes) ;
- la demande explicite est d'avoir « plus de quêtes comme un vrai modpack bien fait », « des bonnes quêtes qui lient les mods entre eux pour créer une vraie cohérence », « plus de structure et une progression à travers le modpack », avec des quêtes **métiers**, **mobs**, **boss** et **vie quotidienne**.

L'objectif est de transformer le Questlog en **parcours de modpack complet** : 16 chapitres, 163 quêtes, articulées en 4 actes, où chaque nouveau chapitre s'appuie sur les acquis d'un autre mod (ex. eau → arrosage → ferme → pressoir → vin → accord mets-vins ; Create → fer industriel → armures steampunk ; village → métiers → artisanat → tables de métiers ; exploration → océans → templates abyssaux → boss).

Le contenu reste **100 % en français**, **sans nouveau mod**, **sans nouvelle dépendance**, **sans alourdir le pack** (uniquement des fichiers JSON de configuration Questlog et les mises à jour de version/documentation).

---

## 2. Objectifs, non-objectifs, anti-objectifs

### Objectifs

1. Étendre les 8 chapitres existants concernés (hors `main`) de **31 quêtes** qui prolongent leurs chaînes et créent des ponts vers d'autres mods.
2. Ajouter **7 nouveaux chapitres** totalisant **72 quêtes** :
   - `quotidien` (10) — vie quotidienne, confort, mobilier, village ;
   - `metiers` (12) — métiers, tables de métiers Chipped, Village's Plus, artisanat ;
   - `batisseurs` (9) — Construction Wand, Macaw's, Copycats/FramedBlocks ;
   - `explorateurs` (9) — biomes et structures de Terralith, BWG, YUNG's, Explorify, Structory, Incendium, Aquamirae ;
   - `profondeurs` (8) — Spelunkery, Deeper and Darker, l'Autre Côté ;
   - `armurerie` (9) — Immersive Armors, Simply Swords, Advanced Netherite, templates Aquamirae ;
   - `boss` (15) — Mowzie's, Born in Chaos, Mutant Monsters, Friends & Foes, Aquamirae, Iron's Spellbooks, Warden, capstone « La Légende de l'Atelier ».
3. Préserver **les 60 quêtes existantes** : mêmes IDs, mêmes titres, mêmes chapitres, mêmes positions (`sort_order`), mêmes objectifs et récompenses ; les nouvelles quêtes s'ajoutent **après** la dernière de chaque chapitre existant.
4. Organiser la progression en **4 actes** lisibles et prévoir des **prérequis croisés** entre chapitres.
5. Livrer une version **v1.6.0** propre : overrides/manifest, Setup, site/docs, README, sans toucher aux actifs v1.5.0 du serveur ni à Beyond Depth.

### Non-objectifs

- Pas de nouveau mod, pas de changement de version Minecraft/NeoForge, pas de changement d'instance ou de configuration graphique.
- Pas de refonte des 9 chapitres existants ni des 60 quêtes existantes (hors ajouts en fin de chapitre).
- Pas de quêtes en anglais ni de clés de traduction : tout est littéral (`translatable: false`).
- Pas de nouveau serveur ni de nouveau pack serveur dans cette itération (le zip v1.5.0 et VeryCloud restent intacts).
- Pas de quêtes basées sur `create_central_kitchen`, `pipesnphysics`, `t_and_t`/`townsandtowers` (non indexés de façon fiable dans le pack) ni sur des recettes custom non vérifiées.

### Anti-objectifs (pièges à éviter)

- **Ne pas** utiliser `item_craft` pour une recette de station custom : la documentation Questlog précise que `item_craft` suit la fabrication (grille d'artisanat et fonte). Les recettes `farm_and_charm:stove`, `farm_and_charm:drying`, `farmersdelight:cooking`, `vinery:wine_fermentation`, `herbalbrews:kettle_brewing`, `herbalbrews:cauldron_brewing`, `irons_spellbooks:alchemist_cauldron_*`, `refurbished_furniture:workbench_constructing`, `stonecutting` et `smithing_transform` doivent utiliser **`item_obtain`** (ou une autre cible vérifiée).
- **Ne pas** utiliser `visit_biome`/`visit_structure` avec des tags : uniquement des IDs bruts (vérifiés dans les jars).
- **Ne pas** omettre `retroactive` sur les objectifs `stat` : toujours l'écrire explicitement. Vérifié dans le bytecode de Questlog 3.6.0 (`StatisticObjective.onPlayerTick` / `writeInitialData`) : `retroactive: true` = valeur totale de la statistique du joueur ; `retroactive: false` = incrément depuis le snapshot pris à la création de la quête. La doc locale `objective_types.md` décrit l'inverse : c'est le code qui fait foi. Les objectifs « cumulés depuis le début de la partie » utilisent donc `retroactive: true`.
- **Ne pas** utiliser `item_craft` pour un item dont la seule recette standard contient l'item lui-même ou n'est qu'un cycle de conversion (ex. `farm_and_charm:scarecrow` : 1 épouvantail + … → 2 ; `supplementaries:globe` : globe ↔ globe sépia) : viser `item_obtain` ou une autre cible vérifiée sans dépendance circulaire.
- **Ne pas** citer d'ID d'item/entité/bloc deviné : tous les IDs de ce document ont été vérifiés soit dans `mods_index.pkl`, soit dans les données des jars, soit comme items vanilla 1.21.1.
- **Ne pas** toucher aux fichiers JSON des 60 quêtes existantes ni aux 9 chapitres existants, même pour « corriger » une formulation.
- **Ne pas** régénérer ni écraser `AtelierDesSaisons-Server-v1.5.0.zip`, ses `.sha256`, la release `pack-v1` existante ou l'instance Beyond Depth.

---

## 3. Contraintes & invariants

| Élément | Invariant |
|---|---|
| 60 quêtes existantes | IDs, titres, descriptions, chapitres, `sort_order`, icônes, objectifs, récompenses, prérequis **inchangés**. Comparaison JSON avant/après exigée. |
| 9 chapitres existants | `order` 0–8, noms, icônes, `default_chapter` de `main`, `hidden:false` inchangés. |
| Nouveaux chapitres | `order` 9 à 15, `hidden:false`, `default_chapter:false`, `translatable:false` (noms littéraux). |
| Nouveaux IDs de quête | Fichiers plats dans `config/questlog/quests/<qid>.json` ; préfixes réservés : `q`, `t`, `b`, `ex`, `pr`, `ar`, `bo` (aucune collision avec les préfixes existants `p`, `e`, `c`, `f`, `a`, `cr`, `m`, `x`, `n`). |
| Préfixes d'objectifs | `questlog:item_craft`, `questlog:item_obtain`, `questlog:entity_kill`, `questlog:entity_breed`, `questlog:visit_biome`, `questlog:visit_structure`, `questlog:visit_dimension`, `questlog:stat`. |
| Prérequis | `requirements` = liste ET de `{"type":"questlog:quest_complete","quest":"questlog:<qid>"}`. |
| Toasts | Nouvelle quête = `toast_on_unlock:false`, `toast_on_complete:true` ; **première quête d'un nouveau chapitre** (`sort_order == 1`) = `toast_on_unlock:true` ; extensions dans chapitres existants = `toast_on_unlock:false`. |
| Langue | Titres, libellés d'objectifs et descriptions en français ; `translatable:false` partout. |
| Descriptions | Rédigées par le builder (2–4 phrases FR, ton complice, avec astuce de recette/localisation) à partir du titre, des objectifs et de la colonne « lien / note ». |
| Compatibilité PC modestes | Aucun coût runtime ajouté : uniquement des JSON de config Questlog. |
| Hors ligne / Freesm / VeryCloud | Aucun impact sur la connexion, les mods ou le serveur ; aucune montée de version de mod. |

---

## 4. Vue d'ensemble : 16 chapitres, 163 quêtes

| Ordre | ID chapitre | Nom affiché | Icône | Quêtes existantes | Quêtes ajoutées | Total | Acte dominant |
|---:|---|---|---|---:|---:|---:|---|
| 0 | `main` | Premiers pas | `minecraft:crafting_table` | 7 | 0 | 7 | 1 |
| 1 | `eau_pure` | Eau pure & gourde | `thirst:sand_filter` | 6 | 1 | 7 | 1 |
| 2 | `cuisine` | Saveurs de saison | `farmersdelight:cooking_pot` | 8 | 4 | 12 | 1 |
| 3 | `ferme_saisons` | Ferme & saisons | `sereneseasons:calendar` | 7 | 4 | 11 | 1 |
| 4 | `compagnons` | Compagnons | `doggytalents:training_treat` | 5 | 6 | 11 | 1 |
| 5 | `create` | L'engrenage Create | `create:cogwheel` | 7 | 6 | 13 | 2 |
| 6 | `magie` | Apprenti sorcier | `irons_spellbooks:copper_spell_book` | 6 | 5 | 11 | 3 |
| 7 | `au_dela` | Au-delà | `minecraft:ender_eye` | 6 | 2 | 8 | 3 |
| 8 | `navigation` | Navigation & stockage | `smallships:oak_cog` | 8 | 3 | 11 | 2 |
| 9 | `quotidien` | Quotidien & confort | `comforts:hammock_white` | 0 | 10 | 10 | 1 (branche) |
| 10 | `metiers` | Métiers & artisanat | `chipped:alchemy_bench` | 0 | 12 | 12 | 2 |
| 11 | `batisseurs` | Bâtisseurs | `constructionwand:diamond_wand` | 0 | 9 | 9 | 1 (branche) |
| 12 | `explorateurs` | Explorateurs | `explorerscompass:explorerscompass` | 0 | 9 | 9 | 3 |
| 13 | `profondeurs` | Profondeurs | `spelunkery:depth_gauge` | 0 | 8 | 8 | 3 |
| 14 | `armurerie` | Armurerie | `simplyswords:diamond_claymore` | 0 | 9 | 9 | 2 (pont 3) |
| 15 | `boss` | Boss & légendes | `born_in_chaos_v1:lord_pumpkinheads_lamp` | 0 | 15 | 15 | 4 |
| | **Total** | | | **60** | **103** | **163** | |

Vérification : 31 ajouts dans les chapitres existants (`eau_pure` 1 + `cuisine` 4 + `ferme_saisons` 4 + `compagnons` 6 + `create` 6 + `magie` 5 + `au_dela` 2 + `navigation` 3) + 72 dans les 7 nouveaux (10 + 12 + 9 + 9 + 8 + 9 + 15) = **103** ; 60 + 103 = **163**.

### Actes & logique de progression

Les 9 chapitres existants conservent leur ordre d'affichage 0–8 (invariant) ; les 7 nouveaux chapitres sont ajoutés à la suite (`order` 9–15). L'appartenance aux actes est portée par les prérequis et la matrice de liens, pas par l'ordre d'affichage.

- **Acte 1 — S'installer et vivre à l'Atelier** : `main` → `eau_pure` → `cuisine` → `ferme_saisons`. Branches latérales : `quotidien` (confort, village), `batisseurs` (construction), `compagnons` (faune). Objectif : foyer fonctionnel, premières ressources, premiers échanges villageois.
- **Acte 2 — Artisanat et métiers** : `create` → `navigation` → `metiers` ; `armurerie` démarre ici. Objectif : automatisation, transport, tables de métiers, équipement de base (armures immersives, armes en fer/diamant).
- **Acte 3 — Grands espaces, magie et abysses** : `magie` (grimoires, encres, mithril), `au_dela` (Nether, Netherite avancée, End), `explorateurs` (biomes/structures), `profondeurs` (Spelunkery, Autre Côté). Les quêtes avancées d'`armurerie` (templates abyssaux, Netherite) et de `navigation` (boussoles, altimètre) ponctuent cet acte.
- **Acte 4 — Légendes et boss** : `boss` (15 quêtes) avec prérequis croisés depuis `armurerie` (`ar04`), `explorateurs` (`ex07`), `magie` (`m08`), Nether (`x02`) et le Netherite avancé (`x07`/`x08`). Capstone final : « La Légende de l'Atelier ».

---

## 5. Règles d'écriture & sémantique Questlog

### Légende des tableaux (quêtes ajoutées)

Chaque objectif est noté `Type cible ×n — « libellé FR »` ; **l'icône de l'objectif est l'item cible par défaut**. Si l'icône diffère, elle est indiquée `icône <item>`.

| Code | Type Questlog | Signification / champ |
|---|---|---|
| `F` | `item_craft` | Fabriquer (grille d'artisanat ou fonte **uniquement**) |
| `O` | `item_obtain` | Obtenir par tout moyen (station custom, loot, smithing, stonecutting, etc.) |
| `T` | `entity_kill` | Tuer l'entité (`entity`) |
| `E` | `entity_breed` | Élever/faire se reproduire l'entité (`entity`) |
| `VB` | `visit_biome` | Visiter le biome (`biome`, ID brut, nombre de visites ≥ 1) |
| `VS` | `visit_structure` | Visiter la structure (`structure`, ID brut, nombre de visites ≥ 1) |
| `VD` | `visit_dimension` | Visiter la dimension (`dimension`, ID brut) |
| `S` | `stat` | Statistique (`stat`, `retroactive` explicite, `required_amount`) |

Conventions :

- Tous les objectifs portent `required_amount` (entier ≥ 1), `display.name` (libellé FR entre guillemets dans les tableaux) et `display.icon` (`{"item": "<icône>"}`), `translatable: false`.
- **Sémantique `stat` (Questlog 3.6.0, code vérifié)** : `retroactive: true` → valeur totale de la statistique du joueur ; `retroactive: false` → delta depuis le snapshot pris à la création de la quête. Les 3 objectifs `S` du document portent `retroactive: true` (totaux cumulés depuis le début de la partie : les échanges et discussions déjà effectués comptent).
- Les prérequis sont listés par leurs IDs de quête ; le builder les convertit en `requirements` avec le préfixe `questlog:`. Plusieurs IDs = ET logique.
- Les récompenses sont exprimées en `experience` (`rew_xp`) et, quand indiqué, en item (`rew_item`). Aucune récompense autre (pas de commandes, pas de loot tables custom).
- Les `sort_order` des nouvelles quêtes prolongent la numérotation existante du chapitre (la première nouvelle quête d'un chapitre existant prend `dernière + 1`). Pour les nouveaux chapitres : 1 à N dans l'ordre des tableaux.
- **Descriptions** : à rédiger par le builder en français (2–4 phrases), en s'appuyant sur la colonne « Lien / note » ; ne pas inventer d'IDs ni de mécaniques non vérifiées.

### Règles de prérequis & déblocage

- Aucun cycle dans le graphe de prérequis (vérification automatisée).
- Les quêtes d'un même chapitre ne s'enchaînent que lorsque c'est indiqué ; sinon elles se débloquent dès leurs prérequis inter-chapitres validés.
- Les objectifs de visite ne sont jamais la seule condition d'un chapitre : chaque nouveau chapitre a au moins une quête « artisanale » (fabriquer/obtenir) pour éviter un chapitre 100 % passif.

---

## 6. Les 60 quêtes existantes préservées

Source de vérité : `tools/build_overrides.py` → `build_questlog()` et les JSON générés actuels dans `pack_overrides/config/questlog/`. **Aucune modification** hormis l'ajout de nouvelles quêtes à la suite dans 8 chapitres.

| Chapitre | Quêtes existantes (ID — titre — prérequis) |
|---|---|
| `main` (7) | `p01_bienvenue` — Bienvenue à l'Atelier ! — ∅ · `p02_bois` — Du bois pour bâtir — p01 · `p03_etabli` — L'établi de l'artisan — p02 · `p04_abri` — Un lit pour la nuit — p03 · `p05_four` — La forge du début — p03 · `p06_sac` — Voyager léger — p05 · `p07_waystone` — Relier vos bases — p06 |
| `eau_pure` (6) | `e01_soif` — Une gorge sèche — ∅ · `e02_bol_argile` — Façonner la terre cuite — e01 · `e03_bol_eau` — Bol en terre cuite — e02 · `e04_gourde` — La gourde du voyageur — e01 · `e05_gourde_militaire` — Équipement d'expédition — e04 · `e06_filtre_sable` — Purification industrielle — e03 |
| `cuisine` (8) | `c01_couteau` — Les outils du chef — ∅ · `c02_planche` — Sur la planche — c01 · `c03_marmite` — À feu doux — c02 · `c04_cuisine_equipee` — Cuisine aménagée — c03 · `c05_cuisine_monde` — Cuisines du monde — c03 · `c06_cafe_matin` — Pause café & pancakes — c03 · `c07_tonneau` — Fermentation & cave — c03 · `c08_pizza` — Soirée pizza — c07 |
| `ferme_saisons` (7) | `f01_calendrier` — Lire les saisons — ∅ · `f02_premiere_recolte` — Les quatre plantes — f01 · `f03_ferme_charme` — Ferme & Charme — f01 · `f04_sol_riche` — La terre fertile — f02 · `f05_capteur` — Automatiser les saisons — f04 · `f06_bucheron` — Bûcheron de l'Atelier — ∅ · `f07_verger` — Le verger aux 50 fruits — f06 |
| `compagnons` (5) | `a01_guide_faune` — Naturaliste en herbe — ∅ · `a02_chien` — Un ami fidèle — ∅ · `a03_panier` — Niche douillette — a02 · `a04_chat` — Ronronnements à l'Atelier — ∅ · `a05_elevage` — La basse-cour — ∅ |
| `create` (7) | `cr01_andesite` — Alliage d'andésite — ∅ · `cr02_roue_eau` — Énergie hydraulique — cr01 · `cr03_presse` — Plier le métal — cr02 · `cr04_melangeur` — Mélangeur & bassin — cr03 · `cr05_fluides` — La plomberie Create — cr04 · `cr06_laiton` — L'âge du laiton — cr04 · `cr07_train` — En voiture ! — cr06 |
| `magie` (6) | `m01_essence` — Premières étincelles — ∅ · `m02_grimoire` — Votre premier grimoire — m01 · `m03_inscription` — Table d'inscription — m02 · `m04_forge_sorts` — Forge à parchemins — m03 · `m05_enclume_arcanique` — Enclume arcanique — m04 · `m06_grimoire_fer` — Mage confirmé — m05 |
| `au_dela` (6) | `x01_diamants` — Les profondeurs — ∅ · `x02_nether` — Pénétrer dans le Nether — x01 · `x03_cuisine_nether` — Gastronomie infernale — x02 · `x04_blaze` — Bâtons de Blaze — x02 · `x05_end` — Vers l'End (Nullscape) — x04 · `x06_cuisine_end` — Le festin de l'Ender — x05 |
| `navigation` (8) | `n01_canoe` — Première embarcation — ∅ · `n02_voilier` — Hisser la grand-voile — n01 · `n03_coggue` — Cap sur le large — n02 · `n04_drakkar` — Flotte d'expédition — n03 · `n05_coffres` — Stockage évolutif — ∅ · `n06_terminal` — Terminal de l'Atelier — n05 · `n07_enchants` — Usine à enchantements — ∅ · `n08_decoupe` — Chef automatisé — ∅ |

> Note : la quête `m06_grimoire_fer` (« Mage confirmé », existante) garde son ID et son titre ; les nouveaux IDs de la magie commencent à `m07_alchimie` pour éviter toute collision.

---

## 7. Extensions des chapitres existants (31 quêtes)

### 7.1 `eau_pure` (+1 → 7 quêtes)

| Ordre | ID | Titre | Objectifs | Prérequis | Récompense | Lien / note |
|---:|---|---|---|---|---|---|
| 7 | `e07_source` | L'eau au service des champs | `F farm_and_charm:water_sprinkler ×1` — « Fabriquer un arroseur automatique » | `e06_filtre_sable` | XP 40 | Pont eau → ferme : l'eau purifiée irrigue les cultures ; mentionner l'arrosage automatique Farm & Charm. |

### 7.2 `cuisine` (+4 → 12 quêtes)

| Ordre | ID | Titre | Objectifs | Prérequis | Récompense | Lien / note |
|---:|---|---|---|---|---|---|
| 9 | `c09_boulangerie` | Le fournil de campagne | `O bakery:baguette ×1` — « Sortir une baguette du four » ; `O bakery:croissant ×1` — « Sortir un croissant du four » | `c03_marmite`, `f03_ferme_charme` | XP 50 | Bakery : baguette et croissant se préparent sur la cuisinière Farm & Charm (recettes custom → obtenir) ; complète le fournil de campagne. |
| 10 | `c10_accord_vins` | Accord mets & vins | `O candlelight:beef_wellington ×1` — « Préparer un bœuf Wellington » ; `O vinery:red_wine ×1` — « Produire un vin rouge » | `c07_tonneau`, `c09_boulangerie`, `f08_pressoir` | XP 80 | Candlelight (cuisinière F&C) × Vinery ; le vin sort du tonneau de fermentation Vinery. |
| 11 | `c11_salon_the` | L'heure du thé | `F herbalbrews:tea_kettle ×1` — « Fabriquer une bouilloire à thé » ; `O herbalbrews:green_tea ×1` — « Infuser un thé vert » | `c04_cuisine_equipee`, `f03_ferme_charme` | XP 60 + item `herbalbrews:flask` ×1 | Herbal Brews : bouilloire puis infusion ; le flask se prépare au chaudron. |
| 12 | `c12_douceurs_verger` | Douceurs du verger | `F rusticdelight:cherry_blossom_cheesecake ×1` — « Préparer un cheesecake aux cerisiers » ; `F rusticdelight:coffee_pancakes ×1` — « Préparer des pancakes au café » ; `O rusticdelight:honey_pancakes ×1` — « Cuisiner des pancakes au miel » | `c06_cafe_matin`, `c11_salon_the` | XP 70 | Rustic Delight : cheesecake et pancakes ; le café vient de `rusticdelight:coffee` (cuisson Farmers' Delight). |

### 7.3 `ferme_saisons` (+4 → 11 quêtes)

| Ordre | ID | Titre | Objectifs | Prérequis | Récompense | Lien / note |
|---:|---|---|---|---|---|---|
| 8 | `f08_pressoir` | Pressoir & cuve | `F vinery:apple_press ×1` — « Fabriquer un pressoir à pommes » ; `F vinery:fermentation_barrel ×1` — « Fabriquer un tonneau de fermentation » ; `F vinery:oak_wine_rack_small ×1` — « Fabriquer un petit casier à vin » | `f07_verger` | XP 70 + item `vinery:red_grape` ×4 | Vinery : pressoir, cuve et casier ; préparer le pont vers `c10_accord_vins`. |
| 9 | `f09_poulailler` | Le poulailler | `F farm_and_charm:chicken_coop ×1` — « Construire un poulailler » ; `E minecraft:chicken ×2` — « Élever des poules » (icône `minecraft:egg`) | `f02_premiere_recolte` | XP 60 | Farm & Charm : le poulailler abrite les poules ; lien avec les oiseaux de `compagnons`. |
| 10 | `f10_moulin` | Moulin & rôtissoire | `F farm_and_charm:mincer ×1` — « Fabriquer un hachoir » ; `F farm_and_charm:roaster ×1` — « Fabriquer une rôtissoire » | `f03_ferme_charme` | XP 60 | Farm & Charm : viande hachée et rôtis ; alimente aussi la cuisine. |
| 11 | `f11_potager` | Semoir & engrais | `F farm_and_charm:seeder ×1` — « Fabriquer un semoir » ; `O farm_and_charm:fertilizer ×4` — « Obtenir 4 engrais » | `f04_sol_riche` | XP 70 + item `farm_and_charm:fertilizer` ×4 | Farm & Charm : le semoir se fabrique (planches, pépite de fer, graines de blé) et l'engrais vient du séchage (`farm_and_charm:drying`). L'épouvantail n'est pas utilisable comme objectif : sa seule recette exige déjà un épouvantail. |

### 7.4 `compagnons` (+6 → 11 quêtes)

| Ordre | ID | Titre | Objectifs | Prérequis | Récompense | Lien / note |
|---:|---|---|---|---|---|---|
| 6 | `a06_oiseaux` | Les oiseaux de la basse-cour | `O hybrid_birds:duck ×1` — « Récolter de la viande de canard » ; `O hybrid_birds:goose ×1` — « Récolter de la viande d'oie » | `a05_elevage` | XP 60 | Hybrid Birds ajoute canards, oies, dindons, cygnes et paons ; les canards/oies lâchent leur viande à la chasse. |
| 7 | `a07_chat_confort` | Un chat comme un roi | `F cozys-improved-cats:cat_bed ×1` — « Fabriquer un lit pour chat » ; `F cozys-improved-cats:cat_guidebook ×1` — « Fabriquer le guide des chats » | `a04_chat` | XP 60 | Cozy's Improved Cats : lit et guide ; lien avec `a04_chat`. |
| 8 | `a08_chien_educ` | Éduquer son chien | `F doggytalents:whistle ×1` — « Fabriquer un sifflet » ; `F doggytalents:training_treat ×1` — « Préparer une friandise d'entraînement » ; `F doggytalents:food_bowl ×1` — « Fabriquer un gamelle » | `a03_panier` | XP 60 | Doggy Talents : sifflet, friandises et gamelle. |
| 9 | `a09_petites_betes` | Les petites bêtes | `O crittersandcompanions:silk ×3` — « Récolter de la soie » ; `F crittersandcompanions:acorn_hat ×1` — « Fabriquer un chapeau gland » | `a01_guide_faune` | XP 70 + item `crittersandcompanions:silk` ×2 | Critters & Companions : soie des araignées sauteuses/cocons et glands dans les feuilles de chêne. |
| 10 | `a10_chasseur_primitif` | Chasseur & naturaliste | `F naturalist:knapsack ×1` — « Fabriquer un havresac » ; `O naturalist:antler ×1` — « Ramasser un bois de cerf » ; `F wildernature:bounty_board ×1` — « Fabriquer un tableau de primes » | `a01_guide_faune` | XP 70 | Naturalist (sac, bois de cerf lâché par les cerfs) × WilderNature (tableau de primes). |
| 11 | `a11_menagerie` | La ménagerie de l'Atelier | `F doggytalents:canine_tracker ×1` — « Fabriquer un traceur canin » ; `F doggytalents:treat_bag ×1` — « Fabriquer un sac de friandises » | `a06_oiseaux`, `a07_chat_confort`, `a08_chien_educ`, `a09_petites_betes`, `a10_chasseur_primitif` | XP 150 + item `doggytalents:master_treat` ×4 | Capstone compagnons : récompense les cinq branches. |

### 7.5 `create` (+6 → 13 quêtes)

| Ordre | ID | Titre | Objectifs | Prérequis | Récompense | Lien / note |
|---:|---|---|---|---|---|---|
| 8 | `cr08_fer_industriel` | L'acier industriel | `O createdeco:industrial_iron_ingot ×9` — « Obtenir 9 lingots de fer industriel » ; `F createdeco:industrial_iron_hull ×1` — « Fabriquer une coque en fer industriel » | `cr06_laiton` | XP 80 | Create Deco : découper un bloc de fer industriel Create (stonecutting) puis le transformer en lingots ; lien vers `armurerie` (ar01). |
| 9 | `cr09_logistique` | Logistique & colis | `F create:portable_storage_interface ×1` — « Fabriquer une interface de stockage portable » ; `F create:stockpile_switch ×1` — « Fabriquer un commutateur de stock » ; `F create:package_frogport ×1` — « Fabriquer une frogport à colis » | `cr04_melangeur` | XP 90 | Create 6 : automatisation du stockage et des colis. |
| 10 | `cr10_aeronautique` | Rêves de ciel : enveloppes & hélices | `F aeronautics:white_envelope ×1` — « Fabriquer une enveloppe blanche » ; `F aeronautics:andesite_propeller ×1` — « Fabriquer une hélice en andésite » ; `F aeronautics:propeller_bearing ×1` — « Fabriquer un palier d'hélice » | `cr05_fluides`, `cr06_laiton` | XP 100 | Create Aeronautics / Sable : première enveloppe et propulsion. |
| 11 | `cr11_cockpit` | Le poste de pilotage | `F aeronautics:aviators_goggles ×1` — « Fabriquer des lunettes d'aviateur » ; `F simulated:throttle_lever ×1` — « Fabriquer une manette des gaz » ; `F simulated:steering_wheel ×1` — « Fabriquer un volant de direction » | `cr10_aeronautique` | XP 110 | Simulated : manche et gouvernail pour piloter l'aéronef. |
| 12 | `cr12_offroad` | Roues & suspension tout-terrain | `F offroad:tire ×1` — « Fabriquer un pneu » ; `F offroad:wheel_mount ×1` — « Fabriquer un support de roue » ; `F simulated:spring ×1` — « Fabriquer un ressort » | `cr11_cockpit` | XP 100 | Create: Offroad + Simulated : véhicules terrestres. |
| 13 | `cr13_railways` | Signaux & chemins de fer | `F railways:conductor_whistle ×1` — « Fabriquer un sifflet de chef de gare » ; `F railways:semaphore ×1` — « Fabriquer un sémaphore » ; `F railways:buffer ×1` — « Fabriquer un heurtoir » | `cr07_train` | XP 120 | Create Railways : signalisation et sécurité des trains. |

### 7.6 `magie` (+5 → 11 quêtes)

| Ordre | ID | Titre | Objectifs | Prérequis | Récompense | Lien / note |
|---:|---|---|---|---|---|---|
| 7 | `m07_alchimie` | L'alambic arcanique | `F irons_spellbooks:alchemist_cauldron ×1` — « Fabriquer un chaudron d'alchimiste » ; `O irons_spellbooks:common_ink ×2` — « Fabriquer 2 encres communes au chaudron » | `m06_grimoire_fer` | XP 90 | Iron's Spellbooks : le chaudron d'alchimiste produit les encres (recette custom → obtenir). |
| 8 | `m08_grimoire_fer` | Le grimoire de fer | `F irons_spellbooks:iron_spell_book ×1` — « Fabriquer un grimoire en fer » | `m07_alchimie` | XP 90 | Iron's Spellbooks : grimoire intermédiaire (chaîne, cuir, papier). |
| 9 | `m09_encres` | Encres & parchemins | `O irons_spellbooks:uncommon_ink ×1` — « Obtenir une encre peu commune » ; `O irons_spellbooks:rare_ink ×1` — « Obtenir une encre rare » | `m08_grimoire_fer` | XP 100 | Iron's Spellbooks : encres supérieures au chaudron d'alchimiste. |
| 10 | `m10_grimoires_pouvoir` | Grimoires de pouvoir | `F irons_spellbooks:gold_spell_book ×1` — « Fabriquer un grimoire en or » ; `F irons_spellbooks:diamond_spell_book ×1` — « Fabriquer un grimoire en diamant » | `m09_encres`, `x02_nether` | XP 120 | Iron's Spellbooks : les grimoires or/diamant demandent du hogskin (butin de hoglins, Nether) et des matériaux rares. |
| 11 | `m11_mithril_boussole` | Mithril & boussole des égarements | `F irons_spellbooks:mithril_ingot ×1` — « Fabriquer un lingot de mithril » ; `F irons_spellbooks:wayward_compass ×1` — « Fabriquer une boussole des égarements » | `m10_grimoires_pouvoir` | XP 150 + item `irons_spellbooks:arcane_ingot` ×2 | Iron's Spellbooks : mithril (minerai ajouté par le mod) et boussole arcanique. |

### 7.7 `au_dela` (+2 → 8 quêtes)

| Ordre | ID | Titre | Objectifs | Prérequis | Récompense | Lien / note |
|---:|---|---|---|---|---|---|
| 7 | `x07_netherite_avancee` | Netherite enrichie | `F advancednetherite:netherite_diamond_ingot ×1` — « Fabriquer un lingot de Netherite-diamant » ; `F advancednetherite:netherite_emerald_ingot ×1` — « Fabriquer un lingot de Netherite-émeraude » | `x04_blaze` | XP 120 | Advanced Netherite : alliages sans forme à partir de Netherite et de gemmes ; alimente `armurerie` (ar08/ar09). |
| 8 | `x08_netherite_fer_or` | Maître du Nether | `F advancednetherite:netherite_iron_ingot ×1` — « Fabriquer un lingot de Netherite-fer » ; `F advancednetherite:netherite_gold_ingot ×1` — « Fabriquer un lingot de Netherite-or » | `x07_netherite_avancee` | XP 140 | Advanced Netherite : complète les quatre alliages ; suite dans `armurerie`. |

### 7.8 `navigation` (+3 → 11 quêtes)

| Ordre | ID | Titre | Objectifs | Prérequis | Récompense | Lien / note |
|---:|---|---|---|---|---|---|
| 9 | `n09_boussoles` | Boussoles d'exploration | `F explorerscompass:explorerscompass ×1` — « Fabriquer une boussole d'explorateur » ; `F naturescompass:naturescompass ×1` — « Fabriquer une boussole de la nature » | `n02_voilier` | XP 60 | ExplorersCompass + Nature's Compass : trouver structures et biomes ; prépare `explorateurs`. |
| 10 | `n10_flottille` | Flottille de bois | `F fish_n_ships:birch_canoe ×1` — « Fabriquer un canoë en bouleau » ; `F fish_n_ships:spruce_sailboat ×1` — « Fabriquer un voilier en sapin » | `n04_drakkar` | XP 80 | Fish 'N Ships : variantes de canoë et voilier. |
| 11 | `n11_altimetre` | Prendre de l'altitude | `F supplementaries:altimeter ×1` — « Fabriquer un altimètre » ; `F simulated:altitude_sensor ×1` — « Fabriquer un capteur d'altitude » | `n02_voilier`, `cr03_presse` | XP 100 | Supplementaries + Simulated/Create : mesurer l'altitude ; pont vers l'aéronautique (`cr10`). |

---

## 8. Nouveaux chapitres (72 quêtes)

### 8.1 `quotidien` — Quotidien & confort (ordre 9, icône `comforts:hammock_white`, 10 quêtes)

Thème : way of life, confort, mobilier, décoration, vie de village. Mods : Comforts, Furniture, Refurbished Furniture, Supplementaries, Cooking for Blockheads, Village Taverns, Village's Plus, Candlelight.

| Ordre | ID | Titre | Objectifs | Prérequis | Récompense | Lien / note |
|---:|---|---|---|---|---|---|
| 1 | `q01_hamac` | Un hamac pour souffler | `F comforts:hammock_white ×1` — « Fabriquer un hamac » ; `F comforts:rope_and_nail ×1` — « Fabriquer une corde et un clou » | `p04_abri` | XP 30 | Comforts : le hamac se fixe avec corde et clou ; première respiration après l'abri. |
| 2 | `q02_bureau` | Le coin bureau | `F furniture:oak_desk ×1` — « Fabriquer un bureau en chêne » ; `F candlelight:typewriter_iron ×1` — « Fabriquer une machine à écrire » | `q01_hamac` | XP 35 | Furniture × Candlelight : écrire ses mémoires d'Atelier. |
| 3 | `q03_mobilier` | Menuisier d'intérieur | `F refurbished_furniture:workbench ×1` — « Fabriquer un établi d'intérieur » ; `O refurbished_furniture:oak_table ×1` — « Obtenir une table en chêne » ; `O refurbished_furniture:oak_chair ×1` — « Obtenir une chaise en chêne » | `q02_bureau` | XP 50 | Refurbished Furniture : table et chaise se fabriquent sur son établi dédié (recette custom → obtenir). |
| 4 | `q04_cuisine_moderne` | La cuisine moderne | `O refurbished_furniture:dark_fridge ×1` — « Obtenir un réfrigérateur sombre » ; `O refurbished_furniture:dark_microwave ×1` — « Obtenir un micro-ondes sombre » ; `O refurbished_furniture:oak_kitchen_cabinetry ×1` — « Obtenir des placards de cuisine en chêne » | `q03_mobilier`, `c03_marmite` | XP 60 | Refurbished Furniture × cuisine : électroménager et placards. |
| 5 | `q05_salon` | Un salon accueillant | `O refurbished_furniture:light_gray_sofa ×1` — « Obtenir un canapé gris clair » ; `F furniture:oak_cabinet ×1` — « Fabriquer une armoire en chêne » ; `F furniture:oak_clock ×1` — « Fabriquer une horloge en chêne » | `q03_mobilier` | XP 55 | Refurbished Furniture × Furniture : canapé, armoire et horloge. |
| 6 | `q06_couture` | Atelier de couture & plans | `F furniture:sewing_kit ×1` — « Fabriquer un nécessaire de couture » ; `F furniture:blueprints ×1` — « Fabriquer des plans de meubles » | `q03_mobilier` | XP 50 | Furniture : le nécessaire de couture et les plans complètent l'atelier. |
| 7 | `q07_organisation` | Tout est à sa place | `F supplementaries:blackboard ×1` — « Fabriquer un tableau noir » ; `F supplementaries:notice_board ×1` — « Fabriquer un panneau d'affichage » ; `F supplementaries:item_shelf ×1` — « Fabriquer une étagère murale » ; `F supplementaries:doormat ×1` — « Fabriquer un paillasson » | `q02_bureau` | XP 55 | Supplementaries : organisation et coin bureau. |
| 8 | `q08_decoration` | Objets du monde & bric-à-brac | `O supplementaries:globe ×1` — « Obtenir un globe terrestre » ; `F supplementaries:turn_table ×1` — « Fabriquer une table tournante » ; `F supplementaries:planter ×1` — « Fabriquer un pot de fleurs mural » ; `F supplementaries:faucet ×1` — « Fabriquer un robinet » | `q07_organisation` | XP 60 | Supplementaries : le globe s'obtient auprès du marchand ambulant, dans les épaves ou en récompense (les grilles ne font que convertir globe ↔ globe sépia) ; table tournante, pot mural et robinet se fabriquent. |
| 9 | `q09_village` | Le village voisin | `F village_taverns:barrel ×1` — « Fabriquer un tonneau de taverne » ; `F villagersplus:oak_horticulturist_table ×1` — « Fabriquer une table d'horticulteur » ; `S minecraft:traded_with_villager ×8` (`retroactive:true`) — « Échanger avec les villageois » (icône `minecraft:emerald`) | `q03_mobilier` | XP 70 + item `minecraft:emerald` ×4 | Village Taverns × Village's Plus × échanges : la vie du village s'installe ; prépare `metiers`. |
| 10 | `q10_foyer` | Le foyer de l'Atelier | `F cookingforblockheads:counter ×1` — « Fabriquer un plan de travail » ; `F cookingforblockheads:cabinet ×1` — « Fabriquer un placard de cuisine » ; `F cookingforblockheads:sink ×1` — « Fabriquer un évier » ; `F cookingforblockheads:spice_rack ×1` — « Fabriquer un porte-épices » | `q04_cuisine_moderne`, `q05_salon`, `q08_decoration`, `q09_village` | XP 150 + item `minecraft:emerald` ×8 | Capstone quotidien : cuisine complète Cooking for Blockheads, reliée à `c04_cuisine_equipee`. |

### 8.2 `metiers` — Métiers & artisanat (ordre 10, icône `chipped:alchemy_bench`, 12 quêtes)

Thème : métiers de village et tables de métiers (Chipped × Village's Plus × Farmer's Delight/Add-ons × magie/navigation). Chaque table de métier est craftable (recettes `crafting_shaped` vérifiées).

| Ordre | ID | Titre | Objectifs | Prérequis | Récompense | Lien / note |
|---:|---|---|---|---|---|---|
| 1 | `t01_initiation` | Les mains habiles | `F chipped:carpenters_table ×1` — « Fabriquer une table de charpentier » ; `F chipped:mason_table ×1` — « Fabriquer une table de maçon » | `p03_etabli` | XP 50 | Chipped : deux premières tables de métier ; point d'entrée du chapitre. |
| 2 | `t02_tisserand` | Tisserand de l'Atelier | `F chipped:loom_table ×1` — « Fabriquer une table de tisserand » ; `O crittersandcompanions:silk ×3` — « Récolter de la soie » | `t01_initiation` | XP 60 | Chipped × Critters & Companions : tisser la soie des petites bêtes ; lien avec `a09_petites_betes`. |
| 3 | `t03_verrier` | Souffleur de verre | `F chipped:glassblower ×1` — « Fabriquer une table de souffleur de verre » ; `O minecraft:glass ×8` — « Obtenir 8 blocs de verre » | `t01_initiation` | XP 60 | Chipped × verre : ajoutez la table de souffleur de verre à l'atelier et réunissez 8 blocs de verre (fonte de sable, achat ou butin). |
| 4 | `t04_bricoleur` | Bricoleur & soufflet | `F chipped:tinkering_table ×1` — « Fabriquer une table de bricoleur » ; `F supplementaries:bellows ×1` — « Fabriquer un soufflet » | `t01_initiation` | XP 60 | Chipped × Supplementaries : soufflet de forge et bricolage. |
| 5 | `t05_herboriste` | Herboriste du village | `F chipped:botanist_workbench ×1` — « Fabriquer un établi de botaniste » ; `F villagersplus:oak_horticulturist_table ×1` — « Fabriquer une table d'horticulteur » | `t01_initiation`, `f02_premiere_recolte` | XP 70 | Chipped × Village's Plus × ferme : l'herboristerie rejoint la culture. |
| 6 | `t06_alchimiste` | Alchimiste de l'Atelier | `F chipped:alchemy_bench ×1` — « Fabriquer un établi d'alchimie » ; `F villagersplus:alchemist_table ×1` — « Fabriquer une table d'alchimiste » | `t04_bricoleur`, `m01_essence` | XP 90 | Chipped × Village's Plus × Iron's Spellbooks : l'alchimie de village rencontre l'essence arcanique. |
| 7 | `t07_occultiste` | Devin & occultiste | `F villagersplus:occultist_table ×1` — « Fabriquer une table d'occultiste » ; `O minecraft:ender_pearl ×2` — « Obtenir 2 perles de l'End » | `t06_alchimiste`, `m02_grimoire` | XP 90 | Village's Plus × magie : la table d'occultiste et les perles de l'End. |
| 8 | `t08_oceanographe` | Oceanographe & épaves | `F villagersplus:oceanographer_table ×1` — « Fabriquer une table d'océanographe » ; `VS aquamirae:shipwreck ×1` — « Explorer une épave » (icône `minecraft:map`) | `t01_initiation`, `n02_voilier` | XP 80 | Village's Plus × Aquamirae × navigation : partir en mer chercher les épaves. |
| 9 | `t09_cuisinier` | Cuisinier de l'Atelier | `F cookingforblockheads:tool_rack ×1` — « Fabriquer un porte-ustensiles » ; `F cookingforblockheads:cutting_board ×1` — « Fabriquer une planche à découper » ; `F cookingforblockheads:fruit_basket ×1` — « Fabriquer un panier à fruits » | `c03_marmite` | XP 70 | Cooking for Blockheads × cuisine : ustensiles de métier (différents de `q10_foyer`). |
| 10 | `t10_cordier` | Cordier & emballeur | `F supplementaries:rope ×1` — « Fabriquer de la corde » ; `F supplementaries:sack ×1` — « Fabriquer un sac » | `p03_etabli` | XP 50 | Supplementaries : petit artisanat utile du quotidien. |
| 11 | `t11_fourneaux` | Cuisinier de feu | `F candlelight:cooking_pan ×1` — « Fabriquer une poêle » ; `F candlelight:cooking_pot ×1` — « Fabriquer une marmite Candlelight » | `c03_marmite` | XP 60 | Candlelight : poêle et marmite pour les plats mijotés ; complète la cuisine de l'Atelier. |
| 12 | `t12_village_artisans` | Le village des artisans | `S minecraft:traded_with_villager ×20` (`retroactive:true`) — « Échanger avec les villageois » (icône `minecraft:emerald`) ; `S minecraft:talked_to_villager ×10` (`retroactive:true`) — « Discuter avec les villageois » (icône `minecraft:book`) | `t02_tisserand`, `t03_verrier`, `t04_bricoleur`, `t05_herboriste`, `t06_alchimiste`, `t07_occultiste`, `t08_oceanographe`, `t09_cuisinier`, `t10_cordier`, `t11_fourneaux` | XP 200 + item `minecraft:emerald` ×12 | Capstone métiers : le village tourne grâce à tous les artisanats ; statistiques cumulées depuis le début de la partie. |

### 8.3 `batisseurs` — Bâtisseurs (ordre 11, icône `constructionwand:diamond_wand`, 9 quêtes)

Thème : construction créative — Construction Wand, Macaw's (roofs, windows, doors, fences, bridges, paths, trapdoors), Copycats, FramedBlocks.

| Ordre | ID | Titre | Objectifs | Prérequis | Récompense | Lien / note |
|---:|---|---|---|---|---|---|
| 1 | `b01_baguette` | La baguette de construction | `F constructionwand:stone_wand ×1` — « Fabriquer une baguette en pierre » | `p03_etabli` | XP 40 | Construction Wand : poser plusieurs blocs d'un coup. |
| 2 | `b02_toits` | Toits & fenêtres | `F mcwroofs:oak_roof ×1` — « Fabriquer un toit en chêne » ; `F mcwwindows:oak_window ×1` — « Fabriquer une fenêtre en chêne » | `b01_baguette` | XP 50 | Macaw's Roofs × Macaw's Windows. |
| 3 | `b03_portes` | Portes & clôtures | `F mcwdoors:oak_four_panel_door ×1` — « Fabriquer une porte à quatre panneaux » ; `F mcwfences:oak_picket_fence ×1` — « Fabriquer une palissade en chêne » | `b01_baguette` | XP 50 | Macaw's Doors × Macaw's Fences. |
| 4 | `b04_ponts` | Ponts & chemins | `F mcwbridges:oak_log_bridge_middle ×1` — « Fabriquer un pont en rondins » ; `F mcwpaths:oak_planks_path ×1` — « Fabriquer un chemin en planches » ; `F mcwtrpdoors:oak_barrel_trapdoor ×1` — « Fabriquer une trappe en tonneau » | `b01_baguette` | XP 60 | Macaw's Bridges × Paths × Trapdoors. |
| 5 | `b05_baguettes_fer` | Baguettes renforcées | `F constructionwand:iron_wand ×1` — « Fabriquer une baguette en fer » ; `F constructionwand:diamond_wand ×1` — « Fabriquer une baguette en diamant » | `b01_baguette` | XP 70 | Construction Wand : paliers fer et diamant. |
| 6 | `b06_trompe_oeil` | L'art du trompe-l'œil | `F copycats:copycat_block ×1` — « Fabriquer un bloc copieur » ; `F copycats:copycat_fluid_pipe ×1` — « Fabriquer une copie de tuyau » ; `F framedblocks:framed_cube ×1` — « Fabriquer un cube encadré » | `b02_toits` | XP 80 | Copycats+ × FramedBlocks : imiter n'importe quel bloc. |
| 7 | `b07_copie_meca` | Copier la mécanique | `F copycats:copycat_cogwheel ×1` — « Fabriquer une copie de roue dentée » ; `O copycats:copycat_beam ×1` — « Obtenir une copie de poutre » ; `O copycats:copycat_shaft ×1` — « Obtenir une copie d'arbre » | `b06_trompe_oeil` | XP 90 | Copycats+ : poutre/arbre via découpe (stonecutting → obtenir). |
| 8 | `b08_toutes_formes` | Toutes les formes | `F copycats:copycat_slab ×1` — « Fabriquer une copie de dalle » ; `F copycats:copycat_stairs ×1` — « Fabriquer une copie d'escalier » ; `O copycats:copycat_wall ×1` — « Obtenir une copie de mur » ; `O copycats:copycat_door ×1` — « Obtenir une copie de porte » | `b06_trompe_oeil` | XP 100 | Copycats+ : murs/portes via découpe (stonecutting → obtenir). |
| 9 | `b09_architecte` | L'architecte de l'Atelier | `F constructionwand:infinity_wand ×1` — « Fabriquer la baguette infinie » ; `F constructionwand:core_angel ×1` — « Fabriquer le cœur Ange » ; `F constructionwand:core_destruction ×1` — « Fabriquer le cœur Destruction » | `b05_baguettes_fer`, `b08_toutes_formes` | XP 200 + item `minecraft:diamond` ×2 | Capstone bâtisseurs : la baguette infinie et ses deux cœurs. |

### 8.4 `explorateurs` — Explorateurs (ordre 12, icône `explorerscompass:explorerscompass`, 9 quêtes)

Thème : découverte du monde — Terralith, Biomes We've Gone, YUNG's, Explorify, Structory, Incendium, Aquamirae. Tous les IDs de biomes/structures sont des IDs bruts vérifiés dans les jars ; `required_amount: 1` implicite pour les visites.

| Ordre | ID | Titre | Objectifs | Prérequis | Récompense | Lien / note |
|---:|---|---|---|---|---|---|
| 1 | `ex01_campements` | Campements oubliés | `F crittersandcompanions:grappling_hook ×1` — « Fabriquer un grappin » ; `VS explorify:campsite ×1` — « Visiter un campement » (icône `minecraft:campfire`) ; `VS structory:abandoned_camp ×1` — « Visiter un camp abandonné » (icône `minecraft:charcoal`) | `n02_voilier` | XP 60 | Critters & Companions (grappin) × Explorify × Structory : premiers pas hors des sentiers. |
| 2 | `ex02_donjons` | Donjons oubliés | `VS betterdungeons:skeleton_dungeon ×1` — « Visiter un donjon squelette » (icône `minecraft:bone`) ; `VS betterdungeons:zombie_dungeon ×1` — « Visiter un donjon zombie » (icône `minecraft:rotten_flesh`) | `ex01_campements` | XP 80 | YUNG's Better Dungeons. |
| 3 | `ex03_temples` | Temples de pierre et de jungle | `VS betterdeserttemples:desert_temple ×1` — « Visiter un temple du désert » (icône `minecraft:sandstone`) ; `VS betterjungletemples:jungle_temple ×1` — « Visiter un temple de la jungle » (icône `minecraft:mossy_cobblestone`) | `ex01_campements` | XP 80 | YUNG's Better Desert Temples × Better Jungle Temples. |
| 4 | `ex04_manoirs` | Manoirs & mausolées | `VS structory:old_manor ×1` — « Visiter un vieux manoir » (icône `minecraft:dark_oak_planks`) ; `VS explorify:mausoleum ×1` — « Visiter un mausolée » (icône `minecraft:stone_bricks`) | `ex01_campements` | XP 80 | Structory × Explorify. |
| 5 | `ex05_forteresses` | Forteresses & monastères | `VS mowziesmobs:monastery ×1` — « Visiter un monastère » (icône `minecraft:bell`) ; `VS illagerinvasion:illager_fort ×1` — « Visiter un fort illageois » (icône `minecraft:crossbow`) | `ex02_donjons` | XP 100 | Mowzie's Mobs × Illager Invasion : monastères et forts illageois, repaires de futures rencontres. |
| 6 | `ex06_incendium` | Les terres de feu (Incendium) | `VB incendium:weeping_valley ×1` — « Visiter la Vallée des pleurs » (icône `minecraft:weeping_vines`) ; `VS incendium:forbidden_castle ×1` — « Visiter le Château interdit » (icône `minecraft:gilded_blackstone`) | `x02_nether` | XP 100 | Incendium : nouveaux biomes et structures du Nether. |
| 7 | `ex07_oceans` | Les océans oubliés | `VS aquamirae:pirate_outpost ×1` — « Visiter un avant-poste pirate » (icône `minecraft:map`) ; `VS betteroceanmonuments:ocean_monument ×1` — « Visiter un monument océanique » (icône `minecraft:prismarine_shard`) | `n03_coggue` | XP 90 | Aquamirae × YUNG's Better Ocean Monuments ; prépare `ar07_abyssal` et `bo11_cornelia_maze`. |
| 8 | `ex08_merveilles` | Merveilles naturelles | `VB terralith:amethyst_rainforest ×1` — « Visiter la Forêt de pluie d'améthyste » (icône `minecraft:amethyst_shard`) ; `VB biomeswevegone:bayou ×1` — « Visiter le Bayou » (icône `minecraft:mangrove_propagule`) | `ex01_campements` | XP 80 | Terralith × Biomes We've Gone : admirer les biomes. |
| 9 | `ex09_grand_tour` | Le tour de l'Atelier | `VS explorify:end_shipwreck ×1` — « Visiter une épave de l'End » (icône `minecraft:ender_eye`) ; `VS incendium:sanctum ×1` — « Visiter le Sanctuaire » (icône `minecraft:blaze_powder`) | `ex01_campements`, `ex02_donjons`, `ex03_temples`, `ex04_manoirs`, `ex05_forteresses`, `ex06_incendium`, `ex07_oceans`, `ex08_merveilles`, `x05_end` | XP 300 + item `minecraft:diamond` ×4 | Capstone explorateurs : les deux lieux les plus reculés (End et Nether profond). |

### 8.5 `profondeurs` — Profondeurs (ordre 13, icône `spelunkery:depth_gauge`, 8 quêtes)

Thème : minage, spéléologie, Autre Côté — Spelunkery × Deeper and Darker.

| Ordre | ID | Titre | Objectifs | Prérequis | Récompense | Lien / note |
|---:|---|---|---|---|---|---|
| 1 | `pr01_equipement` | L'équipement du spéléologue | `F spelunkery:depth_gauge ×1` — « Fabriquer un profondimètre » ; `F spelunkery:parachute ×1` — « Fabriquer un parachute » | `p05_four` | XP 50 | Spelunkery : mesurer la profondeur et survivre aux ravins. |
| 2 | `pr02_burins` | Burins & aimant | `F spelunkery:flint_hammer_and_chisel ×1` — « Fabriquer un marteau-burin en silex » ; `F spelunkery:magnetic_compass ×1` — « Fabriquer une boussole magnétique » | `pr01_equipement` | XP 70 | Spelunkery : casser les blocs mous et repérer la magnétite. |
| 3 | `pr03_aimant` | Aimant & foreuse compacte | `F spelunkery:item_magnet ×1` — « Fabriquer un aimant à objets » ; `F spelunkery:compression_blast_miner ×1` — « Fabriquer une foreuse à compression » | `pr02_burins` | XP 80 | Spelunkery : récolter et miner plus vite. |
| 4 | `pr04_echo_fork` | Écho des profondeurs | `F spelunkery:echo_fork ×1` — « Fabriquer une fourche à écho » ; `F spelunkery:obsidian_hammer_and_chisel ×1` — « Fabriquer un marteau-burin en obsidienne » | `pr03_aimant` | XP 90 | Spelunkery : l'outil d'écho et le burin ultime. |
| 5 | `pr05_autre_cote` | L'Autre Côté | `VD deeperdarker:otherside ×1` — « Entrer dans l'Autre Côté » (icône `minecraft:sculk`) | `pr04_echo_fork` | XP 120 | Deeper and Darker : l'Autre Côté est la dimension des profondeurs ; prévoir de quoi survivre au sculk. |
| 6 | `pr06_temple_ancien` | Le temple ancien | `VS deeperdarker:ancient_temple ×1` — « Explorer un temple ancien » (icône `minecraft:sculk_catalyst`) ; `O deeperdarker:warden_carapace ×1` — « Obtenir une carapace de Warden » | `pr05_autre_cote` | XP 100 | Deeper and Darker : la carapace se trouve dans les coffres du temple ancien. |
| 7 | `pr07_echos_renforces` | Échos renforcés | `F deeperdarker:reinforced_echo_shard ×1` — « Fabriquer un éclat d'écho renforcé » ; `F deeperdarker:ancient_compass ×1` — « Fabriquer la boussole antique » | `pr06_temple_ancien` | XP 100 | Deeper and Darker : éclat renforcé (carapace + écho + membrane) et boussole antique. |
| 8 | `pr08_resonarium` | Maître de l'Autre Côté | `O deeperdarker:resonarium_pickaxe ×1` — « Obtenir une pioche en résonarium » ; `O deeperdarker:resonarium_chestplate ×1` — « Obtenir un plastron en résonarium » ; `VB deeperdarker:echoing_forest ×1` — « Visiter la Forêt des échos » (icône `deeperdarker:echo_planks`) | `pr07_echos_renforces` | XP 200 + item `deeperdarker:reinforced_echo_shard` ×2 | Capstone profondeurs : le résonarium provient des Sludges ; équipement par forge (smithing → obtenir). |

### 8.6 `armurerie` — Armurerie (ordre 14, icône `simplyswords:diamond_claymore`, 9 quêtes)

Thème : équipement et panoplies — Immersive Armors × Simply Swords × Advanced Netherite × templates Aquamirae. Pont Acte 2 → Acte 3 : les quêtes avancées (`ar07`–`ar09`) demandent l'exploration océanique et le Netherite avancé.

| Ordre | ID | Titre | Objectifs | Prérequis | Récompense | Lien / note |
|---:|---|---|---|---|---|---|
| 1 | `ar01_steampunk` | Style steampunk | `F immersive_armors:steampunk_helmet ×1` — « Fabriquer un casque steampunk » ; `F immersive_armors:steampunk_chestplate ×1` — « Fabriquer un plastron steampunk » | `cr08_fer_industriel` | XP 80 | Immersive Armors × Create Deco : après le fer industriel, place aux armures steampunk (or, redstone, piston). |
| 2 | `ar02_colosses` | Guerrier & colosse | `F immersive_armors:warrior_chestplate ×1` — « Fabriquer un plastron de guerrier » ; `F immersive_armors:heavy_chestplate ×1` — « Fabriquer un plastron lourd » | `ar01_steampunk` | XP 90 | Immersive Armors : les plastrons robustes. |
| 3 | `ar03_arcanes` | Robe & ossements | `F immersive_armors:robe_chestplate ×1` — « Fabriquer une robe de mage » ; `F immersive_armors:bone_chestplate ×1` — « Fabriquer un plastron en os » | `ar01_steampunk` | XP 90 | Immersive Armors : côté mage et côté nécromant. |
| 4 | `ar04_acier` | Acier & fer | `F simplyswords:iron_longsword ×1` — « Fabriquer une épée longue en fer » ; `F simplyswords:iron_rapier ×1` — « Fabriquer une rapière en fer » ; `F simplyswords:iron_claymore ×1` — « Fabriquer une claymore en fer » | `p05_four` | XP 60 | Simply Swords : première panoplie de lames en fer ; prérequis des boss (`bo01`). |
| 5 | `ar05_exotiques` | Hallebarde & coutelas | `F simplyswords:iron_halberd ×1` — « Fabriquer une hallebarde en fer » ; `F simplyswords:iron_warglaive ×1` — « Fabriquer un glaive de guerre en fer » ; `F simplyswords:iron_cutlass ×1` — « Fabriquer un coutelas en fer » | `ar04_acier` | XP 70 | Simply Swords : armes exotiques en fer. |
| 6 | `ar06_diamant` | L'arsenal de diamant | `F simplyswords:diamond_claymore ×1` — « Fabriquer une claymore en diamant » ; `F simplyswords:diamond_glaive ×1` — « Fabriquer un glaive en diamant » ; `F simplyswords:diamond_longsword ×1` — « Fabriquer une épée longue en diamant » | `ar05_exotiques`, `x01_diamants` | XP 100 | Simply Swords × diamants : passer à l'arsenal de diamant. |
| 7 | `ar07_abyssal` | Trempe abyssale | `O aquamirae:terrible_upgrade_smithing_template ×1` — « Obtenir un modèle de forge terrible » ; `F aquamirae:abyssal_upgrade_smithing_template ×1` — « Fabriquer un modèle de forge abyssal » | `ar06_diamant`, `ex07_oceans` | XP 140 | Aquamirae : le modèle terrible vient des bourses pirates/trésors ; l'abyssal se fabrique en grille (shaped) autour du modèle terrible avec 4 éclats de cimetière de navires (`ship_graveyard_echo`) et 4 améthystes abyssales (`abyssal_amethyst`). |
| 8 | `ar08_trempe_ultime` | Trempe ultime | `O simplyswords:netherite_claymore ×1` — « Obtenir une claymore en Netherite » ; `O advancednetherite:netherite_diamond_chestplate ×1` — « Obtenir un plastron Netherite-diamant » ; `O advancednetherite:netherite_emerald_chestplate ×1` — « Obtenir un plastron Netherite-émeraude » | `ar06_diamant`, `x07_netherite_avancee` | XP 150 | Simply Swords × Advanced Netherite : forge (smithing) des armes et armures ultimes. |
| 9 | `ar09_arsenal` | L'arsenal complet | `O advancednetherite:netherite_iron_chestplate ×1` — « Obtenir un plastron Netherite-fer » ; `O advancednetherite:netherite_gold_chestplate ×1` — « Obtenir un plastron Netherite-or » | `ar08_trempe_ultime`, `x08_netherite_fer_or` | XP 200 + item `minecraft:netherite_scrap` ×2 | Capstone armurerie : complète les quatre plastrons Advanced Netherite. |

### 8.7 `boss` — Boss & légendes (ordre 15, icône `born_in_chaos_v1:lord_pumpkinheads_lamp`, 15 quêtes)

Thème : chasse aux boss et élites — Mowzie's Mobs, Born in Chaos, Mutant Monsters, Friends & Foes, Aquamirae, Iron's Spellbooks, Warden. Les objectifs `T` sont des `entity_kill` ; chaque entité a été vérifiée dans les jars. Les icônes sont des items vanilla ou du pack.

| Ordre | ID | Titre | Objectifs | Prérequis | Récompense | Lien / note |
|---:|---|---|---|---|---|---|
| 1 | `bo01_wroughtnaut` | Le Colosse de fer | `T mowziesmobs:ferrous_wroughtnaut ×1` — « Vaincre le Ferrous Wroughtnaut » (icône `minecraft:iron_block`) | `ar04_acier` | XP 150 | Mowzie's Mobs : dans une chambre de fer (Wrought Chamber) ; prépare toute la branche boss. |
| 2 | `bo02_frostmaw` | Le Croc-de-Givre | `T mowziesmobs:frostmaw ×1` — « Vaincre Frostmaw » (icône `minecraft:blue_ice`) | `bo01_wroughtnaut` | XP 180 | Mowzie's Mobs : boss des glaces. |
| 3 | `bo03_umvuthi_naga` | Le Naga et l'Oiseau-Soleil | `T mowziesmobs:umvuthi ×1` — « Vaincre Umvuthi, l'Oiseau-Soleil » (icône `minecraft:feather`) ; `T mowziesmobs:naga ×1` — « Vaincre le Naga » (icône `minecraft:green_dye`) | `bo01_wroughtnaut` | XP 200 | Mowzie's Mobs : Umvuthi et le Naga, deux gardiens redoutables. |
| 4 | `bo04_sir_pumpkinhead` | Sir Pumpkinhead | `T born_in_chaos_v1:sir_pumpkinhead ×1` — « Vaincre Sir Pumpkinhead » (icône `minecraft:carved_pumpkin`) | `bo01_wroughtnaut` | XP 150 | Born in Chaos : entrée de la chaîne des terreurs. |
| 5 | `bo05_chevalier_chaos` | Le Chevalier du Chaos | `T born_in_chaos_v1:fallen_chaos_knight ×1` — « Vaincre le Fallen Chaos Knight » (icône `minecraft:iron_sword`) | `bo04_sir_pumpkinhead` | XP 180 | Born in Chaos : chevalier corrompu. |
| 6 | `bo06_lifestealer` | Le Dévoreur & le Traqueur | `T born_in_chaos_v1:lifestealer ×1` — « Vaincre le Lifestealer » (icône `minecraft:rotten_flesh`) ; `T born_in_chaos_v1:nightmare_stalker ×1` — « Vaincre le Nightmare Stalker » (icône `minecraft:black_dye`) | `bo05_chevalier_chaos` | XP 220 | Born in Chaos : deux créatures de cauchemar. |
| 7 | `bo07_bonescaller_krampus` | Le Grand Invocateur & Krampus | `T born_in_chaos_v1:supreme_bonescaller ×1` — « Vaincre le Supreme Bonescaller » (icône `minecraft:bone`) ; `T born_in_chaos_v1:krampus ×1` — « Vaincre Krampus » (icône `minecraft:snowball`) | `bo05_chevalier_chaos` | XP 220 | Born in Chaos : nécromancie et terreur hivernale. |
| 8 | `bo08_lord_pumpkinhead` | Le Seigneur des Citrouilles | `T born_in_chaos_v1:lord_pumpkinhead ×1` — « Vaincre le Lord Pumpkinhead » (icône `born_in_chaos_v1:lord_pumpkinheads_lamp`) | `bo06_lifestealer`, `bo07_bonescaller_krampus` | XP 300 + item `born_in_chaos_v1:lord_pumpkinheads_lamp` ×1 | Apogée de Born in Chaos ; la lampe récompense le vainqueur. |
| 9 | `bo09_mutants` | Les Mutants déchaînés | `T mutantmonsters:mutant_zombie ×1` — « Vaincre un zombie mutant » (icône `minecraft:rotten_flesh`) ; `T mutantmonsters:mutant_creeper ×1` — « Vaincre un creeper mutant » (icône `minecraft:gunpowder`) ; `T mutantmonsters:mutant_skeleton ×1` — « Vaincre un squelette mutant » (icône `minecraft:bone`) ; `T mutantmonsters:mutant_enderman ×1` — « Vaincre un enderman mutant » (icône `minecraft:ender_pearl`) | `bo01_wroughtnaut` | XP 250 | Mutant Monsters : les quatre mutants classiques. |
| 10 | `bo10_trois_fleaux` | Le Feu, la Glace et l'Illusion | `T friendsandfoes:wildfire ×1` — « Vaincre un Wildfire » (icône `minecraft:blaze_powder`) ; `T friendsandfoes:iceologer ×1` — « Vaincre un Iceologer » (icône `minecraft:packed_ice`) ; `T friendsandfoes:illusioner ×1` — « Vaincre un Illusioner » (icône `minecraft:bow`) | `x02_nether` | XP 250 | Friends & Foes : le Wildfire au Nether, l'Iceologer et l'Illusioner en surface. |
| 11 | `bo11_cornelia_maze` | Les Reines des glaces | `T aquamirae:captain_cornelia ×1` — « Vaincre le Capitaine Cornelia » (icône `minecraft:heart_of_the_sea`) ; `T aquamirae:maze_mother ×1` — « Vaincre la Maze Mother » (icône `minecraft:prismarine_shard`) | `ex07_oceans` | XP 220 | Aquamirae : les boss du labyrinthe de glace ; lien avec `t08_oceanographe`. |
| 12 | `bo12_shipbreaker` | Le Briseur de Navires | `T aquamirae:shipbreaker ×1` — « Vaincre le Shipbreaker » (icône `minecraft:iron_axe`) | `bo11_cornelia_maze` | XP 280 | Aquamirae : le boss final des mers glacées. |
| 13 | `bo13_echo_tyros` | L'Écho de Tyros | `T irons_spellbooks:fire_boss ×1` — « Vaincre l'Écho de Tyros, Premier Porteur de Flamme » (icône `minecraft:fire_charge`) | `bo01_wroughtnaut`, `m08_grimoire_fer` | XP 260 | Iron's Spellbooks : boss de la citadelle enflammée. |
| 14 | `bo14_dead_king` | Le Roi Mort | `T irons_spellbooks:dead_king ×1` — « Vaincre le Dead King » (icône `minecraft:wither_skeleton_skull`) ; `F irons_spellbooks:dead_king_phylactery ×1` — « Fabriquer le phylactère du Roi Mort » | `bo13_echo_tyros` | XP 320 + item `irons_spellbooks:arcane_ingot` ×4 | Iron's Spellbooks : vaincre le Roi Mort et assembler son phylactère (éclats du boss + lanterne des âmes). |
| 15 | `bo15_legende` | La Légende de l'Atelier | `T minecraft:warden ×1` — « Vaincre le Warden » (icône `minecraft:sculk`) | `bo08_lord_pumpkinhead`, `bo09_mutants`, `bo10_trois_fleaux`, `bo12_shipbreaker`, `bo14_dead_king` | XP 1000 + item `minecraft:nether_star` ×1 | Capstone du parcours : toutes les légendes vaincues, le Warden scelle le défi. |

---

## 9. Matrice des liens inter-mods

| Pont | Quêtes concernées | Effet recherché |
|---|---|---|
| Eau → ferme | `e06_filtre_sable` → `e07_source` | L'eau purifiée sert à arroser automatiquement (`farm_and_charm:water_sprinkler`). |
| Ferme → boissons → cuisine | `f07_verger` → `f08_pressoir` → `c10_accord_vins` ; `c09_boulangerie` → `c10_accord_vins` | La chaîne Vinery (pressoir, cuve, casier) alimente les accords mets-vins Candlelight. |
| Ferme → compagnons | `f09_poulailler` ; `a06_oiseaux` | Élevage de poules Farm & Charm et oiseaux Hybrid Birds. |
| Cuisine ↔ boissons/épicerie | `c11_salon_the`, `c12_douceurs_verger` | Herbal Brews (thé), Rustic Delight (pancakes, cheesecake), Farmer's Delight. |
| Eau/ferme → cuisine | `c09_boulangerie`, `c10_accord_vins`, `c11_salon_the` | Prérequis croisés `f03_ferme_charme` / `f08_pressoir` / `c04_cuisine_equipee`. |
| Compagnons (faune) | `a06`–`a11` | Hybrid Birds, Cozy's Improved Cats, Doggy Talents, Critters & Companions, Naturalist, WilderNature reliés entre eux. |
| Create → addons | `cr08` (Createdeco) → `cr09` (logistique) → `cr10` (Aeronautics) → `cr11` (Simulated) → `cr12` (Offroad) | Fer industriel, colis, enveloppes, cockpit, roues. |
| Create → armurerie | `cr08_fer_industriel` → `ar01_steampunk` | Le fer industriel devient armure steampunk. |
| Create → navigation | `cr03_presse` → `n11_altimetre` | L'altimètre Supplementaries et le capteur Simulated relient navigation et aéronautique. |
| Navigation → exploration | `n09_boussoles` (Explorers/Nature's Compass) ; `n02_voilier` → `ex01_campements` ; `n03_coggue` → `ex07_oceans` | Boussoles et embarcations préparent les grands déplacements. |
| Magie → métiers | `m01_essence` → `t06_alchimiste` ; `m02_grimoire` → `t07_occultiste` | Les tables d'alchimiste/occultiste Village's Plus s'appuient sur Iron's Spellbooks. |
| Magie → Nether → grimoires | `x02_nether` → `m10_grimoires_pouvoir` (hogskin) | Les grimoires or/diamant nécessitent le Nether. |
| Magie → boss | `m08_grimoire_fer` → `bo13_echo_tyros` | Préparer la magie avant d'affronter l'Écho de Tyros et le Roi Mort. |
| Au-delà → armurerie | `x07_netherite_avancee` → `ar08_trempe_ultime` ; `x08_netherite_fer_or` → `ar09_arsenal` | Les lingots Netherite avancés servent aux plastrons. |
| Océans → armurerie/boss | `ex07_oceans` → `ar07_abyssal`, `bo11_cornelia_maze` | Épaves/avant-postes pirates → templates abyssaux et boss Aquamirae. |
| Village/quotidien → métiers | `q03_mobilier` → `q09_village` ; `t01`–`t12` | Village Taverns, Village's Plus, tables de métiers et échanges villageois. |
| Construction ↔ ferme/quotidien | `b01`–`b09` (référence implicite à `p03_etabli`, `b02_toits` pour `b06`) | Construction Wand, Macaw's, Copycats/FramedBlocks. |
| Exploration → profondeurs/boss | `ex06_incendium` → `bo10` ; `ex05` → `bo01` ; `pr05` → `pr06` → `pr07` → `pr08` ; `bo15` | Progression géographique et boss liée aux lieux visités. |
| Profondeurs → boss final | `pr06_temple_ancien` (carapace) / `bo15_legende` (Warden) | Le Warden est le boss final du parcours ; Deeper and Darker fournit l'équipement et le lore. |

---

## 10. Implémentation prévue dans `tools/build_overrides.py`

Tout se fait dans `build_questlog()` (lignes ~1441–1846), sans nouveau fichier de configuration ni nouveau mod :

1. **Métadonnées chapitres** : conserver le tuple existant `(cid, name, icon, order, is_default)` pour les 9 chapitres actuels ; ajouter les 7 tuples :
   - `quotidien` : `"Quotidien & confort"`, `comforts:hammock_white`, order 9
   - `metiers` : `"Métiers & artisanat"`, `chipped:alchemy_bench`, order 10
   - `batisseurs` : `"Bâtisseurs"`, `constructionwand:diamond_wand`, order 11
   - `explorateurs` : `"Explorateurs"`, `explorerscompass:explorerscompass`, order 12
   - `profondeurs` : `"Profondeurs"`, `spelunkery:depth_gauge`, order 13
   - `armurerie` : `"Armurerie"`, `simplyswords:diamond_claymore`, order 14
   - `boss` : `"Boss & légendes"`, `born_in_chaos_v1:lord_pumpkinheads_lamp`, order 15
   Tous `is_default=False`, `hidden=False`, `translatable=False`.
2. **Helpers à ajouter** (à côté des helpers existants `obj_obtain`, `obj_craft`, `obj_place`, `obj_use`, `obj_tame`, `obj_breed`, `obj_dim`, `obj_read`, `req_quest`, `rew_xp`, `rew_item`) :
   - `obj_kill(entity, label, icon, count=1)` → `{"type":"questlog:entity_kill","entity":entity,"required_amount":count,"display":{"name":label,"icon":{"item":icon},"translatable":False}}`.
   - `obj_visit_biome(biome, label, icon)` → `questlog:visit_biome` avec `"biome": biome`, `"required_amount": 1`.
   - `obj_visit_structure(structure, label, icon)` → `questlog:visit_structure` avec `"structure": structure`, `"required_amount": 1`.
   - `obj_stat(stat, label, icon, count=1, retroactive=True)` → `questlog:stat` avec `"stat": stat`, `"retroactive": retroactive`, `"required_amount": count`. **Toujours** inclure la clé `retroactive` dans le JSON pour les nouveaux objectifs stat. Deux statistiques sont utilisées : `minecraft:traded_with_villager` (q09 : ×8 ; t12 : ×20) et `minecraft:talked_to_villager` (t12 : ×10) — soit trois objectifs `S`, tous avec `retroactive: true` (totaux de vie : les échanges et discussions déjà effectués comptent, 8 à 20 échanges et 10 discussions restent accessibles tôt).
   - `req_quests(*qids)` (ou accepter une liste dans `req_quest` sans casser l'existant) → liste de dicts `quest_complete` pour les prérequis multiples.
   - Les helpers existants `obj_craft`/`obj_obtain`/`obj_read`/`obj_breed`/`obj_dim` restent inchangés et servent aux nouveaux usages.
3. **Règles de choix `F` vs `O`** : appliquer strictement la légende de la section 5. En cas de doute, `O` (`item_obtain`) plutôt que `F` : c'est le choix qui garantit le fonctionnement pour les recettes custom/stonecutting/smithing.
4. **Ordre d'écriture** : dans `build_questlog()`, ajouter les 31 quêtes à la suite des listes existantes de chaque chapitre, puis les blocs des 7 nouveaux chapitres ; suppression/régénération complète de `pack_overrides/config/questlog/` comme aujourd'hui par `main()`.
5. **Aucun autre changement de code pack** : ne pas modifier `tools/publish_pack.py` au-delà du bump de version v1.6.0 (section 12), ne pas toucher `tools/build_server_pack.py`.

---

## 11. Plan de validation

### 11.1 Validation statique (avant lancement serveur)

1. `python tools/build_overrides.py` s'exécute sans erreur et régénère `pack_overrides/config/questlog/`.
2. Vérifier les fichiers générés :
   - `chapters/` : **16** fichiers JSON (`main`, `eau_pure`, `cuisine`, `ferme_saisons`, `compagnons`, `create`, `magie`, `au_dela`, `navigation`, `quotidien`, `metiers`, `batisseurs`, `explorateurs`, `profondeurs`, `armurerie`, `boss`) ;
   - `quests/` : **163** fichiers JSON plats, IDs uniques.
3. Script de contrôle ponctuel (exécuté à la main ou via un script temporaire, sans être forcément commité) :
   - les 60 fichiers de quêtes existantes sont **identiques** au JSON d'avant (`git` ou comparaison avec une sauvegarde) ;
   - les 9 fichiers de chapitres existants sont inchangés ;
   - chaque `chapter` référence un chapitre existant ; chaque `requirements[].quest` référence une quête existante (préfixe `questlog:`) ; aucun cycle ;
   - `sort_order` contigu 1..N par chapitre ;
   - chaque objectif a un `type` supporté, un `required_amount`, un `display.name` non vide et `display.icon.item` ; tous les IDs moddés existent dans `mods_index.pkl` (items/blocs/entités/structures/biomes) ; les IDs vanilla utilisés sont valides en 1.21.1 ;
   - aucun objectif `item_craft` créé dans ce lot ne vise une recette dont le type n'est pas `crafting_shaped`, `crafting_shapeless` ou `smelting` (croiser avec l'index des recettes) ; vérifier aussi que l'item n'est pas déjà ingrédient de sa seule recette standard (pas de dépendance circulaire : cas `scarecrow`, `globe` écartés) ;
   - les objectifs `stat` nouveaux contiennent explicitement `"retroactive": true` (trois objectifs attendus) ;
   - les objectifs `visit_biome`/`visit_structure` contiennent des IDs bruts (pas de `#`).
4. Vérifier qu'aucun fichier hors `config/questlog` n'est modifié dans les overrides par cette étape (hors manifest/overrides bundle régénéré par le pipeline de publication).

### 11.2 Validation serveur dédié

1. Lancer le serveur de test avec Java 21 et l'argfile NeoForge 21.1.268 comme lors des validations précédentes.
2. Attendre `Done (...)` puis vérifier le log Questlog : **`Loaded 163 quests and 16 chapters`** (formulation « Loaded N quests and M chapters from config. ») et **zéro** ligne `QUESTLOG ERROR: Failed to load quest` / « Broken Quest ».
3. Exécuter `/questlog reload` (si la console/le joueur de test le permet) et confirmer qu'un rechargement propre ne produit aucune erreur.
4. Contrôler visuellement (client ou commande si disponible) : les 16 chapitres apparaissent dans le bon ordre, les 7 nouveaux chapitres ont leurs icônes, les quêtes non débloquées restent masquées/verrouillées selon les prérequis.
5. Arrêter proprement le serveur (`stop`).

### 11.3 Critères d'acceptation

- [ ] 60 quêtes existantes intactes ; 9 chapitres existants intacts.
- [ ] 31 ajouts dans 8 chapitres existants + 72 quêtes dans 7 nouveaux chapitres = **163 quêtes / 16 chapitres**.
- [ ] Aucune erreur de chargement Questlog ; log serveur conforme.
- [ ] Toutes les cibles/icônes/prérequis valides ; pas de cycle ; pas de `item_craft` sur recette custom.
- [ ] Site, README et `docs/pack_data.json` à jour pour la v1.6.0 (16 chapitres, 163 quêtes).
- [ ] Release v1.6.0 publiée (Setup + sha256 + overrides/manifest) ; assets v1.5.0 du serveur intacts ; Beyond Depth intact.

---

## 12. Plan de livraison v1.6.0

1. **Bump de version (uniquement)** :
   - `app/sources.py` : `APP_VERSION = "1.6.0"` et `PACK_VERSION = "1.6.0"`.
   - `tools/publish_pack.py` : `PACK_VERSION = "1.6.0"` (le manifest sera régénéré avec les nouveaux overrides).
   - Pas d'autre point de version applicatif (pas de `app/build_pack.py`, `version.py` ou `updater.py` dans ce dépôt).
2. **Construction des overrides** : régénérer `config/questlog` via `tools/build_overrides.py`, puis publier les overrides/manifest avec `publish_pack.py` selon le pipeline v1.5.1 (nouvel asset `ads_overrides_<sha12>.zip` sur la release `pack-v1`, mise à jour de `pack/manifest.json`, conservation des assets mods existants). Les anciens overrides de la release `pack-v1` peuvent rester ou être nettoyés selon la procédure habituelle ; ne pas toucher aux assets `ads_overrides_21a653425d83.zip` encore référencés par une version antérieure si le pipeline les conserve.
3. **Setup v1.6.0** : reconstruire l'exécutable avec le pipeline PyInstaller existant, vérifier `--version` → « Atelier des Saisons 1.6.0 — pack 1.6.0 », publier la release GitHub `v1.6.0` avec `AtelierDesSaisons-Setup.exe` et `AtelierDesSaisons-Setup.exe.sha256` (procédure identique à v1.5.1).
4. **Documentation** :
   - `README.md` : version 1.6.0, 16 chapitres / 163 quêtes, description des 7 nouveaux chapitres et des ponts inter-mods, notes de test.
   - `docs/index.html` : mentions de version, compteurs (16 chapitres, 163 quêtes), liste des chapitres/actes, boutique/notes.
   - `docs/pack_data.json` : `"version":"1.6.0"`, compteurs de quêtes/chapitres, contenu.
5. **À ne pas toucher** :
   - `AtelierDesSaisons-Server-v1.5.0.zip` et son `.sha256` (assets de la release v1.5.0), le serveur VeryCloud `game.verycloud.fr:25577`, l'instance Beyond Depth, l'installateur/raccourci déjà installés, la configuration graphique.
   - Ne pas exécuter `tools/build_server_pack.py` dans cette itération (le README de ce script pourra être mis à jour plus tard sans régénérer le zip v1.5.0 ; laisser `NAME` inchangé).
6. **Rollback** : en cas de problème, rétablir `PACK_VERSION`/`APP_VERSION` précédents, supprimer les nouveaux assets overrides et republier le manifest 1.5.1 ; ne jamais écraser les assets v1.5.0 du serveur.

---

## 13. Risques, incertitudes & fallbacks

| Risque | Probabilité | Mitigation / fallback prévu |
|---|---|---|
| Un ID de recette `F` ne déclenche pas `item_craft` (recette custom) | Faible (choix `F` limité aux recettes `crafting_shaped/shapeless` vérifiées) | Basculer l'objectif en `O` (`item_obtain`) ; le libellé devient « Obtenir … ». |
| `visit_structure` ne se déclenche pas pour une structure donnée | Faible (IDs vérifiés dans les jars) | Remplacer par `visit_biome` équivalent ou `visit_dimension`, ou retirer l'objectif en gardant un autre objectif de la quête. |
| `entity_kill` sur un boss peu fréquent (ex. Krampus, Lord Pumpkinhead) | Moyenne (IDs d'entités enregistrées vérifiés dans les jars ; fréquence et conditions d'apparition à confirmer en jeu) | La quête reste valide ; la description indique le contexte connu. Fallback : remplacer par une entité voisine plus commune du même mod (`born_in_chaos_v1` en compte 86) ou retirer l'objectif. |
| `ar07_abyssal` : template terrible introuvable | Faible (loot confirmé dans `stashes/pirate_pouch.json` et `stashes/treasure_pouch.json`) | Fallback : objectif `O aquamirae:ship_graveyard_echo ×1` (loot confirmé sur plusieurs entités Aquamirae) à la place. |
| `m10_grimoires_pouvoir` : hogskin (Nether) bloque un joueur | Faible | Prérequis `x02_nether` déjà explicite ; description explique d'où vient le hogskin. |
| Surcharge visuelle du Questlog (16 chapitres) | Faible | Chapitres ordonnés par actes, icônes distinctes, pas de quêtes « doublons » dans un même chapitre. |
| Oubli de bump ou de documentation | Faible | Checklist section 11.3 et plan section 12. |

Aucun point bloquant identifié : toutes les cibles d'objectifs (items, entités, structures, biomes, dimension) et tous les types de recettes ont été vérifiés dans les données du pack le 2026-12-25.

---

## 14. Explicitement laissé au builder

- La **rédaction des descriptions françaises** (2–4 phrases) de chacune des 103 nouvelles quêtes, à partir du titre, des objectifs et de la colonne « Lien / note ».
- Le **nommage interne des helpers** et la factorisation du code dans `build_questlog()` (tant que le JSON généré respecte le présent document).
- L'**ordre des commits**, les messages de commit et l'exécution des commandes de build/validation/publication.
- La **formulation éditoriale** des notes de version (README, site) et l'habillage graphique éventuel du site, sans changer les faits (16 chapitres, 163 quêtes, v1.6.0).
- Les **tests manuels en jeu** complémentaires (ressenti de progression, équilibrage des XP) : les valeurs du document sont la référence, toute modification ultérieure devra être signalée.

---

## 15. Décision demandée

Valider ce document de conception pour lancer l'implémentation (skill `writing-plans` puis réalisation dans `tools/build_overrides.py`, validation serveur, livraison v1.6.0). Toute remarque sur les objectifs, prérequis, récompenses ou le découpage des chapitres doit être faite **avant** le début de l'implémentation.
