#!/usr/bin/env python3
"""Génère les overrides du pack Atelier des Saisons.

Contenu généré dans pack_overrides/ :
  - config/iris.properties                (Iris + shaderpack par défaut)
  - config/sereneseasons/seasons.toml     (saisons de 15 jours)
  - config/paxi/datapacks/atelier_compat  (ponts Farmer's Delight x Let's Do)
  - config/paxi/resourcepacks/AtelierFrancais (corrections françaises)
  - defaultoptions/options.txt            (options par défaut, français)

Les shaderpacks et Fresh Animations sont téléchargés par build_pack.py dans pack_overrides/.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OV = ROOT / "pack_overrides"


def write(rel: str, content: str) -> None:
    p = OV / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8", newline="\n")


def write_json(rel: str, data: object) -> None:
    write(rel, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def build_compat_datapack() -> None:
    base = "config/paxi/datapacks/atelier_compat"
    write_json(f"{base}/pack.mcmeta", {
        "pack": {
            "pack_format": 48,
            "description": "Atelier des Saisons — ponts Farmer's Delight × Let's Do",
        }
    })

    # ------------------------------------------------------------------ Tags
    # Farmer's Delight accepte les ingrédients Let's Do / Create dans ses recettes
    tags: dict[str, list[str]] = {
        "c:foods/cabbage": ["farm_and_charm:lettuce"],
        "c:foods/dough": ["farm_and_charm:dough", "bakery:sweet_dough"],
        "c:foods/pasta": ["farm_and_charm:raw_pasta"],
        "c:foods/raw_chicken": ["farm_and_charm:chicken_parts"],
        "c:foods/raw_beef": ["farm_and_charm:minced_beef"],
        "c:foods/raw_bacon": ["farm_and_charm:bacon"],
        "c:foods/cooked_bacon": ["farm_and_charm:cooked_bacon"],
        "c:foods/cooked_chicken": ["farm_and_charm:roasted_chicken", "farm_and_charm:cooked_chicken_parts"],
        "c:foods/cooked_beef": ["farm_and_charm:cooked_minced_beef"],
        "c:foods/raw_mutton": ["farm_and_charm:lamb_ham"],
        "c:foods/cooked_mutton": ["farm_and_charm:cooked_lamb_ham"],
        "c:foods/berry": ["#c:grapes"],
        # Let's Do / Create acceptent les ingrédients Farmer's Delight / Create
        "c:milk": ["farmersdelight:milk_bottle"],
        "c:flour": ["create:wheat_flour"],
        "c:dough": ["farmersdelight:wheat_dough"],
        "c:doughs": ["farmersdelight:wheat_dough"],
        "c:pasta": ["farmersdelight:raw_pasta"],
    }
    for tag, values in tags.items():
        ns, path = tag.split(":", 1)
        write_json(f"{base}/data/{ns}/tags/item/{path}.json", {"replace": False, "values": values})

    # ------------------------------------------------------------------ Cutting board (Farmer's Delight)
    def cutting(name: str, ingredient: str, results: list[dict], tool: str = "knife", sound: str | None = None) -> None:
        if tool == "knife":
            tools = [
                {"type": "farmersdelight:item_ability", "action": "knife_dig"},
                {"tag": "c:tools/knife"},
            ]
        elif tool == "axe":
            tools = [
                {"type": "farmersdelight:item_ability", "action": "axe_strip"},
                {"tag": "minecraft:axes"},
            ]
        else:
            raise ValueError(tool)
        data = {
            "type": "farmersdelight:cutting",
            "ingredients": [{"item": ingredient}],
            "result": results,
            "tool": tools,
        }
        if sound:
            data["sound"] = {"sound_id": sound}
        write_json(f"{base}/data/atelier_compat/recipe/cutting/{name}.json", data)

    def item_result(item_id: str, count: int = 1) -> dict:
        return {"item": {"count": count, "id": item_id}}

    # Découpe des laitues Let's Do en feuilles façon Farmer's Delight
    cutting("lettuce_to_cabbage_leaf", "farm_and_charm:lettuce", [item_result("farmersdelight:cabbage_leaf", 2)])
    # Découpe des morceaux de poulet Farm & Charm en morceaux Farmer's Delight
    cutting("chicken_parts_to_cuts", "farm_and_charm:chicken_parts", [item_result("farmersdelight:chicken_cuts", 2)])
    # Écorçage des bûches de cerisier noir de Vinery à la planche Farmer's Delight
    cutting("dark_cherry_log", "vinery:dark_cherry_log",
            [item_result("vinery:stripped_dark_cherry_log"), item_result("farmersdelight:tree_bark")],
            tool="axe", sound="minecraft:item.axe.strip")
    cutting("dark_cherry_wood", "vinery:dark_cherry_wood",
            [item_result("vinery:stripped_dark_cherry_wood"), item_result("farmersdelight:tree_bark")],
            tool="axe", sound="minecraft:item.axe.strip")

    # ------------------------------------------------------------------ Marmite Farmer's Delight -> plats Let's Do
    def fd_cooking(name: str, ingredients: list[dict], result_id: str, count: int = 1, xp: float = 1.0,
                   tab: str = "meals") -> None:
        write_json(f"{base}/data/atelier_compat/recipe/cooking/{name}.json", {
            "type": "farmersdelight:cooking",
            "experience": xp,
            "ingredients": ingredients,
            "recipe_book_tab": tab,
            "result": {"count": count, "id": result_id},
        })

    fd_cooking("barley_soup", [
        {"item": "farm_and_charm:barley"},
        {"tag": "c:crops/onion"},
        {"tag": "c:crops/carrot"},
        {"tag": "c:crops/potato"},
    ], "farm_and_charm:barley_soup", xp=1.0)
    fd_cooking("goulash", [
        {"tag": "c:foods/raw_beef"},
        {"tag": "c:crops/onion"},
        {"tag": "c:crops/tomato"},
        {"tag": "c:crops/potato"},
    ], "farm_and_charm:goulash", xp=1.0)
    fd_cooking("oatmeal_with_strawberries", [
        {"item": "farm_and_charm:oat"},
        {"item": "farm_and_charm:strawberry"},
        {"item": "farm_and_charm:strawberry"},
        {"tag": "c:drinks/milk"},
    ], "farm_and_charm:oatmeal_with_strawberries", xp=1.0)

    # ------------------------------------------------------------------ Marmite Let's Do -> plats Farmer's Delight
    def fc_pot(name: str, ingredients: list[dict], result_id: str, count: int = 1, xp: float = 0.35) -> None:
        write_json(f"{base}/data/atelier_compat/recipe/pot_cooking/{name}.json", {
            "type": "farm_and_charm:pot_cooking",
            "ingredients": ingredients,
            "requireContainer": True,
            "container": {"id": "minecraft:bowl", "count": 1},
            "result": {"id": result_id, "count": count},
            "requiresLearning": False,
            "experience": xp,
        })

    fc_pot("vegetable_soup", [
        {"item": "farmersdelight:rice"},
        {"item": "farm_and_charm:lettuce"},
        {"item": "farm_and_charm:tomato"},
        {"item": "farm_and_charm:onion"},
        {"tag": "farm_and_charm:water_bottles"},
    ], "farmersdelight:vegetable_soup", xp=1.0)
    fc_pot("chicken_soup", [
        {"tag": "c:foods/raw_chicken"},
        {"tag": "c:crops/carrot"},
        {"tag": "c:crops/potato"},
        {"tag": "farm_and_charm:water_bottles"},
    ], "farmersdelight:chicken_soup", xp=1.0)

    # Recette de marmite Let's Do : pain perdu / plat Ferme & Charme avec riz FD
    # (les tags ci-dessus suffisent déjà pour les autres recettes)


def build_french_pack() -> None:
    base = "config/paxi/resourcepacks/AtelierFrancais"
    write_json(f"{base}/pack.mcmeta", {
        "pack": {
            "pack_format": 34,
            "description": "Atelier des Saisons — corrections et compléments français",
        }
    })
    fr = {
        "gamerule.doSeasonCycle": "Faire avancer le cycle des saisons",
        "commands.sereneseasons.usage": "/season <get/set> [arguments]",
        "commands.sereneseasons.getseason.success": "Saison actuelle : %s, jour %s/%s, tick %s/%s",
        "commands.sereneseasons.setseason.success": "Saison définie sur %s",
        "commands.sereneseasons.setseason.fail": "La saison %s est invalide",
        "commands.sereneseasons.setseason.disabled": "Les saisons sont actuellement désactivées !",
        "itemGroup.tabSereneSeasons": "Serene Seasons",
        "block.sereneseasons.season_sensor": "Capteur de saison",
        "item.sereneseasons.ss_icon": "Icône Serene Seasons",
        "item.sereneseasons.calendar": "Calendrier",
        "desc.sereneseasons.fertile_seasons": "Saisons fertiles",
        "desc.sereneseasons.year_round": "Toute l'année",
        "desc.sereneseasons.day_counter": "Jour %s/%s",
        "desc.sereneseasons.tropical_day_counter": " (%s/%s)",
        "desc.sereneseasons.spring": "Printemps",
        "desc.sereneseasons.early_spring": "Début du printemps",
        "desc.sereneseasons.mid_spring": "Mi-printemps",
        "desc.sereneseasons.late_spring": "Fin du printemps",
        "desc.sereneseasons.summer": "Été",
        "desc.sereneseasons.early_summer": "Début de l'été",
        "desc.sereneseasons.mid_summer": "Mi-été",
        "desc.sereneseasons.late_summer": "Fin de l'été",
        "desc.sereneseasons.autumn": "Automne",
        "desc.sereneseasons.early_autumn": "Début de l'automne",
        "desc.sereneseasons.mid_autumn": "Mi-automne",
        "desc.sereneseasons.late_autumn": "Fin de l'automne",
        "desc.sereneseasons.winter": "Hiver",
        "desc.sereneseasons.early_winter": "Début de l'hiver",
        "desc.sereneseasons.mid_winter": "Mi-hiver",
        "desc.sereneseasons.late_winter": "Fin de l'hiver",
        "desc.sereneseasons.early_wet": "Début de la saison des pluies",
        "desc.sereneseasons.mid_wet": "Milieu de la saison des pluies",
        "desc.sereneseasons.late_wet": "Fin de la saison des pluies",
        "desc.sereneseasons.early_dry": "Début de la saison sèche",
        "desc.sereneseasons.mid_dry": "Milieu de la saison sèche",
        "desc.sereneseasons.late_dry": "Fin de la saison sèche",
    }
    write_json(f"{base}/assets/sereneseasons/lang/fr_fr.json", fr)

    build_handson_fr(base)


def build_handson_fr(base: str) -> None:
    """Traductions françaises des mods Hands-On (Vanilla, Delight, Furniture, Let's Do)."""
    vanilla = {
        "handson_vanilla.book.tab.all": "Toutes les recettes",
        "handson_vanilla.book.tab.recent": "Fabriqué récemment",
        "handson_vanilla.book.tab.building": "Construction",
        "handson_vanilla.book.tab.redstone": "Redstone",
        "handson_vanilla.book.tab.equipment": "Outils et armures",
        "handson_vanilla.book.tab.misc": "Tout le reste",
        "handson_vanilla.animations.title": "Animations des mains",
        "handson_vanilla.animations.animations": "Animations",
        "handson_vanilla.animations.animations.hint": "Toutes les animations des mains d'un coup",
        "handson_vanilla.animations.first_person": "Votre propre main",
        "handson_vanilla.animations.first_person.hint": "Vue à travers vos propres yeux",
        "handson_vanilla.animations.third_person": "Personnages",
        "handson_vanilla.animations.third_person.hint": "Vus de l'extérieur : vous et les autres",
        "handson_vanilla.animations.other_players": "Autres joueurs",
        "handson_vanilla.animations.other_players.hint": "Les joueurs autour de vous les font aussi",
        "handson_vanilla.animations.free_hand": "Utiliser la main libre",
        "handson_vanilla.animations.free_hand.hint": "Portes, boutons et baies sont manipulés par la main qui ne tient rien",
        "handson_vanilla.animations.camera": "Balancement de la caméra",
        "handson_vanilla.animations.camera.hint": "À quel point la caméra bouge avec votre main",
        "handson_vanilla.animations.speed": "Vitesse",
        "handson_vanilla.animations.speed.hint": "Vitesse des animations",
        "handson_vanilla.animations.give_way": "Céder aux autres animations",
        "handson_vanilla.animations.give_way.hint": "Les autres mods qui animent votre personnage passent en premier : émotes, combat, parkour, modèles de joueur personnalisés",
        "handson_vanilla.animations.give_way.found": "Trouvé : %s",
        "handson_vanilla.animations.give_way.none": "Aucun d'entre eux n'est installé",
        "handson_vanilla.animations.chiseled_bookshelf": "Bibliothèques",
        "handson_vanilla.animations.chiseled_bookshelf.hint": "Livres entrant et sortant de la bibliothèque sculptée",
        "handson_vanilla.animations.doors": "Portes",
        "handson_vanilla.animations.doors.hint": "Portes, trappes et portillons",
        "handson_vanilla.animations.switches": "Leviers et boutons",
        "handson_vanilla.animations.switches.hint": "Cloches aussi",
        "handson_vanilla.animations.harvest": "Récolte",
        "handson_vanilla.animations.harvest.hint": "Cueillette des baies et des cultures avec un mod de récolte au clic droit",
        "handson_vanilla.animations.flower_pots": "Pots de fleurs",
        "handson_vanilla.animations.flower_pots.hint": "Fleurs entrant et sortant des pots",
        "handson_vanilla.animations.composter": "Composteur",
        "handson_vanilla.animations.composter.hint": "Le remplir et retirer la poudre d'os",
        "handson_vanilla.animations.lighting": "Feu",
        "handson_vanilla.animations.lighting.hint": "Allumer bougies et feux de camp, éteindre les bougies",
        "handson_vanilla.animations.campfire": "Feu de camp",
        "handson_vanilla.animations.campfire.hint": "Poser de la nourriture sur un feu de camp, l'éteindre à la pelle",
        "handson_vanilla.animations.cake": "Gâteau",
        "handson_vanilla.animations.cake.hint": "Prendre et manger une part",
        "handson_vanilla.animations.jukebox": "Jukebox",
        "handson_vanilla.animations.jukebox.hint": "Insérer un disque",
        "handson_vanilla.animations.redstone": "Redstone",
        "handson_vanilla.animations.redstone.hint": "Répéteurs, comparateurs, poudre, capteurs de lumière, blocs musicaux",
        "handson_vanilla.animations.cauldron": "Chaudron",
        "handson_vanilla.animations.cauldron.hint": "Seaux et fioles, remplis et vidés",
        "handson_vanilla.animations.lectern": "Pupitre",
        "handson_vanilla.animations.lectern.hint": "Y poser un livre",
        "handson_vanilla.animations.charging": "Portails et ancres",
        "handson_vanilla.animations.charging.hint": "Yeux de l'Ender et pierre lumineuse insérés",
        "handson_vanilla.animations.beehives": "Ruches",
        "handson_vanilla.animations.beehives.hint": "Rayons de miel et miel",
        "handson_vanilla.animations.pumpkins": "Citrouilles",
        "handson_vanilla.animations.pumpkins.hint": "Sculpture",
        "handson_vanilla.animations.bone_meal": "Poudre d'os",
        "handson_vanilla.animations.bone_meal.hint": "Répandue sur les plantes",
        "handson_vanilla.animations.chests": "Coffres",
        "handson_vanilla.animations.chests.hint": "Tonneaux et boîtes de Shulker aussi",
        "handson_vanilla.animations.machines": "Entonnoirs",
        "handson_vanilla.animations.machines.hint": "Distributeurs et droppers aussi",
    }
    delight = {
        "handson_delight.pot.ready": "%s x %s",
        "handson_delight.pot.cooking": "%s dans %s s",
        "handson_delight.melting_pot.left": "%s : %s restant(s)",
        "handson_delight.chiller.lacks": "%s : nécessite %s",
        "handson_delight.chiller.pan_full": "%s : le bac récupérateur est plein",
        "handson_delight.book.seconds": "%s s",
        "handson_delight.keg.fermenting": "%s dans %s min",
        "handson_delight.keg.holds": "%s, %s mB",
        "handson_delight.book.minutes": "%s min",
        "handson_delight.vat.aging_days": "%s dans %s jours",
        "handson_delight.vat.open": "Affiné à l'air libre : sans %s",
        "handson_delight.book.days": "%s jours",
        "handson_delight.book.bonus": "+%s %%",
        "handson_delight.book.stirs": "%s tours",
        "handson_delight.book.tab.all": "Toutes les recettes",
        "handson_delight.book.tab.recent": "Fabriqué récemment",
        "handson_delight.book.tab.dishes": "Plats",
        "handson_delight.book.tab.knife": "Découpes au couteau",
        "handson_delight.book.tab.tools": "Autres outils",
        "handson_delight.book.tab.sushi": "Sushis",
        "handson_delight.book.tab.rolls": "Roulés",
        "handson_delight.book.tab.bamboo": "Dans le bambou",
        "handson_delight.book.tab.in_bowls": "Dans des bols",
        "handson_delight.book.tab.in_bottles": "Dans des bouteilles",
        "handson_delight.book.tab.loose": "Sans contenant",
        "handson_delight.book.tab.other_containers": "Dans d'autres contenants",
        "handson_delight.book.tab.vat_cold": "Conservé au froid",
        "handson_delight.book.tab.vat_normal": "À température ambiante",
        "handson_delight.book.tab.vat_hot": "Conservé au chaud",
        "handson_delight.book.tab.oven_food": "Plats de four",
        "handson_delight.book.tab.oven_campfire": "Plats de feu de camp",
        "handson_delight.book.tab.oven_bakeware": "Dans un moule",
        "handson_delight.book.only_ready": "Affiche ce que vous pouvez préparer",
        "handson_delight.book.showing_all": "Affiche tout",
        "handson_delight.assembly": "Assemblage sur planche à découper",
        "handson_delight.assembly.first": "Se place en premier sur la planche",
        "tag.item.handson_delight.sliced_straight": "Aliments coupés en tranches",
        "tag.item.handson_delight.cut_in_wedges": "Aliments coupés en quartiers",
        "tag.item.handson_delight.cut_in_strips": "Aliments coupés en lamelles",
        "tag.item.handson_delight.poured": "Liquides versés",
        "tag.item.handson_delight.cracked": "Aliments cassés / ouverts",
        "tag.item.handson_delight.dissolves": "Aliments qui fondent dans la soupe",
        "tag.item.handson_delight.strained": "Aliments filtrés de la soupe",
        "tag.item.handson_delight.grains": "Céréales",
        "tag.item.handson_delight.not_on_grill": "Aliments à ne pas griller",
        "tag.item.handson_delight.one_sided": "Aliments frits d'un seul côté",
        "tag.item.handson_delight.frozen": "Plats congelés",
        "tag.item.handson_delight.wrapped": "Plats enveloppés",
        "tag.item.handson_delight.tossed": "Plats mélangés",
        "tag.item.handson_delight.arranged": "Plats dressés",
        "tag.item.handson_delight.assembled": "Plats préparés sur la planche",
        "tag.item.handson_delight.not_assembled": "Plats non préparés sur la planche",
        "tag.item.handson_delight.workshop": "Matériaux d'atelier",
    }
    furniture = {
        "message.handson_furniture.no_power": "Pas d'alimentation : reliez-le à un générateur d'électricité avec une clé",
        "message.handson_furniture.nothing_to_heat": "Rien ici ne se réchauffe au micro-ondes",
        "message.handson_furniture.no_fuel": "Pas de carburant : posez du charbon ou un autre combustible sur la grille",
    }
    letsdo = {
        "handson_letsdo.book.seconds": "%s s",
        "handson_letsdo.book.minutes": "%s min",
        "handson_letsdo.book.tab.all": "Toutes les recettes",
        "handson_letsdo.book.tab.dishes": "Plats",
        "handson_letsdo.book.tab.knife": "Découpes au couteau",
        "handson_letsdo.book.tab.recent": "Fabriqué récemment",
        "handson_letsdo.book.only_ready": "Affiche ce que vous pouvez préparer",
        "handson_letsdo.book.showing_all": "Affiche tout",
        "handson_letsdo.barrel.seconds": "%s dans %s s",
        "handson_letsdo.barrel.minutes": "%s dans %s min",
        "handson_letsdo.book.bonus": "+%s %%",
        "handson_letsdo.pot.ready": "%s x %s",
        "handson_letsdo.pot.cooking": "%s dans %s s",
        "tag.item.handson_letsdo.poured": "Liquides versés",
        "tag.item.handson_letsdo.cracked": "Aliments cassés / ouverts",
        "tag.item.handson_letsdo.dissolves": "Aliments qui fondent dans la soupe",
        "tag.item.handson_letsdo.strained": "Aliments filtrés de la soupe",
        "tag.item.handson_letsdo.grains": "Céréales",
    }
    for ns, data in [("handson_vanilla", vanilla), ("handson_delight", delight),
                     ("handson_furniture", furniture), ("handson_letsdo", letsdo)]:
        write_json(f"{base}/assets/{ns}/lang/fr_fr.json", data)


def build_configs() -> None:
    # Iris : shaderpack par défaut activé (I Like Vanilla reste dispo dans le menu Shaders)
    write("config/iris.properties", "\n".join([
        "# Configuration Iris — Atelier des Saisons",
        "shaderPack=ComplementaryReimagined_r5.10.1.zip",
        "enableShaders=true",
        "allowUnknownShaders=true",
        "enableDebugOptions=false",
        "disableUpdateMessage=true",
        "maxShadowRenderDistance=24",
        "colorSpace=SRGB",
        "",
    ]))

    # Serene Seasons : 5 jours par sous-saison = 15 jours par saison (3 sous-saisons), 60 jours par an
    write("config/sereneseasons/seasons.toml", "\n".join([
        "weather_settings.generate_snow_ice = true",
        "weather_settings.change_weather_frequency = true",
        "time_settings.day_duration = 24000",
        "time_settings.sub_season_duration = 5",
        "time_settings.starting_sub_season = 1",
        "time_settings.progress_season_while_offline = true",
        "time_settings.advance_season_while_sleeping = true",
        "aesthetic_settings.change_grass_color = true",
        "aesthetic_settings.change_foliage_color = true",
        "aesthetic_settings.change_birch_color = true",
        "dimension_settings.whitelisted_dimensions = [\"0\"]",
        "",
    ]))

    # Options par défaut optimisées (appliquées aux nouvelles installations et migrées une fois
    # sur les installations v1.0.0 ; les réglages personnalisés ensuite sont préservés).
    write("defaultoptions/options.txt", "\n".join([
        "lang:fr_fr",
        "renderDistance:10",
        "simulationDistance:8",
        "entityDistanceScaling:0.75",
        "particles:1",
        "graphicsMode:1",
        "maxFps:120",
        "enableVsync:true",
        "mipmapLevels:4",
        "biomeBlendRadius:2",
        "renderClouds:true",
        "weather:true",
        "fullscreen:false",
        "pauseOnLostFocus:false",
        "autoJump:false",
        "soundCategory_master:1.0",
        "chatLinks:true",
        "chatLinksPrompt:true",
        "advancedItemTooltips:false",
        "skipMultiplayerWarning:true",
        "joinedFirstServer:false",
        "",
    ]))


def main() -> None:
    # Nettoie uniquement ce que ce script génère (pas les shaderpacks / Fresh Animations)
    for rel in ["config/paxi/datapacks/atelier_compat", "config/paxi/resourcepacks/AtelierFrancais",
                "config/sereneseasons", "defaultoptions"]:
        p = OV / rel
        if p.exists():
            shutil.rmtree(p)
    build_compat_datapack()
    build_french_pack()
    build_configs()
    files = sorted(str(p.relative_to(OV)).replace("\\", "/") for p in OV.rglob("*") if p.is_file())
    print(f"Overrides générés: {len(files)} fichiers")
    for f in files:
        print(" -", f)


if __name__ == "__main__":
    main()
