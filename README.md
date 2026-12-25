# Atelier des Saisons — installateur & pack

> **Fabrique. Cultive. Explore. Survole.**

**Atelier des Saisons** est un modpack **vanilla+** pour **Minecraft 1.21.1 / NeoForge 21.1.268**, pensé pour jouer à plusieurs (amis sur Freesm Launcher, comptes hors-ligne ou Ely.by). Il est **entièrement séparé de Beyond Depth** : aucun fichier, aucune instance, aucun serveur ni raccourci de Beyond Depth n'est modifié.

| | |
|---|---|
| **Version du pack** | 1.1.0 |
| **Minecraft** | 1.21.1 |
| **Loader** | NeoForge 21.1.268 |
| **Java** | Java 21 (64 bits) |
| **Mods** | 157 mods : 124 contenus + 33 bibliothèques (~486 Mo de jars) |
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
- **le pack complet** : 157 mods vérifiés SHA-256 + configurations, shaderpacks, resource packs et datapack de compatibilité ;
- **un compte hors-ligne** (aucun mot de passe demandé) ; un compte **Ely.by** peut être ajouté ensuite dans Freesm (optionnel, pour les skins) ;
- les **raccourcis** Bureau / Menu Démarrer.

### Tu as déjà installé Atelier des Saisons ?

- **Depuis v1.0.0** : relance simplement le **nouveau Setup v1.1.0** : il met à jour l'application et le pack, migre une seule fois les réglages par défaut vers le profil optimisé (sans écraser tes réglages personnalisés) et **conserve ton compte, tes sauvegardes, Java et Freesm**.
- **Ensuite** : le raccourci **Atelier des Saisons** lance l'application qui vérifie et applique automatiquement les mises à jour du pack (delta : seuls les fichiers manquants ou modifiés sont téléchargés), puis lance le jeu.

---

## Nouveautés v1.1.0

### Génération de monde enrichie
- **Tectonic 3.0.28** (version NeoForge incluant la compatibilité Terralith) : reliefs, montagnes, vallées et falaises spectaculaires ;
- **Terralith 2.6.2** + **Terralith: ReStoned 1.3.1** : biomes et formations rocheuses supplémentaires ;
- **Oh The Biomes We've Gone 2.6.4** (+ Oh The Trees You'll Grow, CorgiLib, TerraBlender) : nouveaux biomes, arbres et bois ;
- **Geophilic 3.7** : amélioration des biomes vanilla ;
- **Incendium 5.4.4** pour le Nether et **Nullscape 1.2.14** pour l'End ;
- **YUNG's Better Nether Fortresses, Ocean Monuments, Jungle Temples et Witch Huts** en plus des structures déjà présentes (Towns and Towers, Structory, Explorify, YUNG's Dungeons / Mineshafts / Strongholds / Desert Temples).

### Optimisation par défaut
- **Nouveaux mods de performance** : Lithium, Noisium, MoreCulling, BadOptimizations, Dynamic FPS, Structure Layout Optimizer (en plus de Sodium, Sodium Extra, FerriteCore, ModernFix, ImmediatelyFast, Entity Culling, Clumps) ;
- **Réglages par défaut optimisés** : distance de rendu **10**, distance de simulation **8**, distance des entités **0,75**, particules **réduites**, flou de biome **2**, mipmaps **4**, FPS max **120**, V-Sync activé, ombres shader limitées à **24** ;
- **Migration unique** : sur une installation v1.0.0, les anciennes valeurs par défaut sont abaissées (12→10, 10→8, entités 1,0→0,75, particules 0→1) mais **tout réglage personnalisé est conservé** (par exemple une distance de rendu choisie manuellement ou des particules réglées autrement). Ensuite, l'application ne retouche plus à `options.txt`.
- **Côté serveur** : **ServerCore** et **Chunky** sont inclus pour la performance et la pré-génération du monde.

