#!/usr/bin/env python3
"""Construit le pack serveur Atelier des Saisons (NeoForge 1.21.1).

Produit dist/AtelierDesSaisons-Server-v1.5.0.zip contenant :
  - mods/ (mods serveur uniquement ; Athena et Simply Tooltips sont conservés car requis par Chipped / Simply Swords ; ServerCore et Chunky sont ajoutés depuis pack_stage/server_only)
  - config/ (configs générées lors du test serveur + datapack atelier_compat + Serene Seasons + Thirst Was Reclaimed + Questlog « Parcours » + Simple Voice Chat)
  - server.properties, eula.txt, README-SERVEUR.md
"""
from __future__ import annotations

import json
import os
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STAGE = ROOT / "build" / "server_pack"
SERVER_TEST = ROOT / "build" / "server_test"
DIST = ROOT / "dist"
NAME = "AtelierDesSaisons-Server-v1.5.0.zip"
KEEP_ALWAYS = {
    "athena-neoforge-1.21.1-4.0.6.jar",
    "SimplyTooltips-neoforge-0.1.5.jar",
}

README_SERVEUR = """# Atelier des Saisons v1.5.0 — Pack serveur (NeoForge 1.21.1)

Ce pack contient tout ce qu'il faut pour héberger **Atelier des Saisons v1.5.0** sur un serveur dédié (VeryCloud ou autre) :

- `mods/` : mods côté serveur (les mods purement client — Iris, Sodium, EMF/ETF, animations, Traveler's Titles, Better Advancements, Controlling, Searchables, JEED, Chat Heads, MoreCulling, BadOptimizations, Dynamic FPS, etc. — sont exclus ; Athena et Simply Tooltips sont conservés car requis par Chipped et Simply Swords ; Xaero's Minimap / World Map restent inclus mais n'ont aucun effet côté serveur ; ServerCore et Chunky sont ajoutés en plus pour la performance et la pré-génération) ;
- `config/` : configurations serveur, dont le datapack `config/paxi/datapacks/atelier_compat`, `config/sereneseasons/seasons.toml` (saisons de 15 jours), `config/thirst/common.toml` (soif modérée compatible Create), `config/questlog/` (Parcours de l'Atelier : 8 chapitres, 50 quêtes en français) et `config/voicechat/voicechat-server.properties` (Simple Voice Chat, port UDP 24454) ;
- `server.properties` : exemple préconfiguré (comptes hors-ligne / Ely.by, `allow-flight=true` pour Create Aeronautics) ;
- `eula.txt` : `eula=true` (à accepter) ;
- `README-SERVEUR.md` : ce fichier.

## Prérequis

| | |
|---|---|
| **Minecraft** | 1.21.1 |
| **Loader** | NeoForge **21.1.268** |
| **Java** | **Java 21** (64 bits) |
| **RAM serveur** | 4 Go minimum, 6 Go conseillés (8 Go si beaucoup de joueurs / d'airships) |
| **Ports** | TCP du serveur (ex. 25565) **+ UDP 24454** pour Simple Voice Chat |

## Installation sur VeryCloud (ou équivalent)

1. Crée un serveur **Minecraft 1.21.1 + NeoForge 21.1.268** avec **Java 21**.
2. Dans le gestionnaire de fichiers / FTP du serveur, dépose :
   - le contenu de `mods/` dans `mods/` (supprime les anciens mods éventuels) ;
   - le contenu de `config/` dans `config/` (conserve `config/paxi/datapacks/atelier_compat`, `config/sereneseasons/` et `config/voicechat/`) ;
   - `server.properties` (ou fusionne les valeurs importantes ci-dessous) ;
   - `eula.txt` avec `eula=true` (ou accepte l'EULA dans le panneau).
3. Vérifie `server.properties` :
   ```properties
   online-mode=false
   allow-flight=true
   enable-status=true
   view-distance=8
   simulation-distance=8
   level-name=world
   ```
   - `online-mode=false` : nécessaire pour les comptes hors-ligne et Ely.by (comme sur Beyond Depth) ;
   - `allow-flight=true` : nécessaire pour Create Aeronautics (et évite les kicks pour vol).
   - Tu peux changer `level-seed` et `motd` librement. Évite de changer `level-type` (laisse `minecraft:normal`).
4. **Simple Voice Chat** : dans le panneau réseau de l'hébergeur, ouvre le port **UDP 24454** (ou un autre port UDP dédié) et reporte-le dans `config/voicechat/voicechat-server.properties` :
   ```properties
   port=24454
   max_voice_distance=48.0
   enable_groups=true
   force_voice_chat=false
   ```
   - Laisse `voice_host` **vide** sauf si l'hébergeur impose une adresse/port différents ;
   - La version du mod Simple Voice Chat doit être **2.6.28** côté serveur (celle fournie dans `mods/`) et côté joueurs (celle du pack client) ;
   - Aucun réglage vocal spécifique n'est nécessaire côté client : il se connecte automatiquement au serveur vocal.
5. **Redémarre le serveur** (pas seulement `/reload`).
6. Vérifie dans les logs du serveur :
   - `Done (...)! For help, type "help"` ;
   - `There are ... data pack(s) enabled` avec **`atelier_compat`** ;
   - `[voicechat] Voice chat server started at port 24454` (ou ton port UDP) ;
   - aucune erreur bloquante (les avertissements Spelunkery / Railways / GeckoLib / Sable `copycat_catwalk` sont bénins).
7. En jeu, tape `/datapack list` : `atelier_compat` doit apparaître comme pack chargé (couleur Paxi). Les recettes croisées Farmer's Delight ↔ Let's Do sont alors actives.
8. **Optimisation & pré-génération** : le pack serveur inclut **Lithium**, **Noisium**, **Structure Layout Optimizer**, **ServerCore** (distance de vue dynamique, plafonds de mobs, etc.) et **Chunky**. Après le premier démarrage, pré-génère le monde pour éviter les ralentissements de génération (surtout avec Tectonic + Terralith + Oh The Biomes We've Gone) :
   ```
   chunky radius 2500
   chunky start
   chunky progress
   ```
   (dans la console, sans slash). Compte plusieurs dizaines de minutes ; tu peux jouer pendant que ça tourne.

## Commandes utiles

- `/season get` : saison actuelle (Serene Seasons) ;
- `/season set spring` (admin) : changer la saison ;
- `/questlog reload` (admin) : recharger le Parcours ;
- `/questlog open` : ouvrir le journal de quêtes ;
- `/thirst query <joueur>` (admin) : consulter la soif ;
- `/voicechat` : commandes Simple Voice Chat (groupes, test micro avec `/voicechat test <joueur>`) ;
- `/datapack list` : vérifier `atelier_compat`.

## Notes

- **Create Aeronautics / Sable** nécessitent le mod côté serveur ET côté client (physics engine) : le pack serveur contient Sable, Create Aeronautics, Steam 'n' Rails, Create, etc.
- **Saisons** : `config/sereneseasons/seasons.toml` est réglé sur 5 jours par sous-saison, soit **15 jours par saison** (60 jours par an). Modifiable si besoin.
- **Soif & Create (v1.3.0)** : `Thirst Was Reclaimed` + `Thirst Canteen` sont réglés en mode **modéré** (`config/thirst/common.toml` : `thirstDepletionModifier = 0.85`, Nether ×2, boire à la main autorisé). Compatibilité Create active : Filtre à sable (pompe mécanique dessus/dessous), thé des bâtisseurs, brassage Brewin' & Chewin', et les deux recettes Create 6 (`terracotta_water_bowl`, `cactus`) corrigées dans `atelier_compat`.
- **Magie & Cuisine (v1.3.0)** : Iron's Spells 'n Spellbooks (+ Curios, Iron's Lib) ainsi que 9 addons/mods culinaires (Cultural/Rustic/Ube's/My Nether's/Ender's/Expanded/More Delight, Brewin' and Chewin', Cooking for Blockheads) sont inclus côté serveur et client.
- **Parcours (v1.5.0)** : Questlog charge `config/questlog/` (9 chapitres, 60 quêtes en français : Premiers pas, Eau pure & gourde, Saveurs de saison, Ferme & saisons, Compagnons, L'engrenage Create, Apprenti sorcier, Au-delà, Navigation & stockage).
- **Forêts & vergers (v1.5.0)** : **HT's TreeChop 0.19.3** (abattage réaliste des arbres, compatible avec les arbres moddés), **Tree Giant 2.0.1** (arbres géants occasionnels par biome) et **Pam's HarvestCraft 2 - Trees 1.0.4** (58 arbres à fruits avec tags `c:fruits/*` et hydratation ajoutée dans `config/thirst/item_settings.toml`).
- **Correctif Sable VeryCloud** : `config/sable-common.toml` désactive le canal UDP de Sable (`disable_udp_pipeline = true`, `attempt_udp_networking = false`) pour basculer la synchro des dirigeables en TCP et supprimer le spam UDP `Received an invalid packet ID: 254` derrière Docker/VeryCloud.
- **Finition, multijoueur & navigation (v1.4.0)** : **Polymorph** (conflits de recettes), **Lootr** (butin individuel par joueur), **Sophisticated Storage** + **Tom's Simple Storage**, **Open Parties and Claims** (équipes/claims intégrés à Xaero), **Leaves Be Gone**, **Cosmetic Armor Reworked Forked**, **Visual Workbench**, **Create: Slice & Dice**, **Create: Enchantment Industry**, **Artifacts**, **Small Ships** et **Fish 'N' Ships** (voiliers, canoës, radeaux, drakkars, navires de pêche). Simple Voice Chat mis à jour en **2.6.28**.
- **Crops / météo / saisons** : les cultures Farmer's Delight et Let's Do poussent selon les tags fournis par les mods ; les tags `atelier_compat` ajoutent les ponts d'ingrédients.
- Le pack serveur a été testé : démarrage OK, datapack `atelier_compat` chargé, `/reload` OK, `/questlog reload` OK, recettes et advancements chargés sans erreur de tag.
- **Monde** : Terralith + Tectonic (version compatible Terralith incluse) + Oh The Biomes We've Gone + Geophilic + Terralith: ReStoned + Incendium (Nether) + Nullscape (End) + structures YUNG's (dont Nether Fortresses, Ocean Monuments, Jungle Temples, Witch Huts), Towns and Towers, Structory, Explorify.
- **Animaux** : Naturalist (47 animaux + 66 variantes), Critters and Companions, Let's Do WilderNature, Hybrid Birds, Doggy Talents Next (loups/chiens) et Cozy's Improved Cats (chats). Les mods de faune sont requis côté serveur ET côté client : garde la même version du pack des deux côtés.
"""


