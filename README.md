# Atelier des Saisons — installateur & pack

> **Fabrique. Cultive. Explore. Survole.**

**Atelier des Saisons** est un modpack **vanilla+** pour **Minecraft 1.21.1 / NeoForge 21.1.268**, pensé pour jouer à plusieurs (amis sur Freesm Launcher, comptes hors-ligne ou Ely.by). Il est **entièrement séparé de Beyond Depth** : aucun fichier, aucune instance, aucun serveur ni raccourci de Beyond Depth n'est modifié.

| | |
|---|---|
| **Version du pack** | 1.0.0 |
| **Minecraft** | 1.21.1 |
| **Loader** | NeoForge 21.1.268 |
| **Java** | Java 21 (64 bits) |
| **Mods** | 139 mods : 109 contenus + 30 bibliothèques (~456 Mo de jars) |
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
- **le pack complet** : 139 mods vérifiés SHA-256 + configurations, shaderpacks, resource packs et datapack de compatibilité ;
- **un compte hors-ligne** (aucun mot de passe demandé) ; un compte **Ely.by** peut être ajouté ensuite dans Freesm (optionnel, pour les skins) ;
- les **raccourcis** Bureau / Menu Démarrer.

### Tu as déjà installé Atelier des Saisons ?

**Ne réinstalle rien.** Le raccourci **Atelier des Saisons** lance l'application qui vérifie et applique automatiquement les mises à jour du pack (delta : seuls les fichiers manquants ou modifiés sont téléchargés), puis lance le jeu. Ton compte, tes réglages, Java et Freesm sont conservés.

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

### Exploration (10 mods)
**Terralith**, Structory, **Towns and Towers**, Explorify, **YUNG's Better** Dungeons / Mineshafts / Strongholds / Desert Temples, Nature's Compass, Explorer's Compass.

### Hostilité (8 mods)
**Born in Chaos**, Mutant Monsters, Illager Invasion, Creeper Overhaul, **Mowzie's Mobs**, **Deeper and Darker**, Friends & Foes, **Aquamirae**.

### Gear & combat (4 mods)
**Simply Swords**, **Better Combat**, **Immersive Armors**, **Advanced Netherite**.

### Mining (4 mods)
**VeinMiner** (+ VeinMiner Hotkey), **Create Ore Excavation**, **Spelunkery**.

### Building & déco (11 mods)
**Macaw's** Bridges, Doors, Roofs, Windows, Trapdoors, Fences and Walls, Paths and Pavings ; **Chipped** (+ Athena) ; **Supplementaries** ; **FramedBlocks** ; **Construction Wand - KOTS**.

### Villages & quotidien (6 mods)
**VillagersPlus** (+ VillagersTradingPlus), **Guard Villagers**, **Village Taverns**, **Villager Names**, **Bountiful** (bêta, testé au lancement), **Chef's Delight**.

### Visuel & voix (12 mods)
**Simple Voice Chat 2.6.22**, **Iris Shaders 1.8.14-beta.1**, **Sodium 0.8.15**, **Colorwheel 1.3.3** (Create/Flywheel + Iris + Sable), **Aeronautics Hot Air Fix**, **EMF** + **ETF** (Fresh Animations), **3D Skin Layers**, **Not Enough Animations**, **Particle Rain**, **Visuality: Reforged**, **Wakes Reforged**, **Paxi** (datapacks/resource packs globaux).

### Confort & performance (21 mods)
JEI, Jade, Jade Addons, AppleSkin, Mouse Tweaks, Xaero's Minimap + World Map (+ compat Waystones), Waystones, Sophisticated Backpacks, Corpse, Comforts, Carry On (+ compat Aeronautics), Sodium Extra, FerriteCore, ModernFix, ImmediatelyFast, Entity Culling, Clumps.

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
**`AtelierDesSaisons-Server-v1.0.0.zip`**
https://github.com/eladiouf/atelier-des-saisons-launcher/releases/latest/download/AtelierDesSaisons-Server-v1.0.0.zip