### Correctif de compatibilité important
- **Retrait de Carry On + Create Aeronautics Compat 1.1.1** : son mixin ciblait `Vec3.distanceTo`, remplacé par `ServerPlayer.distanceToSqr` dans Carry On 2.2.6+, ce qui provoquait un **crash au clic droit sur un bloc** avec Carry On 2.2.8. **Carry On 2.2.8 est conservé** ; depuis Carry On 2.2.7, les blocs Create Aeronautics / Simulated sont blacklistés par défaut pour le portage, le mod de compatibilité n'est donc plus nécessaire.
- **Hands-On** mis à jour (Vanilla 1.6.0, Delight 1.11.0, Let's Do 1.4.0, Furniture 1.4.0), **Diegesis 1.0.0-beta.30**.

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

### Bibliothèques (33 mods)
Architectury, Athena, Balm, Cloth Config, Collective, CorgiLib, CreativeCore, Cristel Lib, Diegesis, DragonLib, Fragmentum 5.4.0, Framework, Fzzy Config, GeckoLib, GlitchCore, Kambrik, Kotlin for Forge, KotlinLangForge, Foundation, Lithostitched, MezzConfig, Moonlight Lib, Oh The Trees You'll Grow, playerAnimator, Puzzles Lib, Resourceful Config, Resourceful Lib, Simply Tooltips, Sophisticated Core, Structure Pool API, TerraBlender, VillagersTradingPlus, YUNG's API.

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
**`AtelierDesSaisons-Server-v1.1.0.zip`** (343 Mo)
https://github.com/eladiouf/atelier-des-saisons-launcher/releases/latest/download/AtelierDesSaisons-Server-v1.1.0.zip

- **SHA-256** : `2820ddd07ff6854d3f80d0ec2b22ff8d56e373968153c493b0384d3256399121`

Il contient :
- `mods/` : les **136 mods** nécessaires côté serveur (les mods purement client comme Iris, Sodium, EMF/ETF, Xaero's, MoreCulling, BadOptimizations, Dynamic FPS, Hands-On Vanilla, etc. sont exclus ; Athena et Simply Tooltips sont conservés car requis par Chipped et Simply Swords ; **ServerCore** et **Chunky** sont ajoutés pour la performance et la pré-génération) ;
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
# 1) Télécharger et vérifier les 157 mods + shaderpacks + Fresh Animations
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
  build_server_pack.py # construit dist/AtelierDesSaisons-Server-v1.1.0.zip
  add_mod.py         # ajout/retrait rapide d'un mod (assets stables ads_XXXX)
  make_assets.py     # icônes, logo, bannière
  build_exe.ps1      # PyInstaller onefile -> dist/AtelierDesSaisons.exe
pack/
  manifest.json      # manifeste du pack (157 mods + bundle overrides) utilisé par l'updater
```

### Notes de test (v1.1.0)
- **Client** : lancement jusqu'au menu principal validé (Java 21 / NeoForge 21.1.268 / 6 Go de RAM), **0 erreur fatale / mixin**. Iris charge `ComplementaryReimagined_r5.10.1.zip`, Paxi charge `AtelierFrancais`, `FreshAnimations_v1.11.2_1.20+.zip` et `aeronauticshotairfix:hot_air_fix`.
- **En monde** : chargement du monde validé avec les 157 mods (14 905 recettes, 9 898 advancements), **Simple Voice Chat authentifié et connecté** en solo. Plus aucun crash au clic droit : le mixin fautif de Carry On + Aeronautics Compat a été retiré.
- **Serveur** : test avec 136 mods, démarrage `Done (14.575s)`, **15 data packs** dont `atelier_compat`, `/reload` OK (14 904 recettes), Simple Voice Chat sur le port UDP 24454, **729 chunks générés avec Chunky** (46 s) sans erreur. Le **zip serveur exact** a aussi été extrait et démarré : `Done (23.812s)`, `atelier_compat` chargé, 0 erreur non bénigne.
- **Installation réelle** : `%LOCALAPPDATA%\AtelierDesSaisons` en app/pack **1.1.0**, 157 mods, options migrées (`renderDistance 10`, `simulationDistance 8`, `entityDistanceScaling 0.75`, `particles 1`), sauvegardes conservées.
- **Ajustements de compatibilité** :
  - **v1.1.0** : retrait de **Carry On + Create Aeronautics Compat 1.1.1** (mixin cassé avec Carry On 2.2.8 → crash au clic droit) ; Carry On 2.2.8 conservé ;
  - retrait de **Quark** (crash d'initialisation avec Sable) et de **Create: Connected** (incompatibilité signalée) ;
  - retrait de **Structory: Towers 1.0.17** (`neoforge.mods.toml` sans `modLoader`, rejeté par NeoForge 21.1.268) ;
  - retrait de **Wakes x Sable Compat 1.0.0** (mixin cassé avec Wakes 1.4.x) ;
  - **Fragmentum épinglé 5.4.0** (Aquamirae 7.2.13 plante avec 5.5/5.6) ;
  - **Create Railways Navigator 0.10.1-beta** et **ModernFix 5.29.0** épinglés ;
  - **Bountiful + Kambrik 8.0.0-beta.2** conservés (démarrage OK).
- **Bruit de logs bénin** : avertissements Spelunkery (génération dynamique d'overrides Create), erreurs de loot tables Railways pour des mods de compatibilité absents, quelques animations GeckoLib (Born in Chaos/Mowzie's), `copycat_catwalk` Sable, ensembles de couleurs Moonlight `quark:*` (Quark absent), pools Bountiful `chef_rews`/`carpenter_objs` (Chef's Delight). Aucun n'empêche le lancement ni le jeu.
- **Non inclus volontairement** : shaders Oculus/Embeddium (remplacés par Sodium + Iris + Colorwheel), Quark, Distant Horizons (lourd, compat Sable incertaine).

---

## Remerciements

Tous les mods, shaderpacks et resource packs appartiennent à leurs auteurs respectifs (voir leurs pages Modrinth / CurseForge). Pack **Atelier des Saisons** assemblé par **Eladiouf**.

👑 *Eladiouf est votre maître !*