def main() -> None:
    meta = json.loads((ROOT / "build" / "pack_meta.json").read_text(encoding="utf-8"))
    excluded = {m["filename"] for m in meta["mods"] if m.get("server_side") == "unsupported"} - KEEP_ALWAYS
    if STAGE.exists():
        shutil.rmtree(STAGE)
    (STAGE / "mods").mkdir(parents=True)
    count = 0
    for m in meta["mods"]:
        if m["filename"] in excluded:
            continue
        shutil.copy2(ROOT / "pack_stage" / "mods" / m["filename"], STAGE / "mods" / m["filename"])
        count += 1
    # Mods réservés au serveur (ServerCore, Chunky)
    for so in meta.get("server_only", []):
        src = ROOT / "pack_stage" / "server_only" / so["filename"]
        if src.is_file():
            shutil.copy2(src, STAGE / "mods" / so["filename"])
            count += 1

    # config : partie générée par le test serveur, puis on réinjecte les fichiers maîtres
    src_cfg = SERVER_TEST / "config"
    if src_cfg.is_dir():
        shutil.copytree(src_cfg, STAGE / "config")
    else:
        (STAGE / "config").mkdir(parents=True)
    for sub in ("paxi/datapacks/atelier_compat", "sereneseasons", "questlog"):
        dst = STAGE / "config" / sub
        if dst.exists():
            shutil.rmtree(dst)
    shutil.copytree(ROOT / "pack_overrides" / "config" / "paxi" / "datapacks" / "atelier_compat",
                    STAGE / "config" / "paxi" / "datapacks" / "atelier_compat")
    shutil.copytree(ROOT / "pack_overrides" / "config" / "questlog",
                    STAGE / "config" / "questlog")
    (STAGE / "config" / "sereneseasons").mkdir(parents=True, exist_ok=True)
    for fn in ("seasons.toml", "fertility.toml"):
        p = ROOT / "pack_overrides" / "config" / "sereneseasons" / fn
        if p.is_file():
            shutil.copy2(p, STAGE / "config" / "sereneseasons" / fn)
    (STAGE / "config" / "thirst").mkdir(parents=True, exist_ok=True)
    for fn in ("common.toml", "item_settings.toml"):
        p_thirst = ROOT / "pack_overrides" / "config" / "thirst" / fn
        if p_thirst.is_file():
            shutil.copy2(p_thirst, STAGE / "config" / "thirst" / fn)
    p_sable = ROOT / "pack_overrides" / "config" / "sable-common.toml"
    if p_sable.is_file():
        shutil.copy2(p_sable, STAGE / "config" / "sable-common.toml")
    # retire d'éventuels restes inutiles côté serveur
    for junk in ("paxi/resourcepacks", "paxi/resourcepack_load_order.json"):
        p = STAGE / "config" / junk
        if p.is_dir():
            shutil.rmtree(p)
        elif p.is_file():
            p.unlink()

    # Voice chat : s'assure que le port UDP est bien 24454
    vc = STAGE / "config" / "voicechat" / "voicechat-server.properties"
    if not vc.is_file():
        vc.parent.mkdir(parents=True, exist_ok=True)
        vc.write_text("# Généré par Simple Voice Chat 2.6.28\nport=24454\nbind_address=\nmax_voice_distance=48.0\nwhisper_distance=24.0\nenable_groups=true\nforce_voice_chat=false\n", encoding="utf-8")
    else:
        txt = vc.read_text(encoding="utf-8")
        lines = []
        for line in txt.splitlines():
            if line.startswith("port="):
                line = "port=24454"
            lines.append(line)
        vc.write_text("\n".join(lines) + "\n", encoding="utf-8")

    (STAGE / "server.properties").write_text("\n".join([
        "# Atelier des Saisons — serveur NeoForge 1.21.1 (exemple)",
        "online-mode=false",
        "allow-flight=true",
        "enable-status=true",
        "motd=Atelier des Saisons — Vanilla+ Create & Saisons",
        "level-name=world",
        "difficulty=normal",
        "gamemode=survival",
        "pvp=true",
        "max-players=10",
        "view-distance=8",
        "simulation-distance=8",
        "spawn-protection=0",
        "enable-command-block=false",
        "pause-when-empty-seconds=0",
        "",
    ]), encoding="utf-8")
    (STAGE / "eula.txt").write_text("eula=true\n", encoding="utf-8")
    readme = README_SERVEUR.replace(
        "mods côté serveur (les mods purement client",
        f"{count} mods côté serveur (les mods purement client",
    )
    (STAGE / "README-SERVEUR.md").write_text(readme, encoding="utf-8")

    DIST.mkdir(exist_ok=True)
    out = DIST / NAME
    files = sorted(p for p in STAGE.rglob("*") if p.is_file())
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=3) as zf:
        for p in files:
            zf.write(p, p.relative_to(STAGE).as_posix())
    size = out.stat().st_size
    print(f"Pack serveur: {out} | {len(files)} fichiers | {size/1048576:.1f} MB | mods={count} | exclus={len(excluded)}")


if __name__ == "__main__":
    main()
