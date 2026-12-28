# Atelier des Saisons

**Version client : 1.10.0** · Minecraft 1.21.1 · NeoForge 21.1.268 · 217 mods.

Les **Chroniques de l’Atelier** utilisent FTB Quests : 22 chapitres et 192 quêtes en français, quatre actes, une progression des armes aux cinq chapitres dédiés aux Colosses de Bosses’Rise et des trésors supplémentaires dans 30 types de coffres. Les minerais ×3 restent actifs dans les nouveaux chunks.

La migration conserve les mondes et les réglages, mais **la progression Questlog n’est pas transférée automatiquement** vers FTB Quests. Sauvegarde tes mondes avant la mise à jour.

**Serveur :** le serveur et le pack serveur v1.5.0 ne sont pas mis à jour avec cette version. Le client v1.10.0 et le serveur v1.5.0 ne sont pas alignés ; leur mise en compatibilité sera réalisée séparément.

Téléchargement : [Setup client](https://github.com/eladiouf/atelier-des-saisons-launcher/releases/latest/download/AtelierDesSaisons-Setup.exe). **Brouillon v1.10.0 local, non publié : le Setup reste à reconstruire avant publication.** SHA-256 du Setup v1.9.0 actuellement publié : `e8029e0529f46206100ac06522168096a28e3f920fbd0cdd24e5508ae60d64e0`.

Les fichiers FTB sont téléchargés depuis le dépôt officiel FTB. Aeronautics Hot Air Fix, sous licence 0BSD, contient un correctif de compatibilité pour la fermeture de Small Ships.

## Nouveautés v1.10.0 — Les Colosses de Bosses’Rise

> **Brouillon local — non publié.** Manifeste, bundle d’overrides et documentation préparés en local ; aucun upload, aucune release et aucun asset existant modifié.

- **Bosses’Rise 2.1.2** (NeoForge 1.21.1, catégorie `Hostilité`, fichier `block_factorys_bosses-2.1.2-neo-1.21.1.jar`, 23 943 105 octets, SHA-256 `9e230bd509e7aeb3af4c08125db0340734c0179d83483649a16e45c0ea085e8c`) ajoute **5 boss** : Ashlord le Dragon infernal, Nerakyss le Kraken, Sirok le Ver des sables, Skor le Yéti et Helvar le Chevalier des enfers. Traduction française complète (308 clés) fournie par `AtelierFrancais`. GeckoLib 4.9.6 était déjà présent : **217 mods** (174 contenus + 43 bibliothèques), un seul ajout.
- **5 chapitres dédiés aux Colosses** (groupe Épreuves, après « Boss » : **Ashlord**, **Nerakyss**, **Sirok**, **Skor**, **Helvar**) : chaque chapitre déroule le parcours complet **préparation → localisation de la structure → victoire** (`co01_ashlord` à `co05_helvar`, avec étape équipage pirate pour Nerakyss et clé d’Arène pour Helvar), débloqué en parallèle par `bo15_legende` (Warden), puis **« Unbound »** (`co06_unbound`, checkmark dans `helvar`) qui exige les cinq boss. La Chronique IV « Le Cœur » (`h04_hiver`) dépend désormais aussi d’« Unbound ». Total : **22 chapitres et 192 quêtes** (18 nouvelles), identifiants de victoire conservés.
- **Ajustements** : les descriptions de `bo15_legende`, `bo16_ender_dragon` et `h04_hiver` mentionnent les cinq Colosses comme ultime défi ; « Unbound » utilise une forme diamant.
- **Pack** : `pack/manifest.json` régénéré en 1.10.0 (217 fichiers) avec le bundle local `ads_overrides_efa6cb4d3cd1.zip` (861 fichiers, 2 065 369 octets, SHA-256 `efa6cb4d3cd154fab2d5621ef4c8d3f33843f54bac6c9369bd5fe7d33e0f47cc`) ; Bosses’Rise est servi depuis le CDN Modrinth (aucun nouvel asset).

## Nouveautés v1.7.0 — Minerais ×3

- **Taux d'apparition des minerais multiplié par 3** dans l'**Overworld** et le **Nether** (vanilla + mods) grâce à un nouveau datapack Paxi **`atelier_minerais`** : 39 `placed_feature` reçoivent en tête de leur placement un `minecraft:count` de 3, qui rejoue 3 fois chaque tentative de dépôt (position, hauteur, biome, rareté) **sans changer** les blocs, la taille des filons ni les `configured_feature`.
- **Minerais concernés** : charbon, cuivre, diamant, émeraude, or, fer, lapis et redstone vanilla ; or, quartz et débris antiques du Nether ; charbon Terralith (`cave/fungal/ore_coal_extra`) ; zinc Create ; mithril Iron's Spellbooks ; diamant infecté Born in Chaos ; diamant de lave, aquifère et grandes veines Spelunkery (charbon, émeraude, or, lapis) ; sels Expanded Delight, Cultural Delights et Spelunkery.
- **Volontairement inchangés** : géodes (Spelunkery, Terralith), décorations et structures Terralith (skylands, volcano, boulders…), strates décoratives Create, minerais de roche Spelunkery (`noise_iron`, `noise_salt` déterministes), dimension Autre Côté (`deeperdarker`), biomes, structures et `configured_feature`.
- **Effet** : uniquement sur les **nouveaux chunks** (les chunks déjà générés ne changent pas) ; **203 mods inchangés**, aucune dépendance ajoutée.
- **Serveur dédié (VeryCloud)** : en solo/LAN, le datapack côté client suffit ; sur un serveur dédié, copie le dossier `config/paxi/datapacks/atelier_minerais/` dans `config/paxi/datapacks/` du serveur (le pack serveur v1.5.0 publié reste inchangé).

## Nouveautés v1.6.0 — Parcours élargi (Questlog)

- **« Le Parcours de l'Atelier » passe à 17 chapitres et 163 quêtes en français** (contre 9 chapitres / 60 quêtes) : les 60 quêtes existantes sont conservées à l'identique et **103 nouvelles quêtes** les prolongent (31 extensions + 72 dans 7 nouveaux chapitres).
- **7 nouveaux chapitres** : *Quotidien & confort* (10), *Métiers & artisanat* (12), *Bâtisseurs* (9), *Explorateurs* (9), *Profondeurs* (8), *Armurerie* (9), *Boss & légendes* (15).
- **8 chapitres existants prolongés** : Eau pure & gourde (+1), Saveurs de saison (+4), Ferme & saisons (+4), Compagnons (+6), L'engrenage Create (+6), Apprenti sorcier (+5), Au-delà (+2), Navigation & stockage (+3).
- **Des ponts entre mods** : l'eau purifiée alimente l'arroseur Farm & Charm ; le pressoir Vinery rejoint l'accord mets & vins Candlelight ; le fer industriel Create Deco mène aux armures steampunk ; les tables Chipped et Village's Plus croisent la magie d'Iron's Spells ; l'exploration des océans prépare les modèles de forge Aquamirae et l'armurerie ; la Netherite avancée complète l'arsenal ; la chaîne des boss (Mowzie's, Born in Chaos, Mutant Monsters, Friends & Foes, Aquamirae, Iron's Spells, Warden) culmine avec **« La Légende de l'Atelier »**.
- **Nouveaux objectifs** : éliminations (24), élevage, visites de biomes (4) et de structures (17), et 3 statistiques **rétroactives** (les échanges et discussions avec les villageois déjà effectués comptent).
- **Toujours 203 mods** (aucun nouveau mod, aucune montée de version), **100 % français**, aucun coût de performance ajouté ; le **pack serveur reste en v1.5.0** (inchangé, 176 mods).
- **Publication** : overrides `ads_overrides_3fe32e2dc496.zip` (1,46 Mo, 239 fichiers, SHA-256 `3fe32e2dc49650bbc41380e507babf65461e1dd71f56d8614cb9694d99b03ac9`) et manifeste `pack/manifest.json` en **1.6.0** (203 fichiers) ; Setup **v1.6.0** (`AtelierDesSaisons-Setup.exe`, 34 872 423 octets, SHA-256 `82c00659fa468abe9e1ce5b140ba9d28263470baddea98dbd7f314e773374c50`).

### Rappel v1.5.1 — Profil graphique PC modestes

- **Shaders désactivés par défaut** (`config/iris.properties` : `enableShaders=false`, `shaderPack=I Like Vanilla v1.5.0b.zip`, `maxShadowRenderDistance=12`) ; les joueurs avec un bon PC peuvent les activer en jeu avec **K** (ou choisir *Complementary Reimagined* avec **O**).
- **Options par défaut très optimisées (profil v3)** : distance de rendu **8**, simulation **6**, entités **0,5**, ombres d'entités coupées, graphismes **Rapides**, nuages **Rapides**, mipmaps **2**, flou de biome **0** (migration unique automatique depuis v1.0–v1.5.0).
- **Configs mods allégées** : **Sodium** (`FAST` pluie/feuilles, vignette coupée, `cpu_render_ahead_limit: 2`), **Sodium Extra** (`rain_splash: false`, `cloud_distance: 64`), **MoreCulling** (`leavesCullingMode = "DEPTH"`), **Particle Rain** (`400` particules au lieu de `1500`), **Falling Leaves Plus** (taux réduit, disparition immédiate au sol), **Wakes** (résolution `EIGHT`, sans particules), **Flywheel** (`TRI_LINEAR`).

### Rappel v1.5.0 — Forêts & Vergers

- **HT's TreeChop 0.19.3** (`Hands-On & immersion`, FR 100 % via `AtelierFrancais`) : abattage réaliste des arbres (entailles jusqu'à la chute complète, compatible avec les arbres moddés).
- **Tree Giant 2.0.1** (`Exploration & monde`, FR 100 %) : arbres géants occasionnels adaptés à chaque biome.
- **Pam's HarvestCraft 2 - Trees 1.0.4** (`Agriculture & mobilier`, FR 100 %) : **50 arbres fruitiers** (57 fruits/noix, 139 tags `c:` dont 31 `c:fruits/*`) + **34 fruits juteux ajoutés à Thirst Was Reclaimed** (`config/thirst/item_settings.toml`).
- **Correctif Sable VeryCloud** : `config/sable-common.toml` désactive le canal UDP de Sable (`disable_udp_pipeline = true`, `attempt_udp_networking = false`) pour supprimer le spam UDP `Received an invalid packet ID: 254` derrière Docker / VeryCloud.
- **Parcours Questlog** : 2 nouvelles quêtes (*Bûcheron de l'Atelier*, *Le verger aux 50 fruits* → **9 chapitres, 60 quêtes en français**).

### Rappel v1.4.0 — Finition, Multijoueur & Navigation

### Navigation & bateaux (nouvelle catégorie)
- **Small Ships 2.0.2** : coggues, bricks, galères, galions, caravelles et drakkars vanilla+ avec voiles orientables, cales et canons (FR intégré) ;
- **Fish 'N' Ships 1.1.2** : canoës, radeaux, canots, voiliers, brise-glace, navire de pêche et filet de chalut (traduction française complète `133/133` ajoutée dans `AtelierFrancais`).

### Stockage, multijoueur & qualité de vie
- **Polymorph 1.1.0** : résout les conflits de recettes (indispensable avec 17 285 recettes !).
- **Lootr 1.11.38** : butin individuel par joueur dans chaque coffre de structure/donjon.
- **Sophisticated Storage 1.6.31** : coffres et tonneaux améliorables (fer, or, diamant, modules) comme les sacs à dos.
- **Tom's Simple Storage 2.4.2** : connecteur d'inventaire et terminal de craft relié aux coffres.
- **Open Parties and Claims 0.34.1** *(bêta, seule version NeoForge 1.21.1)* : équipes et protection de zones intégrées à Xaero's Minimap / World Map.
- **Controlling 19.0.7** (+ **Searchables 1.0.2**), **JEED 2.3.6** (descriptions d'effets dans JEI), **Leaves Be Gone 21.1.1**, **Chat Heads 0.15.7** (client), **Cosmetic Armor Reworked Forked 0.0.4**, **Visual Workbench 21.1.2** (FR ajouté).

### Create, exploration & finitions
- **Create: Slice & Dice 4.3.4** (trancheur et arroseurs automatiques compatibles Farmer's Delight) ;
- **Create: Enchantment Industry 2.4.2** (XP liquide, enchanteur et forge Blaze, synergie avec Iron's Spells) ;
- **Artifacts 13.2.5** (reliques à découvrir dans les donjons, compatibles Curios) ;
- **Simple Voice Chat** mis à jour en **2.6.28** (icônes correctement masquées quand le HUD est caché) ;
- **Parcours Questlog étendu** : nouveau **9e chapitre *Navigation & stockage*** (+8 quêtes → **58 quêtes en français**) ;
- **Raccourcis par défaut sans conflit** dans `defaultoptions/options.txt` (pour les nouvelles installations).

### Rappel v1.3.0

### Magie (nouvelle catégorie)
- **Iron's Spells 'n Spellbooks 3.16.5** (+ **Curios API 9.6.1**, **Iron's Lib 2.5.0**) : sorts, écoles de magie, grimoires, table d'inscription, forge à parchemins, enclume arcanique et donjons/mages (traduction française intégrée à 95 %).

### Soif & survie (nouvelle catégorie, compatible Create)
- **Thirst Was Reclaimed 3.1.0** : 4 niveaux de pureté (Sale, Un peu sale, Buvable, Purifiée), feu de camp (+1), four (+2), pluie/montagne/grotte/courant, **compatibilité Create complète** (Filtre à sable avec pompe mécanique dessus/dessous + scène Ponder, thé des bâtisseurs, brassage Brewin' & Chewin' lié à la pureté). Réglage **modéré** (`config/thirst/common.toml` : `thirstDepletionModifier = 0.85`, Nether ×2, boire à la main activé, Résistance au feu stoppe la déshydratation).
- **Thirst Canteen 3.7** (traduite en français via `AtelierFrancais`) : gourdes en cuir, militaire et du dragon.
- **Correctifs de recettes** : les 2 recettes Create 6 de TWR (`terracotta_water_bowl`, `cactus`) sont corrigées dans `atelier_compat`.

### Cuisine & gastronomie (nouvelle catégorie — +9 mods)
- **Cultural Delights 0.19.9**, **Rustic Delight 1.7.1**, **Ube's Delight 0.4.16**, **My Nether's Delight 1.10.4.1**, **Ender's Delight 1.3.1** (correctif `chorus_pie_slice` inclus dans `atelier_compat`), **Expanded Delight 0.1.4**, **More Delight 26.05.20a** (+ **Delight Lib 26.05.18**), **Brewin' and Chewin' 4.5.0** (tonneau, bières, hydromel, fromages, pizza, quiche…), **Cooking for Blockheads 21.1.26** (table de cuisson, évier, frigo) — soit près de **1 000 nouvelles recettes** (16 751 recettes chargées).

### Parcours & quêtes (nouvelle catégorie)
- **Questlog 3.6.0** (interface traduite à 100 % en français via `AtelierFrancais`) avec **« Le Parcours de l'Atelier »** : **8 chapitres et 50 quêtes en français** (Premiers pas, Eau pure & gourde, Saveurs de saison, Ferme & saisons, Compagnons, L'engrenage Create, Apprenti sorcier, Au-delà), reliées par prérequis avec petites récompenses d'XP et d'objets.

### Bonus d'expérience (client uniquement)
- **Traveler's Titles 5.1.3** : titres cinématiques lors de l'entrée dans un nouveau biome ou une dimension ;
- **Better Advancements 0.4.3.21** : écran de progrès plus lisible (FR intégré).

**Non inclus volontairement** : ParCool! (parkour), Deeper and Darker Spellbooks, ThirstWasFixed, Thirst Was Taken 2.

### Rappel v1.2.0
- **Animaux & faune** : Naturalist 2.0.7, Critters and Companions 2.7.1 (+ YACL 3.8.2), Let's Do: WilderNature 1.1.9, Hybrid Birds 1.3.4 (+ Hybrid API 1.2.1), Doggy Talents Next 1.19.3, Cozy's Improved Cats 2.3.0.

### Rappel v1.1.0
- **Génération de monde enrichie** : Tectonic 3.0.28, Terralith 2.6.2 + ReStoned 1.3.1, Oh The Biomes We've Gone 2.6.4 (+ Oh The Trees You'll Grow, CorgiLib, TerraBlender), Geophilic 3.7, Incendium 5.4.4 (Nether), Nullscape 1.2.14 (End), YUNG's Better Nether Fortresses / Ocean Monuments / Jungle Temples / Witch Huts ;
- **Optimisation par défaut** : Lithium, Noisium, MoreCulling, BadOptimizations, Dynamic FPS, Structure Layout Optimizer + réglages par défaut optimisés (distance de rendu **10**, simulation **8**, entités **0,75**, particules **réduites**, flou de biome **2**, mipmaps **4**, FPS max **120**, V-Sync, ombres shader limitées à **24**) avec migration unique v1.0.0 sans écraser les réglages personnalisés ; **ServerCore** et **Chunky** côté serveur ;
- **Correctif Carry On** : retrait de Carry On + Create Aeronautics Compat 1.1.1 (mixin cassé avec Carry On 2.2.8 → crash au clic droit) ; Carry On 2.2.8 conservé ;
- **Hands-On** mis à jour (Vanilla 1.6.0, Delight 1.11.0, Let's Do 1.4.0, Furniture 1.4.0) et **Diegesis 1.0.0-beta.30**.

---

## Ce que contient le pack

### Create & technique (16 mods)
Create 6.0.10, Sable 2.0.7, **Create Aeronautics 1.3.3** (airships, avions, voitures, physique des sous-niveaux), **Create: Pipes'n physics** (écoulement des fluides, pression, centrifugeuses), **Steam 'n' Rails Neoforge** (trains, rails, signaux), **Create Railways Navigator** (navigation et tableaux de trains), **Copycats+**, **Create Deco**, **Create: Central Kitchen**, **Create: Dragons Plus**, **Create: Integrated Farming**, **Create: Slice & Dice**, **Create: Enchantment Industry**, et les addons Aeronautics **Transmission & Linkage**, **Encased Fluid Pipes**, **Toolgun**.

### Navigation & bateaux (2 mods)
**Small Ships 2.0.2** (coggues, bricks, galères, galions, caravelles, drakkars, canons, cales), **Fish 'N' Ships 1.1.2** (canoës, radeaux, canots, voiliers, brise-glace, navire de pêche, filet de chalut).

### Saisons (1 mod)
**Serene Seasons** 10.1.0.9 (+ GlitchCore) : saisons de **15 jours** (5 jours par sous-saison, cycle de 60 jours), configurées dans `config/sereneseasons/seasons.toml`.

### Soif & survie (2 mods)
**Thirst Was Reclaimed 3.1.0** (compatible Create : Filtre à sable, thé des bâtisseurs, brassage Brewin' & Chewin'), **Thirst Canteen 3.7** (FR via `AtelierFrancais`). Réglage modéré dans `config/thirst/common.toml`.

### Hands-On & immersion (11 mods)
**Hands-On Vanilla**, **Hands-On Delight**, **Hands-On Furniture**, **Hands-On Let's Do**, **Hands-On Fishing**, **Visual Workbench**, Sound Physics Remastered, AmbientSounds, Presence Footsteps (+ compat Sable), **Falling Leaves Plus**. Les mods Hands-On disposent de traductions françaises dans le pack (`AtelierFrancais`).

### Agriculture & mobilier (8 mods)
**Farmer's Delight**, **Let's Do : Farm & Charm, Vinery, Candlelight, HerbalBrews, Bakery (Farm & Charm compat), Furniture**, **MrCrayfish's Furniture Mod : Refurbished** (avec Framework).

### Cuisine & gastronomie (9 mods)
**Cultural Delights**, **Rustic Delight**, **Ube's Delight**, **My Nether's Delight**, **Ender's Delight**, **Expanded Delight**, **More Delight**, **Brewin' and Chewin'**, **Cooking for Blockheads**.

### Exploration & monde (22 mods)
**Tectonic**, **Terralith**, **Terralith: ReStoned**, **Oh The Biomes We've Gone**, **Geophilic**, **Incendium**, **Nullscape**, **Structory**, **Towns and Towers**, **Explorify**, **YUNG's Better** Dungeons / Mineshafts / Strongholds / Desert Temples / Nether Fortresses / Ocean Monuments / Jungle Temples / Witch Huts, Nature's Compass, Explorer's Compass, **Traveler's Titles** (client uniquement), **Artifacts**.

### Animaux & faune (6 mods)
**Naturalist** (47 animaux + 66 variantes), **Critters and Companions**, **Let's Do: WilderNature**, **Hybrid Birds**, **Doggy Talents Next** (loups/chiens), **Cozy's Improved Cats** (chats).

### Hostilité (8 mods)
**Born in Chaos**, Mutant Monsters, Illager Invasion, Creeper Overhaul, **Mowzie's Mobs**, **Deeper and Darker**, Friends & Foes, **Aquamirae**.

### Gear & combat (5 mods)
**Simply Swords**, **Better Combat**, **Immersive Armors**, **Advanced Netherite**, **Cosmetic Armor Reworked Forked**.

### Magie (1 mod)
**Iron's Spells 'n Spellbooks 3.16.5** (sorts, écoles de magie, grimoires, donjons arcaniques — avec Curios API et Iron's Lib).

### Mining (4 mods)
**VeinMiner** (+ VeinMiner Hotkey), **Create Ore Excavation**, **Spelunkery**.

### Building & déco (11 mods)
**Macaw's** Bridges, Doors, Roofs, Windows, Trapdoors, Fences and Walls, Paths and Pavings ; **Chipped** (+ Athena) ; **Supplementaries** ; **FramedBlocks** ; **Construction Wand - KOTS**.

### Villages & quotidien (7 mods)
**VillagersPlus** (+ VillagersTradingPlus), **Guard Villagers**, **Village Taverns**, **Villager Names**, **Bountiful** (bêta, testé), **Chef's Delight**, **Open Parties and Claims** (équipes & protection de bases, intégré à Xaero).

### Parcours & quêtes (1 mod)
**Questlog 3.6.0** avec « Le Parcours de l'Atelier » (17 chapitres, 163 quêtes en français dans `config/questlog/`).

### Visuel & voix (13 mods)
**Simple Voice Chat 2.6.28**, **Iris Shaders 1.8.14-beta.1**, **Colorwheel 1.3.3** (Create/Flywheel + Iris + Sable), **Aeronautics Hot Air Fix**, **EMF** + **ETF** (Fresh Animations), **3D Skin Layers**, **Not Enough Animations**, **Particle Rain**, **Visuality: Reforged**, **Wakes Reforged**, **Chat Heads** (client), **Paxi** (datapacks/resource packs globaux). *(Sodium 0.8.15 et Sodium Extra sont comptés dans Confort & performance.)*

### Confort & performance (34 mods)
JEI, **JEED** (client), Jade, Jade Addons, AppleSkin, Mouse Tweaks, **Polymorph**, **Controlling** (client), **Better Advancements** (client), Xaero's Minimap + World Map (+ compat Waystones), Waystones, **Lootr**, Sophisticated Backpacks, **Sophisticated Storage**, **Tom's Simple Storage**, **Leaves Be Gone**, Corpse, Comforts, Carry On, **Sodium 0.8.15**, Sodium Extra, FerriteCore, ModernFix, ImmediatelyFast, Entity Culling, Clumps, **Lithium**, **Noisium**, **Dynamic FPS**, **MoreCulling**, **Structure Layout Optimizer**, **BadOptimizations**.

### Bibliothèques (39 mods)
Architectury, Athena, Balm, Cloth Config, Collective, CorgiLib, CreativeCore, Cristel Lib, **Curios API**, **Delight Lib**, Diegesis, DragonLib, Fragmentum 5.4.0, Framework, Fzzy Config, GeckoLib, GlitchCore, **Hybrid API**, **Iron's Lib**, Kambrik, Kotlin for Forge, KotlinLangForge, Foundation, Lithostitched, MezzConfig, Moonlight Lib, Oh The Trees You'll Grow, playerAnimator, Puzzles Lib, Resourceful Config, Resourceful Lib, **Searchables**, Simply Tooltips, Sophisticated Core, Structure Pool API, TerraBlender, VillagersTradingPlus, **YACL (Yet Another Config Lib)**, YUNG's API.

### Compatibilité Farmer's Delight × Let's Do × Create
Le pack embarque un datapack maison **`atelier_compat`** chargé globalement par **Paxi** (`config/paxi/datapacks/atelier_compat`) :

- **tags partagés** : `c:foods/leafy_green`, `c:foods/dough`, `c:foods/pasta`, `c:foods/raw_chicken`, `c:foods/raw_beef`, `c:foods/raw_bacon`, `c:foods/cooked_bacon`, `c:foods/cooked_chicken`, `c:foods/cooked_beef`, `c:foods/raw_mutton`, `c:foods/cooked_mutton`, `c:foods/berry` (grappes de raisin Vinery), `c:milk` (bouteille de lait FD), `c:flour` (farine de blé Create), `c:dough`/`c:doughs` (pâte FD), `c:pasta` (pâtes FD) ;
- **planche à découper Farmer's Delight** : découpe de la laitue Let's Do en feuilles de chou, découpe des morceaux de poulet Farm & Charm en `chicken_cuts`, écorçage des bûches/bois de cerisier noir Vinery avec dépôt d'écorce ;
- **recettes croisées** : marmite Farmer's Delight → *Barley Soup*, *Goulash*, *Oatmeal with Strawberries* ; marmite Let's Do → *Vegetable Soup* et *Chicken Soup* Farmer's Delight ;
- **Create: Central Kitchen** automatise les Cooking Pots, planches, poêles et fours Farmer's Delight ; **Create: Integrated Farming** récolte notamment les cultures Farmer's Delight et Supplementaries ; **Chef's Delight** amène les plats Farmer's Delight dans les villages.

### Minerais ×3 (Overworld & Nether)

Le pack embarque un datapack Paxi **`atelier_minerais`** (`config/paxi/datapacks/atelier_minerais`) qui triple les tentatives de génération des minerais sur les **nouveaux chunks** :

- **39 `placed_feature`** : 19 vanilla Overworld, 6 Nether (payloads effectifs Incendium conservés) et 14 mods (Terralith, Create, Iron's Spellbooks, Born in Chaos, Expanded Delight, Cultural Delights, Spelunkery).
- **Méthode** : chaque `placed_feature` d'origine est conservé tel quel avec un modificateur `{"type": "minecraft:count", "count": 3}` ajouté **en tête** de `placement` ; chaque tentative (position, hauteur, biome, rareté) est donc rejouée 3 fois de façon indépendante.
- **Aucun `configured_feature` modifié** : les blocs, tailles de filons et cibles restent ceux des mods et de Minecraft.
- **Hors périmètre** : géodes, structures/décorations Terralith, strates `create:striated_ores_*`, bruitages déterministes `spelunkery:noise_*` et dimension Autre Côté (`deeperdarker`).
- **Serveur dédié** : en solo/LAN, rien de plus à faire ; sur un serveur (VeryCloud…), copie `config/paxi/datapacks/atelier_minerais/` dans le dossier `config/paxi/datapacks/` du serveur.

### Parcours & quêtes — 17 chapitres, 163 quêtes

Le mod **Questlog 3.6.0** embarque « Le Parcours de l'Atelier » dans `config/questlog/` (17 chapitres, 163 quêtes, 229 objectifs, 100 % en français, `translatable:false`) :

| Acte | Chapitres (quêtes) |
|---|---|
| **1 — S'installer et vivre à l'Atelier** | Premiers pas (7), Eau pure & gourde (7), Saveurs de saison (12), Ferme & saisons (11) · branches : Quotidien & confort (10), Bâtisseurs (9), Compagnons (11) |
| **2 — Artisanat et métiers** | L'engrenage Create (13), Navigation & stockage (11), Métiers & artisanat (12) · amorce : Armurerie (9) |
| **3 — Grands espaces, magie et abysses** | Apprenti sorcier (11), Au-delà (8), Explorateurs (9), Profondeurs (8) · point d'orgue : fins d'Armurerie et de Navigation |
| **4 — Légendes et boss** | Boss & légendes (15), capstone « La Légende de l'Atelier » après le Warden |

- **Artisanat & objets** : 141 fabrications (`item_craft`) et 38 obtentions (`item_obtain`, stations custom incluses) ; aucun objectif `item_craft` sur les recettes cycliques (`scarecrow`, `globe`).
- **Vie & combat** : 24 éliminations (`entity_kill`), 1 élevage (`entity_breed`), 17 visites de structures (`visit_structure`), 4 visites de biomes (`visit_biome`), 1 dimension (`visit_dimension` : l'Autre Côté) et 3 statistiques rétroactives (`stat` : échanges et discussions villageois).
- **Repères de progression** : les boss du pack (Wroughtnaut, Frostmaw, Umvuthi, Naga, Sir Pumpkinhead, Fallen Chaos Knight, Lifestealer, Nightmare Stalker, Supreme Bonescaller, Krampus, Lord Pumpkinhead, mutants, Wildfire, Iceologer, Illusioner, Cornelia, Maze Mother, Shipbreaker, Écho de Tyros, Dead King, Warden) et les lieux emblématiques (campements, donjons YUNG's, temples, manoirs, monastère, fort illageois, Vallée des pleurs, Château interdit, Sanctuaire d'Incendium, avant-poste pirate, monument océanique, Forêt de pluie d'améthyste, Bayou, Forêt des échos) sont reliés par des prérequis croisés entre chapitres.
- **Multijoueur** : en solo/LAN, les 163 quêtes viennent des overrides du pack ; sur un serveur dédié, le `config/questlog/` du serveur fait foi (le pack serveur v1.5.0 publié n'est pas modifié dans cette version).

### Visuel
- **Shaders** : **Complementary Reimagined r5.10.1** et **I Like Vanilla v1.5.0b** sont fournis dans `shaderpacks/` ; depuis v1.5.1, les shaders sont **désactivés par défaut** (`config/iris.properties`, *I Like Vanilla* présélectionné, ombres limitées à 12) et s'activent en jeu avec **K** (ou **O** pour changer de shader). Colorwheel assure la compatibilité Create/Flywheel + Sable, et Aeronautics Hot Air Fix corrige l'artefact d'overlay d'air chaud.
- **Fresh Animations 1.11.2** + EMF + ETF : créatures animées.
- **AtelierFrancais** : corrections et compléments français (Serene Seasons, Hands-On Vanilla/Delight/Furniture/Let's Do, Thirst Was Reclaimed, Thirst Canteen, Questlog à 100 %, Fish 'N' Ships à 100 %, Visual Workbench).
- En cas de PC modeste : désactiver les shaders ou passer sur **I Like Vanilla** ; 6 Go de RAM par défaut (7 Go si 16 Go disponibles).

### Simple Voice Chat
- Version **2.6.28** identique client et serveur.
- Le mod est déjà installé dans le pack. Au premier lancement : assistant micro/casque, puis **Push-to-Talk** (touche configurable).
- **Comptes hors-ligne / Ely.by** : la voix fonctionne (le serveur doit être en `online-mode=false`, comme pour les comptes hors-ligne). L'erreur `Cannot contact authentication server` observée sur Beyond Depth venait du service de skins Ely.by (`skinsystem.ely.by` HTTP 500), pas de Simple Voice Chat.
- **Serveur** : Simple Voice Chat doit être installé côté serveur, avec un **port UDP** ouvert (24454 par défaut). Voir le pack serveur.

---

## Serveur (NeoForge 1.21.1)

Le serveur VeryCloud de **Beyond Depth** est en Forge 1.20.1 : il ne peut pas héberger ce pack. Il faut un serveur **NeoForge 21.1.268 / Minecraft 1.21.1 / Java 21**.

Un pack serveur prêt à l'emploi est publié avec la release applicative :
**`AtelierDesSaisons-Server-v1.5.0.zip`** (408 Mo)
https://github.com/eladiouf/atelier-des-saisons-launcher/releases/download/v1.5.0/AtelierDesSaisons-Server-v1.5.0.zip

- **SHA-256** : `435de00a633d0c05fb259a04f57d231acb404b6e1016dee8603afdc24482ddfc`

Il contient :
- `mods/` : les **176 mods** nécessaires côté serveur (les mods purement client comme Iris, Sodium, EMF/ETF, animations, Traveler's Titles, Better Advancements, Controlling, Searchables, JEED, Chat Heads, MoreCulling, BadOptimizations, Dynamic FPS, Hands-On Vanilla, etc. sont exclus ; Athena et Simply Tooltips sont conservés car requis par Chipped et Simply Swords ; Xaero's Minimap / World Map restent inclus mais n'ont aucun effet côté serveur ; **ServerCore** et **Chunky** sont ajoutés pour la performance et la pré-génération) ;
- `config/` : configurations serveur générées, dont `config/paxi/datapacks/atelier_compat`, `config/sable-common.toml` (UDP désactivé pour VeryCloud), `config/sereneseasons/seasons.toml`, `config/thirst/{common,item_settings}.toml`, `config/questlog/` (9 chapitres, 60 quêtes) et `config/voicechat/voicechat-server.properties` (port UDP 24454) ;
- `server.properties` (exemple : `online-mode=false`, `allow-flight=true`) et `eula.txt` ;
- `README-SERVEUR.md` : procédure d'installation, commandes Chunky et vérifications.

> **Rappel v1.7.0** : le datapack `atelier_minerais` (minerais ×3) est fourni côté client dans les overrides ; pour l'appliquer sur un serveur dédié, copie son dossier `config/paxi/datapacks/atelier_minerais/` dans `config/paxi/datapacks/` du serveur.

**Pré-génération conseillée** (console serveur, sans slash) pour éviter les ralentissements de génération avec Tectonic + Terralith + Oh The Biomes We've Gone :
```
chunky radius 2500
chunky start
chunky progress
```

Une fois le serveur créé, ajouter son adresse dans `app/sources.py` (`DEFAULT_SERVERS`), reconstruire l'application (`tools/build_exe.ps1`) et publier une nouvelle release : elle sera préchargée dans `servers.dat` chez les joueurs, comme pour Beyond Depth.

---

## Développement / publication

```powershell
# 1) Télécharger et vérifier les 203 mods + shaderpacks + Fresh Animations
python tools/build_pack.py

# 2) Générer les configs, les datapacks atelier_compat + atelier_minerais, le Parcours Questlog et les corrections FR
python tools/build_overrides.py

# 3) Publier les ressources sur la release GitHub « pack-v1 » et écrire pack/manifest.json
python tools/publish_pack.py --workers 6

# 4) Construire l'application (installateur + hub + updater + lanceur)
& tools/build_exe.ps1

# 5) Construire le pack serveur (après un test serveur dans build/server_test)
python tools/build_server_pack.py

# 6) (re)générer les visuels si besoin
python tools/make_assets.py
```

```
app/
  main.py            # point d'entrée : installateur, hub, --sync, --play, --cli-install
  sources.py         # constantes (dépôt, versions, Java 21, NeoForge 21.1.268, RAM, serveurs)
  paths.py           # chemins (%LOCALAPPDATA%\AtelierDesSaisons), dossiers Windows
  net.py             # HTTP, manifeste (API GitHub puis raw), téléchargements SHA-256
  sync.py            # vérification / mise à jour / nettoyage du pack, lancement Freesm
  java_detect.py     # détection d'un Java 21 64 bits déjà installé
  servers.py         # lecture/écriture NBT de servers.dat (fusion sans perte)
  installer.py       # étapes : Java 21, Freesm, pack, configuration
  freesm_setup.py    # freesmlauncher.cfg, accounts.json hors-ligne, instance NeoForge, options, raccourcis
  ui_common.py       # thème (nuit / or / turquoise)
  ui_main.py         # interface personnalisée de l'installateur + hub
  ui_sync.py         # fenêtre de vérification/mise à jour + lancement
tools/
  build_pack.py      # télécharge et vérifie tous les jars/packs (Modrinth + CurseForge)
  build_overrides.py # génère configs, datapacks atelier_compat + atelier_minerais, ressource pack FR
  publish_pack.py    # upload des mods + overrides sur la release « pack-v1 » et manifeste
  build_server_pack.py # construit dist/AtelierDesSaisons-Server-v1.5.0.zip
  add_mod.py         # ajout/retrait rapide d'un mod (assets stables ads_XXXX)
  make_assets.py     # icônes, logo, bannière
  build_exe.ps1      # PyInstaller onefile -> dist/AtelierDesSaisons.exe
pack/
  manifest.json      # manifeste du pack (203 mods + bundle overrides) utilisé par l'updater
```

### Notes de test (v1.10.0 — brouillon local)
- **Validation statique** : 18 chapitres / 180 quêtes (`config/ftbquests/quests`, 18 fichiers de chapitres), 6 nouvelles quêtes `co01_ashlord` → `co06_unbound`, traduction `block_factorys_bosses` 308 clés dans `AtelierFrancais` ; suite `unittest` complète au vert.
- **Pack** : `build/pack_meta.json` en 1.10.0 (217 mods : 174 contenus + 43 bibliothèques, 593,5 Mo) ; `pack/manifest.json` (217 fichiers, `generated_at` 2026-12-28T13:48:26+00:00) et bundle `ads_overrides_ba2d692b7db1.zip` (857 fichiers) générés localement avec `publish_pack.py --skip-upload` (jeton factice, aucun appel de publication).
- **Reproductibilité** : `build_pack.py --reuse-existing` réutilise les jars locaux vérifiés de v1.9.0 (Incendium 5.4.4 n’est plus listé par l’API Modrinth en 1.21.1) et ne résout que Bosses’Rise.
- **Non fait** : aucun test en jeu, aucun Setup v1.10.0 reconstruit, aucune publication GitHub.

### Notes de test (v1.7.0)
- **Validation statique** : 39 `placed_feature` générés dans `config/paxi/datapacks/atelier_minerais` (pack.mcmeta format 48 + 39 JSON, aucun `configured_feature`/`biome`), préfixe `{"type": "minecraft:count", "count": 3}` en tête de `placement` et suite identique aux payloads effectifs (vanilla, Incendium, Terralith, Create, Iron's Spellbooks, Born in Chaos, Expanded Delight, Cultural Delights, Spelunkery), parité vérifiée avec les jars du pack, aucune feature exclue (géodes, `deeperdarker:*`, `create:striated_ores_*`, `spelunkery:noise_*`, skylands/volcano/boulders) ; **163 quêtes / 17 chapitres** (`config/questlog`, 179 fichiers) et `atelier_compat` (30 fichiers) identiques à l'octet à la v1.6.0 ; nettoyage/regénération du datapack par `tools/build_overrides.py` testés.
- **Serveur NeoForge dédié (copie de test `build/server_zip_verify_v15`)** : datapack + sonde temporaire (mod retiré ensuite) → **43/43** features sondées : les 39 features ciblées ont bien `count(3)` en premier modificateur avec `feature`/`placement` d'origine conservés (priorité Paxi confirmée sur vanilla, Incendium, Create, Spelunkery, Terralith…), témoins exclus intacts (`spelunkery:magnetite_geode`, `create:striated_ores_overworld`), `spelunkery:noise_iron`/`noise_salt` inchangés (0 placement) ; `Loaded 163 quests and 16 chapters from config.`, 0 erreur Questlog, aucune erreur de parsing liée au datapack, arrêt propre.
- **Overrides & manifeste** : `ads_overrides_d61cc5d57ad2.zip` (1 555 072 octets, 279 fichiers, sha256 `d61cc5d57ad2e1ff2ac2c9a022fcfede6f00bf3c5059ccb1b58453473502b0a3`) publié sur `pack-v1` ; `pack/manifest.json` en 1.7.0 (203 fichiers, `generated_at` 2026-12-26T02:18:39+00:00) ; ancien asset `ads_overrides_3fe32e2dc496.zip` et assets serveur v1.5.0 conservés.
- **Setup v1.7.0** : `dist/AtelierDesSaisons.exe --version` → `Atelier des Saisons 1.7.0 — pack 1.7.0` ; `AtelierDesSaisons-Setup.exe` 34 873 786 octets, SHA-256 `45d0b3b72fe4790d9147a8c1c0a446ed95a70472fbc5f6f8ce2e8dc9a8c8f391` ; release GitHub `v1.7.0` publiée (release id 497952523) avec Setup + `.sha256` (94 octets).
- **Portée** : nouveaux chunks uniquement ; en solo/LAN le datapack client suffit ; sur un serveur dédié (VeryCloud), copier `config/paxi/datapacks/atelier_minerais/` dans `config/paxi/datapacks/` du serveur (pack serveur v1.5.0 et VeryCloud non modifiés).

### Notes de test (v1.6.0)
- **Validation statique** : 17 chapitres / 163 quêtes, 103 nouvelles quêtes conformes à la spec (229 objectifs : 141 `item_craft`, 38 `item_obtain`, 24 `entity_kill`, 17 `visit_structure`, 4 `visit_biome`, 3 `stat` rétroactifs, 1 `entity_breed`, 1 `visit_dimension`), 0 erreur, graphe acyclique, `sort_order` contigus, cibles/icônes moddées vérifiées dans les jars, recettes `F` standard sans cycle, et **60 quêtes + 9 chapitres existants identiques à l'octet** par rapport à la v1.5.1.
- **Serveur NeoForge dédié (copie de test)** : `Loaded 163 quests and 16 chapters from config.` au démarrage puis après deux `questlog reload`, **0** `QUESTLOG ERROR` / `Broken Quest`, arrêt propre.
- **Overrides & manifeste** : `ads_overrides_3fe32e2dc496.zip` (1 535 512 octets, 239 fichiers, sha256 `3fe32e2dc49650bbc41380e507babf65461e1dd71f56d8614cb9694d99b03ac9`) publié sur `pack-v1` ; `pack/manifest.json` en 1.6.0 (203 fichiers, `generated_at` 2026-12-26T01:12:22+00:00) ; ancien asset `ads_overrides_21a653425d83.zip` et assets serveur v1.5.0 conservés.
- **Setup v1.6.0** : `dist/AtelierDesSaisons.exe --version` → `Atelier des Saisons 1.6.0 — pack 1.6.0` ; `AtelierDesSaisons-Setup.exe` 34 872 423 octets, SHA-256 `82c00659fa468abe9e1ce5b140ba9d28263470baddea98dbd7f314e773374c50` ; release GitHub `v1.6.0` publiée (release id 497905309) avec Setup + `.sha256` (94 octets).

### Notes de test (v1.5.0)
- **Client** : lancement en monde « Nouveau monde (2) » validé avec les **203 mods** (connexion en **87 s**, fermeture propre en **107 s** via `WM_CLOSE`), **HT's TreeChop**, **Tree Giant**, **Pam's HarvestCraft 2 - Trees** et **Questlog** (`60 quests and 9 chapters`) chargés, **0 crash, 0 erreur critique / mixin**.
- **Serveur (zip exact `AtelierDesSaisons-Server-v1.5.0.zip`)** : extrait proprement et démarré avec **176 mods**, `Done (19.675s)`, **17 363 recettes**, `/questlog reload` OK (`60 quests and 9 chapters`), **correctif Sable UDP actif** (`disable_udp_pipeline = true`, `0` ligne `SableUDP`), Simple Voice Chat sur UDP **24454**, **0 erreur critique**.
- **Installation réelle** : `%LOCALAPPDATA%\AtelierDesSaisons` mis à jour en **1.5.0** (`203` mods, `60` quêtes, `sable-common.toml` corrigé, serveur `game.verycloud.fr:25577` préchargé dans `servers.dat`).
- **Note bénigne (v1.5.0)** : 1 avertissement de loot table `pamhc2trees:blocks/pamavocado` (sans blocage).
- **Notes bénignes connues (v1.4.0)** : 6 loot tables optionnelles Apotheosis dans `create_enchantment_industry` (Apotheosis absent), 3 avertissements `RuntimeDistCleaner` au scan serveur pour des mixins client optionnels (`openpartiesandclaims`, `smallships`), et erreur bénigne `smallships-server.toml` à l'arrêt du serveur (`ModConfigEvent$Unloading`).
- **Ajustements de compatibilité** :
  - **v1.4.0** : `cosmetic-armor-reworked-forked` utilisé à la place de `cosmetic-armor` (donc pas de `corpse-x-cosmetic-armor-reworked-compat`) ; `leaves-be-gone` choisi plutôt que `fast-leaf-decay` (14 M téléchargements, Puzzles Lib déjà présent) ; **Open Parties and Claims** en bêta `0.34.1` (seule version NeoForge 1.21.1) ; **Simple Voice Chat** passé de `2.6.22` à `2.6.28` ;
  - **v1.3.0** : correctifs dans `atelier_compat` pour deux recettes Create 0.5 embarquées par Thirst Was Reclaimed 3.1.0 (`terracotta_water_bowl`, `cactus`) et pour `endersdelight:chorus_pie_slice` (format Farmer's Delight 1.3.4) ; **ParCool!**, **Deeper and Darker Spellbooks**, **ThirstWasFixed** et **Thirst Was Taken 2** non inclus ;
  - **v1.2.0** : ajout de **YACL 3.8.2** (requis par Critters and Companions) et **Hybrid API 1.2.1** (requis par Hybrid Birds) ; **Alex's Mobs Continued non inclus** (option lourde) ;
  - **v1.1.0** : retrait de **Carry On + Create Aeronautics Compat 1.1.1** (mixin cassé avec Carry On 2.2.8 → crash au clic droit) ; Carry On 2.2.8 conservé ;
  - retrait de **Quark** (crash d'initialisation avec Sable) et de **Create: Connected** (incompatibilité signalée) ;
  - retrait de **Structory: Towers 1.0.17** (`neoforge.mods.toml` sans `modLoader`, rejeté par NeoForge 21.1.268) ;
  - retrait de **Wakes x Sable Compat 1.0.0** (mixin cassé avec Wakes 1.4.x) ;
  - **Fragmentum épinglé 5.4.0** (Aquamirae 7.2.13 plante avec 5.5/5.6) ;
  - **Create Railways Navigator 0.10.1-beta** et **ModernFix 5.29.0** épinglés ;
  - **Bountiful + Kambrik 8.0.0-beta.2** conservés (démarrage OK).
- **Bruit de logs bénin** : avertissements Spelunkery (génération dynamique d'overrides Create), erreurs de loot tables Railways pour des mods de compatibilité absents, quelques animations GeckoLib (Born in Chaos/Mowzie's), `copycat_catwalk` Sable, ensembles de couleurs Moonlight `quark:*` (Quark absent), pools Bountiful `chef_rews`/`carpenter_objs` (Chef's Delight), cibles de mixin Field Guide absentes pour Naturalist (mod non installé), refmaps Kotlin (Hybrid Birds / HAPI / Doggy Talents Next / YACL) et modèles de blocs Born in Chaos. Aucun n'empêche le lancement ni le jeu.
- **Non inclus volontairement** : shaders Oculus/Embeddium (remplacés par Sodium + Iris + Colorwheel), Quark, Distant Horizons (lourd, compat Sable incertaine), Alex's Mobs Continued (bestiaire lourd).

---

## Remerciements

Tous les mods, shaderpacks et resource packs appartiennent à leurs auteurs respectifs (voir leurs pages Modrinth / CurseForge). Pack **Atelier des Saisons** assemblé par **Eladiouf**.

👑 *Eladiouf est votre maître !*
