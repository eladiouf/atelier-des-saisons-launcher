# Atelier des Saisons — installateur & pack

> **Fabrique. Cultive. Explore. Survole.**

**Atelier des Saisons** est un modpack **vanilla+** pour **Minecraft 1.21.1 / NeoForge 21.1.268**, pensé pour jouer à plusieurs (amis sur Freesm Launcher, comptes hors-ligne ou Ely.by). Il est **entièrement séparé de Beyond Depth** : aucun fichier, aucune instance, aucun serveur ni raccourci de Beyond Depth n'est modifié.

| | |
|---|---|
| **Version du pack** | 1.2.0 |
| **Minecraft** | 1.21.1 |
| **Loader** | NeoForge 21.1.268 |
| **Java** | Java 21 (64 bits) |
| **Mods** | 165 mods : 130 contenus + 35 bibliothèques (~518 Mo de jars) |
| **RAM** | 6 Go alloués par défaut (7 Go conseillés sur un PC 16 Go) |
| **Dépôt** | `eladiouf/atelier-des-saisons-launcher` |

---

## Télécharger et installer

**Lien unique pour les amis :**
https://github.com/eladiouf/atelier-des-saisons-launcher/releases/latest/download/AtelierDesSaisons-Setup.exe

1. Télécharge `AtelierDesSaisons-Setup.exe`.
2. Exécute-le (Windows SmartScreen : **Informations complémentaires → Exécuter quand même**).
3. Choisis ton pseudo (3 à 16 caractères, lettres/chiffres/`_`), puis clique sur **Installer Atelier des Saisons**.
4. Une fois l'installation terminée, clique sur **Lancer Atelier des Saisons** (ou utilise le raccourci **Atelier des Saisons** créé sur le Bureau / le Menu Démarrer).

L'installateur s'occupe de tout :

- **Java 21** : réutilise un Java 21 déjà présent sur le PC (JAVA_HOME, PATH, Adoptium, Oracle, Zulu, Microsoft, etc.) ou installe un JRE Temurin 21 portable dans `%LOCALAPPDATA%\AtelierDesSaisons\Java` ;
- **Freesm Launcher 3.0.0** portable dans `%LOCALAPPDATA%\AtelierDesSaisons\Launcher`, avec l'instance **Atelier-des-Saisons** (NeoForge 21.1.268) ;
- **le pack complet** : 165 mods vérifiés SHA-256 + configurations, shaderpacks, resource packs et datapack de compatibilité ;
- **un compte hors-ligne** (aucun mot de passe demandé) ; un compte **Ely.by** peut être ajouté ensuite dans Freesm (optionnel, pour les skins) ;
- les **raccourcis** Bureau / Menu Démarrer.

### Tu as déjà installé Atelier des Saisons ?

- **Depuis v1.1.0** : relance simplement le **nouveau Setup v1.2.0** : il met à jour l'application et le pack (8 nouveaux mods faune, 165 au total) et **conserve ton compte, tes sauvegardes, tes réglages, Java et Freesm**.
- **Depuis v1.0.0** : même procédure ; la migration unique des réglages par défaut vers le profil optimisé (v1.1.0) se fait automatiquement, sans écraser tes réglages personnalisés.
- **Ensuite** : le raccourci **Atelier des Saisons** lance l'application qui vérifie et applique automatiquement les mises à jour du pack (delta : seuls les fichiers manquants ou modifiés sont téléchargés), puis lance le jeu.

---

## Nouveautés v1.2.0

### Animaux & faune (nouvelle catégorie)
- **Naturalist 2.0.7** : 47 animaux et 66 variantes (ours, lions, cerfs, rapaces, reptiles…) avec des comportements immersifs ; sans prérequis ;
- **Critters and Companions 2.7.1** (+ **YACL 3.8.2**) : petits compagnons dans le style vanilla (loutre, furet, koï, panda roux…) ;
- **Let's Do: WilderNature 1.1.9** : faune sauvage, chasse, viandes, primes et trophées, dans la continuité des mods Let's Do déjà présents ;
- **Hybrid Birds 1.3.4** (+ **Hybrid API 1.2.1**) : oiseaux variés et leurs petits (GeckoLib et Kotlin for Forge déjà présents) ;
- **Doggy Talents Next 1.19.3** : refonte complète des loups/chiens (IA, niveaux, talents, commandes) ;
- **Cozy's Improved Cats 2.3.0** : chats avec personnalité, progression, capacités et collier de résurrection.

Tous ces mods sont **requis côté client et côté serveur** : les joueurs et le serveur doivent utiliser la même version du pack (1.2.0). Naturalist et Critters and Companions disposent d'une traduction française intégrée ; les quatre autres restent en anglais.