Il contient :
- `mods/` : les 119 mods nécessaires côté serveur (les mods purement client comme Iris, Sodium, EMF/ETF, Xaero's, etc. sont exclus) ;
- `config/` : configurations serveur générées, dont `config/paxi/datapacks/atelier_compat`, `config/sereneseasons/seasons.toml` et `config/voicechat/voicechat-server.properties` (port UDP 24454) ;
- `server.properties` (exemple : `online-mode=false`, `allow-flight=true`) et `eula.txt` ;
- `README-SERVEUR.md` : procédure d'installation et vérifications.

Une fois le serveur créé, ajouter son adresse dans `app/sources.py` (`DEFAULT_SERVERS`), reconstruire l'application (`tools/build_exe.ps1`) et publier une nouvelle release : elle sera préchargée dans `servers.dat` chez les joueurs, comme pour Beyond Depth.

---

## Développement / publication

```powershell
# 1) Télécharger et vérifier les 139 mods + shaderpacks + Fresh Animations
python tools/build_pack.py

# 2) Générer les configs, le datapack atelier_compat et les corrections FR
python tools/build_overrides.py

# 3) Publier les ressources sur la release GitHub « pack-v1 » et écrire pack/manifest.json
python tools/publish_pack.py --workers 6

# 4) Construire l'application (installateur + hub + updater + lanceur)
& tools/build_exe.ps1

# 5) (re)générer les visuels si besoin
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
  add_mod.py         # ajout/retrait rapide d'un mod (assets stables ads_XXXX)
  make_assets.py     # icônes, logo, bannière
  build_exe.ps1      # PyInstaller onefile -> dist/AtelierDesSaisons.exe
pack/
  manifest.json      # manifeste du pack (139 mods + bundle overrides) utilisé par l'updater
```

### Notes de test (v1.0.0)
- **Client** : lancement jusqu'au menu principal validé sur Java 21 / NeoForge 21.1.268 / 6 Go de RAM ; Iris charge bien `ComplementaryReimagined_r5.10.1.zip` ; Paxi charge `AtelierFrancais`, `FreshAnimations_v1.11.2_1.20+.zip`, `aeronauticshotairfix:hot_air_fix` ; `atelier_compat` est chargé comme datapack global.
- **Serveur** : démarrage validé avec 119 mods, 13 data packs (dont `atelier_compat`), 13 629 recettes, 9 003 advancements, `/reload` OK.
- **Ajustements de compatibilité effectués** :
  - retrait de **Quark** (crash d'initialisation avec Sable) et de **Create: Connected** (incompatibilité signalée) ;
  - retrait de **Structory: Towers 1.0.17** (`neoforge.mods.toml` sans `modLoader`, rejeté par NeoForge 21.1.268) ;
  - retrait de **Wakes x Sable Compat 1.0.0** (mixin cassé avec Wakes 1.4.x) ;
  - **Fragmentum épinglé 5.4.0** (Aquamirae 7.2.13 plante avec 5.5/5.6) ;
  - **Create Railways Navigator 0.10.1-beta** et **ModernFix 5.29.0** épinglés (versions stables au moment de la construction) ;
  - **Bountiful + Kambrik 8.0.0-beta.2** conservés (démarrage OK).
- **Bruit de logs bénin** : avertissements Spelunkery (génération dynamique d'overrides Create), erreurs de loot tables Railways pour des mods de compatibilité absents, quelques animations GeckoLib de créatures (Born in Chaos/Mowzie's) et modèles `born_in_chaos_v1`, avertissement Sable `copycats:copycat_catwalk`. Aucun n'empêche le lancement ni le jeu.
- **Non inclus volontairement** : shaders Oculus/Embeddium (remplacés par Sodium + Iris + Colorwheel), Quark, Simple Voice Chat n'est plus exclu (il est obligatoire dans ce pack), Distant Horizons (lourd, compat Sable incertaine).

---

## Remerciements

Tous les mods, shaderpacks et resource packs appartiennent à leurs auteurs respectifs (voir leurs pages Modrinth / CurseForge). Pack **Atelier des Saisons** assemblé par **Eladiouf**.

👑 *Eladiouf est votre maître !*