**Non inclus** : Alex's Mobs Continued (+ CodxLib + Delight) — bestiaire d'environ 116 créatures écarté pour préserver la légèreté du pack sur les PC modestes.

### Rappel v1.1.0
- **Génération de monde enrichie** : Tectonic 3.0.28, Terralith 2.6.2 + ReStoned 1.3.1, Oh The Biomes We've Gone 2.6.4 (+ Oh The Trees You'll Grow, CorgiLib, TerraBlender), Geophilic 3.7, Incendium 5.4.4 (Nether), Nullscape 1.2.14 (End), YUNG's Better Nether Fortresses / Ocean Monuments / Jungle Temples / Witch Huts ;
- **Optimisation par défaut** : Lithium, Noisium, MoreCulling, BadOptimizations, Dynamic FPS, Structure Layout Optimizer + réglages par défaut optimisés (distance de rendu **10**, simulation **8**, entités **0,75**, particules **réduites**, flou de biome **2**, mipmaps **4**, FPS max **120**, V-Sync, ombres shader limitées à **24**) avec migration unique v1.0.0 sans écraser les réglages personnalisés ; **ServerCore** et **Chunky** côté serveur ;
- **Correctif Carry On** : retrait de Carry On + Create Aeronautics Compat 1.1.1 (mixin cassé avec Carry On 2.2.8 → crash au clic droit) ; Carry On 2.2.8 conservé ;
- **Hands-On** mis à jour (Vanilla 1.6.0, Delight 1.11.0, Let's Do 1.4.0, Furniture 1.4.0) et **Diegesis 1.0.0-beta.30**.

---

## Ce que contient le pack

### Create & technique (14 mods)
Create 6.0.10, Sable 2.0.7, **Create Aeronautics 1.3.3** (airships, avions, voitures, physique des sous-niveaux), **Create: Pipes'n physics** (écoulement des fluides, pression, centrifugeuses), **Steam 'n' Rails Neoforge** (trains, rails, signaux), **Create Railways Navigator** (navigation et tableaux de trains), **Copycats+**, **Create Deco**, **Create: Central Kitchen**, **Create: Dragons Plus**, **Create: Integrated Farming**, et les addons Aeronautics **Transmission & Linkage**, **Encased Fluid Pipes**, **Toolgun**.

### Saisons (1 mod)
**Serene Seasons** 10.1.0.9 (+ GlitchCore) : saisons de **15 jours** (5 jours par sous-saison, cycle de 60 jours), configurées dans `config/sereneseasons/seasons.toml`.

### Hands-On & immersion (10 mods)
**Hands-On Vanilla**, **Hands-On Delight**, **Hands-On Furniture**, **Hands-On Let's Do**, **Hands-On Fishing** (fabrication, cuisson, découpe, pêche à la main), Sound Physics Remastered, AmbientSounds, Presence Footsteps (+ compat Sable), **Falling Leaves Plus**. Les mods Hands-On disposent de traductions françaises dans le pack (`AtelierFrancais`).

### Agriculture & mobilier (8 mods)
**Farmer's Delight**, **Let's Do : Farm & Charm, Vinery, Candlelight, HerbalBrews, Bakery (Farm & Charm compat), Furniture**, **MrCrayfish's Furniture Mod : Refurbished** (avec Framework).

### Exploration & monde (20 mods)
**Tectonic**, **Terralith**, **Terralith: ReStoned**, **Oh The Biomes We've Gone**, **Geophilic**, **Incendium**, **Nullscape**, **Structory**, **Towns and Towers**, **Explorify**, **YUNG's Better** Dungeons / Mineshafts / Strongholds / Desert Temples / Nether Fortresses / Ocean Monuments / Jungle Temples / Witch Huts, Nature's Compass, Explorer's Compass.

### Animaux & faune (6 mods)
**Naturalist** (47 animaux + 66 variantes), **Critters and Companions**, **Let's Do: WilderNature**, **Hybrid Birds**, **Doggy Talents Next** (loups/chiens), **Cozy's Improved Cats** (chats).

### Hostilité (8 mods)
**Born in Chaos**, Mutant Monsters, Illager Invasion, Creeper Overhaul, **Mowzie's Mobs**, **Deeper and Darker**, Friends & Foes, **Aquamirae**.

### Gear & combat (4 mods)
**Simply Swords**, **Better Combat**, **Immersive Armors**, **Advanced Netherite**.

### Mining (4 mods)
**VeinMiner** (+ VeinMiner Hotkey), **Create Ore Excavation**, **Spelunkery**.

### Building & déco (11 mods)
**Macaw's** Bridges, Doors, Roofs, Windows, Trapdoors, Fences and Walls, Paths and Pavings ; **Chipped** (+ Athena) ; **Supplementaries** ; **FramedBlocks** ; **Construction Wand - KOTS**.

### Villages & quotidien (6 mods)
**VillagersPlus** (+ VillagersTradingPlus), **Guard Villagers**, **Village Taverns**, **Villager Names**, **Bountiful** (bêta, testé), **Chef's Delight**.

### Visuel & voix (12 mods)
**Simple Voice Chat 2.6.22**, **Iris Shaders 1.8.14-beta.1**, **Colorwheel 1.3.3** (Create/Flywheel + Iris + Sable), **Aeronautics Hot Air Fix**, **EMF** + **ETF** (Fresh Animations), **3D Skin Layers**, **Not Enough Animations**, **Particle Rain**, **Visuality: Reforged**, **Wakes Reforged**, **Paxi** (datapacks/resource packs globaux). *(Sodium 0.8.15 et Sodium Extra sont comptés dans Confort & performance.)*

### Confort & performance (26 mods)
JEI, Jade, Jade Addons, AppleSkin, Mouse Tweaks, Xaero's Minimap + World Map (+ compat Waystones), Waystones, Sophisticated Backpacks, Corpse, Comforts, Carry On, **Sodium 0.8.15**, Sodium Extra, FerriteCore, ModernFix, ImmediatelyFast, Entity Culling, Clumps, **Lithium**, **Noisium**, **Dynamic FPS**, **MoreCulling**, **Structure Layout Optimizer**, **BadOptimizations**.

### Bibliothèques (35 mods)
Architectury, Athena, Balm, Cloth Config, Collective, CorgiLib, CreativeCore, Cristel Lib, Diegesis, DragonLib, Fragmentum 5.4.0, Framework, Fzzy Config, GeckoLib, GlitchCore, **Hybrid API**, Kambrik, Kotlin for Forge, KotlinLangForge, Foundation, Lithostitched, MezzConfig, Moonlight Lib, Oh The Trees You'll Grow, playerAnimator, Puzzles Lib, Resourceful Config, Resourceful Lib, Simply Tooltips, Sophisticated Core, Structure Pool API, TerraBlender, VillagersTradingPlus, **YACL (Yet Another Config Lib)**, YUNG's API.

### Compatibilité Farmer's Delight × Let's Do × Create
Le pack embarque un datapack maison **`atelier_compat`** chargé globalement par **Paxi** (`config/paxi/datapacks/atelier_compat`) :

- **tags partagés** : `c:foods/leafy_green`, `c:foods/dough`, `c:foods/pasta`, `c:foods/raw_chicken`, `c:foods/raw_beef`, `c:foods/raw_bacon`, `c:foods/cooked_bacon`, `c:foods/cooked_chicken`, `c:foods/cooked_beef`, `c:foods/raw_mutton`, `c:foods/cooked_mutton`, `c:foods/berry` (grappes de raisin Vinery), `c:milk` (bouteille de lait FD), `c:flour` (farine de blé Create), `c:dough`/`c:doughs` (pâte FD), `c:pasta` (pâtes FD) ;
- **planche à découper Farmer's Delight** : découpe de la laitue Let's Do en feuilles de chou, découpe des morceaux de poulet Farm & Charm en `chicken_cuts`, écorçage des bûches/bois de cerisier noir Vinery avec dépôt d'écorce ;
- **recettes croisées** : marmite Farmer's Delight → *Barley Soup*, *Goulash*, *Oatmeal with Strawberries* ; marmite Let's Do → *Vegetable Soup* et *Chicken Soup* Farmer's Delight ;
- **Create: Central Kitchen** automatise les Cooking Pots, planches, poêles et fours Farmer's Delight ; **Create: Integrated Farming** récolte notamment les cultures Farmer's Delight et Supplementaries ; **Chef's Delight** amène les plats Farmer's Delight dans les villages.

### Visuel
- **Shaders** : **Complementary Reimagined r5.10.1** est activé par défaut (`config/iris.properties`) ; **I Like Vanilla v1.5.0b** est fourni comme alternative légère dans le menu Shaders (Iris). Colorwheel assure la compatibilité Create/Flywheel + Sable, et Aeronautics Hot Air Fix corrige l'artefact d'overlay d'air chaud.
- **Fresh Animations 1.11.2** + EMF + ETF : créatures animées.
- **AtelierFrancais** : corrections et compléments français (Serene Seasons, Hands-On Vanilla/Delight/Furniture/Let's Do).
- En cas de PC modeste : désactiver les shaders ou passer sur **I Like Vanilla** ; 6 Go de RAM par défaut (7 Go si 16 Go disponibles).

### Simple Voice Chat
- Version **2.6.22** identique client et serveur.
- Le mod est déjà installé dans le pack. Au premier lancement : assistant micro/casque, puis **Push-to-Talk** (touche configurable).
- **Comptes hors-ligne / Ely.by** : la voix fonctionne (le serveur doit être en `online-mode=false`, comme pour les comptes hors-ligne). L'erreur `Cannot contact authentication server` observée sur Beyond Depth venait du service de skins Ely.by (`skinsystem.ely.by` HTTP 500), pas de Simple Voice Chat.
- **Serveur** : Simple Voice Chat doit être installé côté serveur, avec un **port UDP** ouvert (24454 par défaut). Voir le pack serveur.

---

## Serveur (NeoForge 1.21.1)

Le serveur VeryCloud de **Beyond Depth** est en Forge 1.20.1 : il ne peut pas héberger ce pack. Il faut un serveur **NeoForge 21.1.268 / Minecraft 1.21.1 / Java 21**.

Un pack serveur prêt à l'emploi est publié avec la release applicative :
**`AtelierDesSaisons-Server-v1.2.0.zip`** (374 Mo)
https://github.com/eladiouf/atelier-des-saisons-launcher/releases/latest/download/AtelierDesSaisons-Server-v1.2.0.zip

- **SHA-256** : `62a515984416e71a533ef539411fc2d4c3d73f2c56bc612c257354fb8e0fab01`

Il contient :
- `mods/` : les **144 mods** nécessaires côté serveur, dont les **6 mods de faune** et leurs bibliothèques (YACL, Hybrid API) — le serveur et les joueurs doivent avoir la même version 1.2.0 du pack (les mods purement client comme Iris, Sodium, EMF/ETF, animations, MoreCulling, BadOptimizations, Dynamic FPS, Hands-On Vanilla, etc. sont exclus ; Athena et Simply Tooltips sont conservés car requis par Chipped et Simply Swords ; Xaero's Minimap / World Map restent inclus mais n'ont aucun effet côté serveur ; **ServerCore** et **Chunky** sont ajoutés pour la performance et la pré-génération) ;
- `config/` : configurations serveur générées, dont `config/paxi/datapacks/atelier_compat`, `config/sereneseasons/seasons.toml` et `config/voicechat/voicechat-server.properties` (port UDP 24454) ;
- `server.properties` (exemple : `online-mode=false`, `allow-flight=true`) et `eula.txt` ;
- `README-SERVEUR.md` : procédure d'installation, commandes Chunky et vérifications.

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
# 1) Télécharger et vérifier les 165 mods + shaderpacks + Fresh Animations
python tools/build_pack.py

# 2) Générer les configs, le datapack atelier_compat et les corrections FR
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
  build_overrides.py # génère configs, datapack atelier_compat, ressource pack FR
  publish_pack.py    # upload des mods + overrides sur la release « pack-v1 » et manifeste
  build_server_pack.py # construit dist/AtelierDesSaisons-Server-v1.2.0.zip
  add_mod.py         # ajout/retrait rapide d'un mod (assets stables ads_XXXX)
  make_assets.py     # icônes, logo, bannière
  build_exe.ps1      # PyInstaller onefile -> dist/AtelierDesSaisons.exe
pack/
  manifest.json      # manifeste du pack (165 mods + bundle overrides) utilisé par l'updater
```

### Notes de test (v1.2.0)
- **Client** : lancement en monde « Nouveau monde (2) » validé avec les 165 mods (connexion en 78 s), nouveaux mods faune chargés (Naturalist, Critters and Companions, WilderNature, Hybrid Birds + HAPI, Doggy Talents Next, Cozy's Improved Cats, YACL), **0 crash, 0 erreur critique / mixin**, fermeture propre.
- **Serveur** : test avec 144 mods, démarrage `Done (14.492s)`, **15 data packs** dont `atelier_compat`, `/reload` OK (15 234 recettes), Simple Voice Chat sur le port UDP 24454, **81 chunks générés avec Chunky** (4 s) sans erreur. Le **zip serveur exact** (`AtelierDesSaisons-Server-v1.2.0.zip`) a aussi été extrait et démarré : `Done (19.069s)`, `atelier_compat` chargé, voix UDP 24454, 0 erreur non bénigne.
- **Installation réelle** : `%LOCALAPPDATA%\AtelierDesSaisons` en app/pack **1.2.0**, 165 mods, options et sauvegardes conservées (aucune migration nécessaire).
- **Ajustements de compatibilité** :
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
