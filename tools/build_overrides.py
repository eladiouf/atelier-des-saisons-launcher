#!/usr/bin/env python3
"""Génère les overrides du pack Atelier des Saisons.

Contenu généré dans pack_overrides/ :
  - config/iris.properties                (Iris + shaderpack par défaut)
  - config/sereneseasons/seasons.toml     (saisons de 15 jours)
  - config/paxi/datapacks/atelier_compat  (ponts Farmer's Delight x Let's Do)
  - config/paxi/datapacks/atelier_minerais (minerais ×3 : Overworld + Nether, vanilla + mods)
  - config/paxi/resourcepacks/AtelierFrancais (corrections françaises)
  - defaultoptions/options.txt            (options par défaut, français)

Les shaderpacks et Fresh Animations sont téléchargés par build_pack.py dans pack_overrides/.
"""
from __future__ import annotations

import json
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OV = ROOT / "pack_overrides"


def write(rel: str, content: str) -> None:
    p = OV / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8", newline="\n")


def write_json(rel: str, data: object) -> None:
    write(rel, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


# Additional, weighted finds; original chest loot and other mods' additions stay intact.
CHEST_LOOT = {
    "foyer": {
        "chests": ["minecraft:chests/village/village_plains_house", "minecraft:chests/village/village_desert_house",
                   "minecraft:chests/village/village_savanna_house", "minecraft:chests/village/village_snowy_house",
                   "minecraft:chests/village/village_taiga_house", "minecraft:chests/abandoned_mineshaft",
                   "minecraft:chests/shipwreck_supply"],
        "rolls": 1, "empty": 3,
        "items": [("minecraft:bread",3,2,4), ("minecraft:torch",3,4,8),
                  ("farmersdelight:tomato_seeds",2,2,4), ("farmersdelight:canvas",2,1,3),
                  ("farmersdelight:rope",2,2,5), ("minecraft:iron_ingot",1,1,2)],
    },
    "exploration": {
        "chests": ["minecraft:chests/simple_dungeon", "minecraft:chests/desert_pyramid", "minecraft:chests/jungle_temple",
                   "minecraft:chests/stronghold_corridor", "minecraft:chests/stronghold_crossing", "minecraft:chests/pillager_outpost",
                   "minecraft:chests/shipwreck_treasure", "minecraft:chests/buried_treasure", "aquamirae:chests/camp_barrel",
                   "aquamirae:chests/frozen_chest", "aquamirae:chests/maze_camp_chest", "aquamirae:chests/ship_1",
                   "aquamirae:chests/ship_2", "mowziesmobs:chests/monastery_chest", "mowziesmobs:chests/umvuthana_grove_chest"],
        "rolls": 1, "empty": 1,
        "items": [("minecraft:iron_ingot",3,2,5), ("minecraft:gold_ingot",2,1,3),
                  ("minecraft:lapis_lazuli",2,3,7), ("create:iron_sheet",2,2,4),
                  ("create:cogwheel",2,1,3), ("irons_spellbooks:arcane_essence",2,2,5),
                  ("minecraft:golden_apple",1,1,1)],
    },
    "nether": {
        "chests": ["minecraft:chests/nether_bridge", "minecraft:chests/bastion_bridge", "minecraft:chests/bastion_other",
                   "minecraft:chests/bastion_hoglin_stable", "minecraft:chests/bastion_treasure"],
        "rolls": 1, "empty": 0,
        "items": [("minecraft:gold_ingot",3,2,5), ("minecraft:obsidian",2,2,4),
                  ("minecraft:magma_cream",2,2,4), ("irons_spellbooks:arcane_essence",2,3,6),
                  ("minecraft:diamond",1,1,2)],
    },
    "legendes": {
        "chests": ["minecraft:chests/end_city_treasure", "minecraft:chests/ancient_city", "minecraft:chests/stronghold_library"],
        "rolls": 2, "empty": 1,
        "items": [("minecraft:diamond",2,1,3), ("minecraft:golden_apple",2,1,1),
                  ("irons_spellbooks:arcane_essence",3,4,8), ("irons_spellbooks:blank_rune",2,1,2),
                  ("create:iron_sheet",2,3,6), ("minecraft:lapis_lazuli",3,5,10)],
    },
}


HEALING_POTION_COMPONENTS = {"minecraft:potion_contents": {"potion": "minecraft:healing"}}


def build_chest_loot() -> None:
    base = "config/paxi/datapacks/atelier_tresors"
    write_json(f"{base}/pack.mcmeta", {"pack": {"pack_format": 48, "description": "Atelier des Saisons — trésors de l’exploration"}})
    modifiers = []
    for profile, spec in CHEST_LOOT.items():
        entries = []
        for item, weight, minimum, maximum in spec["items"]:
            entry = {"type": "minecraft:item", "name": item, "weight": weight}
            if maximum > 1:
                entry["functions"] = [{"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": minimum, "max": maximum}}]
            entries.append(entry)
        if profile in {"foyer", "exploration"}:
            entries.extend([
                {"type": "minecraft:item", "name": "ffbandage:bandage", "weight": 3,
                 "functions": [{"function": "minecraft:set_count",
                                "count": {"type": "minecraft:uniform", "min": 1, "max": 2}}]},
                {"type": "minecraft:item", "name": "minecraft:potion", "weight": 2,
                 "functions": [{"function": "minecraft:set_components",
                                "components": HEALING_POTION_COMPONENTS}]},
            ])
        if spec["empty"]: entries.append({"type": "minecraft:empty", "weight": spec["empty"]})
        write_json(f"{base}/data/atelier_tresors/loot_table/chests/{profile}.json", {
            "type": "minecraft:chest", "pools": [{"rolls": spec["rolls"], "entries": entries}]
        })
        for index, chest in enumerate(spec["chests"]):
            name = f"{profile}_{index:02d}"
            modifiers.append("atelier_tresors:" + name)
            write_json(f"{base}/data/atelier_tresors/loot_modifiers/{name}.json", {
                "type": "farmersdelight:add_loot_table",
                "conditions": [{"condition": "neoforge:loot_table_id", "loot_table_id": chest}],
                "table": f"atelier_tresors:chests/{profile}",
            })
    write_json(f"{base}/data/neoforge/loot_modifiers/global_loot_modifiers.json", {"replace": False, "entries": modifiers})


def _mod_jar(pattern: str) -> Path:
    matches = list((ROOT / "pack_stage/mods").glob(pattern))
    if len(matches) != 1:
        raise RuntimeError(f"Expected exactly one mod matching {pattern}; found {len(matches)}")
    return matches[0]


def build_integration_patches() -> None:
    base = "config/paxi/datapacks/atelier_integrations"
    write_json(f"{base}/pack.mcmeta", {"pack": {"pack_format": 48, "description": "Atelier — rails et Copycats"}})
    with zipfile.ZipFile(_mod_jar("copycats-*.jar")) as jar:
        catwalk = json.loads(jar.read("data/copycats/physics_block_properties/copycat_catwalk.json"))
        board = json.loads(jar.read("data/copycats/physics_block_properties/copycat_board.json"))
        if catwalk["properties"] != board["properties"] or board["selector"] != "copycats:copycat_board":
            raise RuntimeError("Copycats physics definitions changed; review the compatibility fix")
        write_json(f"{base}/data/copycats/physics_block_properties/copycat_catwalk.json", board)
    with zipfile.ZipFile(_mod_jar("railways-*.jar")) as jar:
        names = [n for n in jar.namelist() if n.startswith("data/railways/loot_table/blocks/track_") and n.endswith(".json")]
        if not names: raise RuntimeError("No Steam 'n' Rails track loot tables found")
        for name in names:
            data = json.loads(jar.read(name))
            item = "railways:" + Path(name).stem
            drops = [e.get("name") for p in data.get("pools", []) for e in p.get("entries", []) if e.get("type") == "minecraft:item"]
            if drops != [item] or "neoforge:conditions" in data:
                raise RuntimeError(f"Unexpected track loot table: {name}")
            data["neoforge:conditions"] = [{"type": "neoforge:item_exists", "item": item}]
            write_json(f"{base}/{name}", data)
    with zipfile.ZipFile(_mod_jar("pamhc2trees-*.jar")) as jar:
        name = "data/pamhc2trees/loot_table/blocks/pamavocado.json"
        source = jar.read(name).decode("utf8")
        if source.count("pamhc2trees:pamavacado") != 1:
            raise RuntimeError("Avocado loot changed; review the compatibility fix")
        write_json(f"{base}/{name}", json.loads(source.replace("pamhc2trees:pamavacado", "pamhc2trees:pamavocado")))
    with zipfile.ZipFile(_mod_jar("create-enchantment-industry-*.jar")) as jar:
        for item in ("gem_cutter", "affix_augmentor", "brass_bookshelf", "creative_bookshelf", "ender_woven_bag", "infuser"):
            name = f"data/create_enchantment_industry/loot_table/blocks/{item}.json"
            data = json.loads(jar.read(name))
            if "neoforge:conditions" in data: raise RuntimeError(f"Unexpected conditions in {name}")
            data["neoforge:conditions"] = [{"type": "neoforge:item_exists", "item": f"create_enchantment_industry:{item}"}]
            write_json(f"{base}/{name}", data)
    # Farmer's Delight 1.3.4 expects "table" rather than the older "lootTable".
    for pattern, namespace, expected in (("expandeddelight-*.jar", "expandeddelight", 5),
                                          ("MyNethersDelight-*.jar", "mynethersdelight", 2)):
        with zipfile.ZipFile(_mod_jar(pattern)) as jar:
            names = [n for n in jar.namelist() if n.startswith(f"data/{namespace}/loot_modifiers/") and n.endswith(".json")
                     and json.loads(jar.read(n)).get("type") == "farmersdelight:add_loot_table"]
            if len(names) != expected: raise RuntimeError(f"Unexpected loot modifiers for {namespace}")
            for name in names:
                data = json.loads(jar.read(name))
                if "table" in data or "lootTable" not in data: raise RuntimeError(f"Unexpected loot format: {name}")
                data["table"] = data.pop("lootTable")
                write_json(f"{base}/{name}", data)


def build_animation_patches() -> None:
    base = "config/paxi/resourcepacks/AtelierFrancais/assets"
    with zipfile.ZipFile(_mod_jar("mowziesmobs-*.jar")) as jar:
        for name, expected in (("elokosa", 3), ("umvuthi", 4)):
            path = f"mowziesmobs/animations/{name}.animation.json"
            source = jar.read("assets/" + path).decode("utf8")
            if source.count("NaN") != expected: raise RuntimeError(f"Unexpected NaN count in {path}")
            # The exported NaN has no usable numeric value; zero is a neutral
            # fallback and leaves the surrounding motion expressions intact.
            write_json(f"{base}/{path}", json.loads(source.replace("NaN", "0")))
    with zipfile.ZipFile(_mod_jar("born_in_chaos*.jar")) as jar:
        for name in ("babyskeleton", "babyskeletondeamon", "boneimp", "scarletpersecutor"):
            path = f"born_in_chaos_v1/animations/{name}.animation.json"
            data = json.loads(jar.read("assets/" + path))
            if name == "scarletpersecutor":
                for bone in ("right_arm", "left_arm"):
                    frames = data["animations"]["attack"]["bones"][bone]["rotation"]
                    assert frames["0.8333"]["vector"][0] == "-"
                    frames["0.8333"]["vector"][0] = frames["0.0"]["vector"][0]
            else:
                frames = data["animations"]["idle"]["bones"]["tail"]["rotation"]
                assert frames["4.0"]["vector"][1] == "-"
                frames["4.0"]["vector"][1] = frames["0.0"]["vector"][1]
            write_json(f"{base}/{path}", data)
    with zipfile.ZipFile(_mod_jar("crittersandcompanions-*.jar")) as jar:
        path = "crittersandcompanions/animations/entity/baby_snail.animation.json"
        data = json.loads(jar.read("assets/" + path))
        adult = json.loads(jar.read("assets/crittersandcompanions/animations/entity/snail.animation.json"))
        if 'easeInOutSine' not in json.dumps(data["animations"]["sit"]):
            raise RuntimeError("Baby snail animation changed; review the compatibility fix")
        # The adult uses the same bone names and supplies a valid sitting pose.
        data["animations"]["sit"] = adult["animations"]["sit"]
        write_json(f"{base}/{path}", data)


def build_recipe_repairs() -> None:
    """Repair broken cross-mod recipes while preserving the intended juicer path."""
    base = "config/paxi/datapacks/atelier_recettes"
    write_json(f"{base}/pack.mcmeta", {
        "pack": {"pack_format": 48, "description": "Atelier des Saisons — recettes compatibles"}
    })
    # An early alternative to natural regeneration, before brewing is unlocked.
    write_json(f"{base}/data/atelier_recettes/recipe/remede_au_miel.json", {
        "type": "minecraft:crafting_shapeless",
        "category": "misc",
        "ingredients": [
            {"item": "minecraft:honey_bottle"},
            {"item": "minecraft:beetroot"},
            {"item": "minecraft:gold_nugget"},
        ],
        "result": {
            "id": "minecraft:potion",
            "components": HEALING_POTION_COMPONENTS,
        },
    })
    # Cultural Delight refers to an item renamed by Farmer's Delight 1.21.1.
    # Keep the original recipe and accept the doughs already shared by the pack.
    write_json(f"{base}/data/c/tags/item/foods/dough.json", {
        "replace": False, "values": ["farmersdelight:wheat_dough"]
    })
    write_json(f"{base}/data/brewinandchewin/recipe/pizza_from_dough.json", {
        "type": "culturaldelights:baking", "cooktime": 600,
        "ingredients": [
            {"tag": "c:foods/dough"}, {"item": "farmersdelight:tomato_sauce"},
            {"item": "farmersdelight:beef_patty"}, {"item": "minecraft:brown_mushroom"},
            {"item": "brewinandchewin:flaxen_cheese_wedge"},
        ],
        "result": {"id": "brewinandchewin:pizza"},
        "neoforge:conditions": [{"type": "neoforge:mod_loaded", "modid": "brewinandchewin"}],
    })
    # Expanded Delight intentionally disables these recipes in favour of its
    # juicer, but its "never" condition is not registered in NeoForge 21.1.
    for recipe in ("data/farmersdelight/recipe/melon_juice.json",
                   "data/farmersrespite/recipe/brewing/melon_juice_from_water.json"):
        write_json(f"{base}/{recipe}", {"neoforge:conditions": [{"type": "neoforge:false"}]})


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

    # ------------------------------------------------------------------ Thirst Was Reclaimed × Create 6.0.10
    # TWR 3.1.0 embarque deux recettes Create au format 1.20/Create 0.5 qui échouent au parsing en 1.21.1 / Create 6.
    write_json(f"{base}/data/thirst/recipe/compat/create/terracotta_water_bowl.json", {
        "neoforge:conditions": [{"type": "neoforge:mod_loaded", "modid": "create"}],
        "type": "create:filling",
        "ingredients": [
            {"item": "thirst:terracotta_bowl"},
            {"type": "neoforge:single", "amount": 250, "fluid": "minecraft:water"},
        ],
        "results": [
            {"id": "thirst:terracotta_water_bowl"},
        ],
    })
    write_json(f"{base}/data/thirst/recipe/compat/create/cactus.json", {
        "neoforge:conditions": [{"type": "neoforge:mod_loaded", "modid": "create"}],
        "type": "create:compacting",
        "ingredients": [
            {"item": "minecraft:cactus"},
        ],
        "results": [
            {"id": "minecraft:water", "amount": 250, "components": {"thirst:purity": 3}},
            {"id": "minecraft:green_dye"},
        ],
    })
    # Correctif Ender's Delight 1.3.1 × Farmer's Delight 1.3.4 (format result/tool sur planche à découper)
    write_json(f"{base}/data/endersdelight/recipe/chorus_pie_slice.json", {
        "type": "farmersdelight:cutting",
        "ingredients": [{"item": "endersdelight:chorus_pie"}],
        "tool": [
            {"type": "farmersdelight:item_ability", "action": "knife_dig"},
            {"tag": "c:tools/knife"},
        ],
        "result": [{"item": {"id": "endersdelight:chorus_pie_slice", "count": 4}}],
    })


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
    build_thirst_canteen_fr(base)
    build_questlog_fr(base)
    build_v14_fr(base)


def build_v14_fr(base: str) -> None:
    """Traductions françaises complètes des nouveaux mods v1.4.0 sans fr_fr (Fish 'N' Ships, Visual Workbench)."""
    woods = {
        "acacia": "en acacia",
        "birch": "en bouleau",
        "cherry": "en cerisier",
        "dark_oak": "en chêne noir",
        "jungle": "en acajou",
        "mangrove": "en palétuvier",
        "oak": "en chêne",
        "spruce": "en sapin",
        "bamboo": "en bambou",
        "driftwood": "en bois flotté",
        "crimson": "carmin",
        "warped": "biscornu",
    }
    kinds = {
        "boat": "Bateau",
        "boat_with_chest": "Bateau de stockage",
        "canoe": "Canoë",
        "canoe_with_chest": "Canoë avec coffre",
        "canoe_with_double_chest": "Canoë avec double coffre",
        "dinghy": "Canot",
        "dinghy_with_chest": "Canot avec coffre",
        "raft": "Radeau",
        "sailboat": "Voilier",
        "sailboat_with_chest": "Voilier avec coffre",
        "supply_raft": "Radeau de ravitaillement",
        "ship": "Navire de pêche",
    }
    fns: dict[str, str] = {
        "itemGroup.fish_n_ships.main": "Navigation & pêche (Fish 'N' Ships)",
        "item.fish_n_ships.icebreaker": "Brise-glace",
        "item.fish_n_ships.ship": "Navire de pêche",
        "item.fish_n_ships.trawling_net": "Filet de chalut",
    }
    for k, label in kinds.items():
        fns[f"entity.fish_n_ships.{k}"] = label
        fns[f"item.fish_n_ships.{k}_spawn_egg"] = f"Œuf de {label.lower()}"
    for w, wlabel in woods.items():
        for k, label in kinds.items():
            if k == "ship":
                continue
            fns[f"item.fish_n_ships.{w}_{k}"] = f"{label} {wlabel}"
    write_json(f"{base}/assets/fish_n_ships/lang/fr_fr.json", fns)
    write_json(f"{base}/assets/visualworkbench/lang/fr_fr.json", {
        "tag.block.visualworkbench.unaltered_workbenches": "Établis non modifiés",
    })
    build_v15_fr(base)


def build_v15_fr(base: str) -> None:
    """Traductions françaises v1.5.0 : HT's TreeChop, Tree Giant, Pam's HarvestCraft 2 - Trees."""
    write_json(f"{base}/assets/treechop/lang/fr_fr.json", {
        "block.treechop.chopped_log": "Bûche entaillée",
        "treechop.codec.bad_value": "UNE ERREUR EST SURVENUE",
        "treechop.gui.big_off": "NON",
        "treechop.gui.big_on": "OUI",
        "treechop.gui.settings.button.chopping": "Entaille",
        "treechop.gui.settings.button.felling": "Abattage",
        "treechop.gui.settings.button.nothing": "Rien",
        "treechop.gui.settings.label.chop_in_creative_mode": "Entailler en créatif",
        "treechop.gui.settings.label.chopping": "Entaille",
        "treechop.gui.settings.label.chopping_indicator": "Indicateur d'entaille",
        "treechop.gui.settings.label.feedback_messages": "Messages de confirmation",
        "treechop.gui.settings.label.felling": "Abattage",
        "treechop.gui.settings.label.felling_options": "Options d'abattage",
        "treechop.gui.settings.label.only_chop_trees_with_leaves": "Feuilles requises",
        "treechop.gui.settings.label.sneaking_inverts": "S'accroupir inverse",
        "treechop.gui.settings.label.sneaking_inverts_chopping": "S'accroupir inverse l'entaille",
        "treechop.gui.settings.label.tooltips": "Info-bulles",
        "treechop.gui.settings.tooltip.chop_in_creative_mode.on": "Autorise à entailler les arbres en créatif",
        "treechop.gui.settings.tooltip.chop_in_creative_mode.off": "Ne jamais entailler les arbres en créatif",
        "treechop.gui.settings.tooltip.chopping.on": "Entaille les arbres au lieu de casser bloc par bloc",
        "treechop.gui.settings.tooltip.chopping.off": "Ne pas entailler les arbres",
        "treechop.gui.settings.tooltip.chopping_indicator.on": "Affiche un indicateur à l'écran avant d'entailler",
        "treechop.gui.settings.tooltip.chopping_indicator.off": "Masque l'indicateur d'entaille",
        "treechop.gui.settings.tooltip.feedback_messages.on": "Affiche un message lors d'un changement par raccourci",
        "treechop.gui.settings.tooltip.feedback_messages.off": "Masque les messages de changement par raccourci",
        "treechop.gui.settings.tooltip.felling.on": "Fait tomber l'arbre entier après assez de coups",
        "treechop.gui.settings.tooltip.felling.off": "Ne pas faire tomber l'arbre entier",
        "treechop.gui.settings.tooltip.felling_options.on": "Affiche les options d'abattage sur la première page",
        "treechop.gui.settings.tooltip.felling_options.off": "Cache les options d'abattage sur la première page",
        "treechop.gui.settings.tooltip.only_chop_trees_with_leaves.on": "Entaille uniquement les bûches reliées à des feuilles",
        "treechop.gui.settings.tooltip.only_chop_trees_with_leaves.off": "Autorise à entailler même sans feuilles",
        "treechop.gui.settings.tooltip.sneaking_enables_x": "S'accroupir pour activer : %s",
        "treechop.gui.settings.tooltip.sneaking_disables_x": "S'accroupir pour désactiver : %s",
        "treechop.gui.settings.tooltip.sneaking_does_nothing": "S'accroupir ne change rien à l'entaille",
        "treechop.gui.settings.tooltip.tooltips": "Afficher les info-bulles",
        "treechop.gui.settings.title": "Réglages %s",
        "treechop.key.cycle_sneak_behavior": "Changer le comportement accroupi",
        "treechop.key.open_settings_overlay": "Ouvrir les réglages TreeChop",
        "treechop.key.toggle_chopping": "Activer/désactiver l'entaille",
        "treechop.key.toggle_felling": "Activer/désactiver l'abattage",
        "treechop.setting.chop_in_creative_mode": "Entaille en créatif",
        "treechop.setting.chopping": "Entaille",
        "treechop.setting.felling": "Abattage",
        "treechop.setting.missing_permissions": "vous n'avez pas la permission de modifier ce réglage",
        "treechop.setting.sneak_behavior": "Comportement accroupi",
        "treechop.setting.trees_must_have_leaves": "Feuilles requises pour abattre",
        "treechop.sneak_behavior.invert_chopping": "INVERSER L'ENTAILLE",
        "treechop.sneak_behavior.invert_felling": "INVERSER L'ABATTAGE",
        "treechop.sneak_behavior.none": "AUCUN",
        "treechop.subtitles.block_chopped": "Bûche entaillée",
        "treechop.waila.x_out_of_y_chops": "%d/%d coups",
        "treechop.waila.chopped_x": "%s entaillée",
        "config.waila.plugin_treechop": "HT's TreeChop",
        "config.waila.plugin_treechop.plugin": "HT's TreeChop",
        "config.waila.plugin_treechop.show_num_chops_remaining": "Coups restants",
        "config.waila.plugin_treechop.show_tree_block_counts": "Nombre de blocs",
        "config.jade.plugin_treechop.plugin": "HT's TreeChop",
        "config.jade.plugin_treechop.show_num_chops_remaining": "Coups restants",
        "config.jade.plugin_treechop.show_tree_block_counts": "Nombre de blocs",
    })
    write_json(f"{base}/assets/taxtg/lang/fr_fr.json", {
        "itemGroup.tab_giant_trees": "Arbres géants",
        "item_group.taxtg.giant_trees": "Arbres géants",
        "item.taxtg.generator_oak_tree": "Générateur de chêne géant",
        "item.taxtg.generator_jungle_tree": "Générateur d'arbre de jungle géant",
        "item.taxtg.generator_spruce_tree": "Générateur de sapin géant",
        "item.taxtg.generator_cherryblossom_tree": "Générateur de cerisier géant",
    })
    fruits_fr = {
        "acorn": ("Gland", "Chêne à glands"),
        "almond": ("Amande", "Amandier"),
        "apple": ("Pomme", "Pommier"),
        "apricot": ("Abricot", "Abricotier"),
        "avocado": ("Avocat", "Avocatier"),
        "banana": ("Banane", "Bananier"),
        "breadfruit": ("Fruit à pain", "Arbre à pain"),
        "candlenut": ("Noix de bancoul", "Bancoulier"),
        "cashew": ("Noix de cajou", "Anacardier"),
        "cherry": ("Cerise", "Cerisier"),
        "chestnut": ("Châtaigne", "Châtaignier"),
        "cinnamon": ("Cannelle", "Cannelier"),
        "coconut": ("Noix de coco", "Cocotier"),
        "date": ("Datte", "Palmier dattier"),
        "dragonfruit": ("Fruit du dragon", "Pitaya"),
        "durian": ("Durian", "Durian"),
        "fig": ("Figue", "Figuier"),
        "gooseberry": ("Groseille à maquereau", "Groseillier à maquereau"),
        "grapefruit": ("Pamplemousse", "Pamplemoussier"),
        "guava": ("Goyave", "Goyavier"),
        "hazelnut": ("Noisette", "Noisetier"),
        "jackfruit": ("Jacque", "Jacquier"),
        "lemon": ("Citron", "Citronnier"),
        "lime": ("Citron vert", "Limettier"),
        "lychee": ("Litchi", "Litchi"),
        "mango": ("Mangue", "Manguier"),
        "maple": ("Sirop d'érable", "Érable à sucre"),
        "nutmeg": ("Muscade", "Muscadier"),
        "olive": ("Olive", "Olivier"),
        "orange": ("Orange", "Oranger"),
        "papaya": ("Papaye", "Papayer"),
        "passionfruit": ("Fruit de la passion", "Passiflore"),
        "pawpaw": ("Asimine", "Asiminier"),
        "peach": ("Pêche", "Pêcher"),
        "pear": ("Poire", "Poirier"),
        "pecan": ("Noix de pécan", "Pacanier"),
        "peppercorn": ("Poivre", "Poivrier"),
        "persimmon": ("Kaki", "Plaqueminier"),
        "pinenut": ("Pignon de pin", "Pin parasol"),
        "pistachio": ("Pistache", "Pistachier"),
        "plum": ("Prune", "Prunier"),
        "pomegranate": ("Grenade", "Grenadier"),
        "rambutan": ("Ramboutan", "Ramboutanier"),
        "soursop": ("Corossol", "Corossolier"),
        "starfruit": ("Carambole", "Carambolier"),
        "tamarind": ("Tamarin", "Tamarinier"),
        "vanillabean": ("Gousse de vanille", "Vanillier"),
        "walnut": ("Noix", "Noyer"),
    }
    roasted_fr = {
        "acorn": "Gland grillé",
        "almond": "Amande grillée",
        "cashew": "Noix de cajou grillée",
        "chestnut": "Châtaigne grillée",
        "hazelnut": "Noisette grillée",
        "pecan": "Noix de pécan grillée",
        "pinenut": "Pignon de pin grillé",
        "pistachio": "Pistache grillée",
        "walnut": "Noix grillée",
    }
    pam_fr: dict[str, str] = {"itemGroup.pamhc2trees": "Arbres fruitiers (HarvestCraft 2)"}
    for key, (fruit_name, tree_name) in fruits_fr.items():
        if key == "maple":
            pam_fr["item.pamhc2trees.maplesyrupitem"] = fruit_name
        else:
            pam_fr[f"item.pamhc2trees.{key}item"] = fruit_name
        pam_fr[f"block.pamhc2trees.{key}_sapling"] = f"Pousse de {tree_name[0].lower() + tree_name[1:]}"
        pam_fr[f"block.pamhc2trees.pam{key}"] = f"{fruit_name} (sur l'arbre)"
    for key, label in roasted_fr.items():
        pam_fr[f"item.pamhc2trees.roasted{key}item"] = label
    pam_fr.update({
        "item.pamhc2trees.mapleitem": "Sirop d'érable",
        "block.pamhc2trees.pampaperbark": "Écorce de bouleau à papier",
        "block.pamhc2trees.paperbark_sapling": "Pousse de bouleau à papier",
        "block.pamhc2trees.pamspiderweb": "Toile d'araignée (sur l'arbre)",
        "block.pamhc2trees.spiderweb_sapling": "Pousse d'arbre à toiles",
    })
    write_json(f"{base}/assets/pamhc2trees/lang/fr_fr.json", pam_fr)


def build_thirst_canteen_fr(base: str) -> None:
    """Traduction française de Thirst Canteen + légère retouche de Thirst Was Reclaimed."""
    write_json(f"{base}/assets/thirstcanteen/lang/fr_fr.json", {
        "itemGroup.thirstcanteen": "Gourdes de soif",
        "item.thirstcanteen.dragon_bottle": "Gourde du dragon",
        "item.thirstcanteen.dragon_bottle_full": "Gourde du dragon (eau)",
        "item.thirstcanteen.military_bottle": "Gourde militaire",
        "item.thirstcanteen.military_bottle_full": "Gourde militaire (eau)",
        "item.thirstcanteen.leather_canteen": "Gourde en cuir",
        "item.thirstcanteen.leather_canteen_full": "Gourde en cuir (eau)",
        "tooltips.drinkable": "Eau : %1$s/%2$s",
    })
    write_json(f"{base}/assets/thirst/lang/fr_fr.json", {
        "death.attack.dehydrate": "%1$s est mort(e) de déshydratation",
        "death.attack.dehydrate.player": "%1$s est mort(e) de déshydratation en combattant %2$s",
        "item.thirst.wooden_water_bowl": "Bol d'eau en bois",
        "item.thirst.terracotta_water_bowl": "Bol d'eau en terre cuite",
        "item.thirst.terracotta_bowl": "Bol en terre cuite",
        "item.thirst.clay_bowl": "Bol en argile",
        "itemGroup.thirst": "Soif & purification",
        "thirst.purity.dirty": "Sale",
        "thirst.purity.slightly_dirty": "Un peu sale",
        "thirst.purity.acceptable": "Buvable",
        "thirst.purity.purified": "Purifiée",
        "block.thirst.sand_filter": "Filtre à sable",
        "thirst.ponder.sand_filter.header": "Purifier de l'eau avec un Filtre à sable",
        "thirst.ponder.sand_filter.text_1": "Un Filtre à sable purifie d'un cran l'eau qui le traverse",
        "thirst.ponder.sand_filter.text_2": "L'eau sale doit être pompée dans le filtre par le dessus...",
        "thirst.ponder.sand_filter.text_3": "et l'eau purifiée peut être pompée par le dessous",
        "command.thirst.query": "Soif actuelle : %1$s, désaltération : %2$s",
        "command.thirst.set": "Soif définie à %1$s, désaltération à %2$s",
        "command.thirst.enable": "Soif activée pour %1$s",
        "command.thirst.disable": "Soif désactivée pour %1$s",
        "effect.thirst.quenchness": "Désaltération",
        "effect.thirst.dehydration": "Déshydratation",
    })


def build_questlog_fr(base: str) -> None:
    """Traduction française complète de l'interface Questlog."""
    ql = {
        "key.questlog.open": "Ouvrir le journal de quêtes",
        "key.questlog.category": "Parcours (Questlog)",

        "questlog.button.read": "Lu",

        "questlog.toast.quest_completed": "Quête terminée !",
        "questlog.toast.quest_added": "Nouvelle quête !",
        "questlog.quest.completed": "Terminée",
        "questlog.quest.failed": "Échouée",
        "questlog.quest.uncollected": "Récupérer",
        "questlog.objective.completed": "Terminé",
        "questlog.objective.in_progress_singular": "En cours",
        "questlog.objective.in_progress": "%s/%s",
        "questlog.reward.collect": "Récupérer",
        "questlog.reward.collected": "Récupérée",
        "questlog.reward.uncollected": "À récupérer",
        "questlog.reward.reset": "Réinitialiser la quête",
        "questlog.gui.open": "Ouvrir le Parcours",
        "questlog.gui.open_notification": "Ouvrir le Parcours (%s)",
        "questlog.no_quests": "Aucune quête disponible",

        "questlog.info.objectives": "Objectifs",
        "questlog.info.details": "Détails",
        "questlog.info.rewards": "Récompenses",

        "command.questlog.argument.quest.unknown": "Quête inconnue",
        "command.questlog.argument.quest.invalid": "Identifiant de quête invalide",
        "command.questlog.argument.trigger.invalid": "Index de déclencheur invalide",
        "command.questlog.argument.objective.invalid": "Index d'objectif invalide",
        "command.questlog.argument.reward.invalid": "Index de récompense invalide",
        "command.questlog.reset.success": "Quête %s réinitialisée",
        "command.questlog.objective.reset_all": "Tous les objectifs réinitialisés",
        "command.questlog.objective.set_all": "Tous les objectifs validés",
        "command.questlog.objective.reset": "Objectif %s réinitialisé",
        "command.questlog.objective.set": "Objectif %s défini sur %s",
        "command.questlog.trigger.reset_all": "Tous les déclencheurs réinitialisés",
        "command.questlog.trigger.set_all": "Tous les déclencheurs validés",
        "command.questlog.trigger.reset": "Déclencheur %s réinitialisé",
        "command.questlog.trigger.set": "Déclencheur %s défini sur %s",
        "command.questlog.reward.uncollect_all": "Toutes les récompenses remises à récupérer",
        "command.questlog.reward.collect_all": "Toutes les récompenses récupérées",
        "command.questlog.reward.uncollect": "Récompense %s remise à récupérer",
        "command.questlog.reward.success": "Récompense %s récupérée",
        "command.questlog.reward.already_collected": "La récompense %s a déjà été récupérée",

        "questlog.objective.default": "Objectif",
        "questlog.objective.default.item_obtain": "Obtenir %s",
        "questlog.objective.default.item_craft": "Fabriquer %s",
        "questlog.objective.default.item_use": "Utiliser %s",
        "questlog.objective.default.item_equip": "Équiper %s",
        "questlog.objective.default.item_drop": "Jeter %s",

        "questlog.objective.default.block_mine": "Miner %s",
        "questlog.objective.default.block_place": "Poser %s",
        "questlog.objective.default.block_interact": "Interagir avec %s",

        "questlog.objective.default.entity_kill": "Éliminer %s",
        "questlog.objective.default.entity_tame": "Apprivoiser %s",
        "questlog.objective.default.entity_breed": "Élever %s",
        "questlog.objective.default.entity_approach": "Approcher %s",
        "questlog.objective.default.entity_death": "Succomber à %s",

        "questlog.objective.default.questlog.visit_biome": "Visiter un biome",
        "questlog.objective.default.questlog.visit_dimension": "Visiter une dimension",
        "questlog.objective.default.questlog.visit_structure": "Visiter une structure",
        "questlog.objective.default.questlog.visit_position": "Atteindre un lieu",
        "questlog.objective.default.questlog.advancement": "Accomplir un progrès",
        "questlog.objective.default.questlog.stat": "Améliorer une statistique",
        "questlog.objective.default.questlog.read": "Lire la note",
        "questlog.objective.default.questlog.and": "Tout accomplir",
        "questlog.objective.default.questlog.or": "Accomplir un choix",
        "questlog.objective.default.questlog.not": "Non accompli",
        "questlog.objective.default.questlog.trample": "Piétiner %s",
        "questlog.objective.default.questlog.enchant": "Enchanter %s",
        "questlog.objective.default.questlog.effect_added": "Obtenir l'effet : %s",
        "questlog.objective.default.questlog.quest_complete": "Terminer la quête : %s",

        "questlog.reward.default": "Récompense",
        "questlog.reward.default.experience": "Expérience",
        "questlog.reward.default.experience.points": "%s pts d'expérience",
        "questlog.reward.default.experience.levels": "%s niveaux d'expérience",
        "questlog.reward.default.questlog.command": "Commande",
        "questlog.reward.default.item": "Objet",
        "questlog.reward.default.questlog.loot_table": "Butin",
        "questlog.reward.default.questlog.choice.pick": "Choisir %s :",
        "questlog.reward.default.questlog.random": "Récompense aléatoire",
        "questlog.reward.default.questlog.random.rolls": "%s récompenses aléatoires",
        "questlog.reward.make_choices": "Choisir",

        "questlog.chapter.questlog.main": "Premiers pas",

        "text.autoconfig.questlog-client.title": "Configuration client Questlog",

        "text.autoconfig.questlog-client.category.button": "Bouton d'inventaire",
        "text.autoconfig.questlog-client.option.button.enabled": "Afficher le bouton",
        "text.autoconfig.questlog-client.option.button.enabled.@Tooltip": "Affiche le bouton du journal de quêtes dans l'inventaire",
        "text.autoconfig.questlog-client.option.button.relativeToInventory": "Relatif à l'inventaire",
        "text.autoconfig.questlog-client.option.button.relativeToInventory.@Tooltip": "Positionne le bouton par rapport à l'écran d'inventaire",
        "text.autoconfig.questlog-client.option.button.x": "Position X du bouton",
        "text.autoconfig.questlog-client.option.button.x.@Tooltip": "Position horizontale du bouton",
        "text.autoconfig.questlog-client.option.button.y": "Position Y du bouton",
        "text.autoconfig.questlog-client.option.button.y.@Tooltip": "Position verticale du bouton",
        "text.autoconfig.questlog-client.option.button.badgeX": "Décalage X du badge",
        "text.autoconfig.questlog-client.option.button.badgeX.@Tooltip": "Décalage horizontal du badge de notification",
        "text.autoconfig.questlog-client.option.button.badgeY": "Décalage Y du badge",
        "text.autoconfig.questlog-client.option.button.badgeY.@Tooltip": "Décalage vertical du badge de notification",
        "text.autoconfig.questlog-client.option.button.showBadge": "Afficher le badge",
        "text.autoconfig.questlog-client.option.button.showBadge.@Tooltip": "Affiche un badge lorsqu'une nouvelle quête ou récompense est disponible.",
        "text.autoconfig.questlog-client.option.button.bobbingBadge": "Badge animé",
        "text.autoconfig.questlog-client.option.button.bobbingBadge.@Tooltip": "Fait légèrement rebondir le badge de notification.",

        "text.autoconfig.questlog-client.category.gui": "Positions de l'interface",
        "text.autoconfig.questlog-client.option.gui.mainPanelX": "Décalage X panneau principal",
        "text.autoconfig.questlog-client.option.gui.mainPanelX.@Tooltip": "Décalage horizontal de la liste des quêtes",
        "text.autoconfig.questlog-client.option.gui.mainPanelY": "Décalage Y panneau principal",
        "text.autoconfig.questlog-client.option.gui.mainPanelY.@Tooltip": "Décalage vertical de la liste des quêtes",
        "text.autoconfig.questlog-client.option.gui.searchBarX": "Décalage X barre de recherche",
        "text.autoconfig.questlog-client.option.gui.searchBarX.@Tooltip": "Décalage horizontal de la barre de recherche",
        "text.autoconfig.questlog-client.option.gui.searchBarY": "Décalage Y barre de recherche",
        "text.autoconfig.questlog-client.option.gui.searchBarY.@Tooltip": "Décalage vertical de la barre de recherche",
        "text.autoconfig.questlog-client.option.gui.chapterButtonsX": "Décalage X onglets",
        "text.autoconfig.questlog-client.option.gui.chapterButtonsX.@Tooltip": "Décalage horizontal des onglets de chapitres",
        "text.autoconfig.questlog-client.option.gui.chapterButtonsY": "Décalage Y onglets",
        "text.autoconfig.questlog-client.option.gui.chapterButtonsY.@Tooltip": "Décalage vertical des onglets de chapitres",

        "text.autoconfig.questlog-client.category.colors": "Couleurs",
        "text.autoconfig.questlog-client.option.colors.textColor": "Couleur du texte",
        "text.autoconfig.questlog-client.option.colors.titleColor": "Couleur des titres",
        "text.autoconfig.questlog-client.option.colors.completedTextColor": "Couleur terminée",
        "text.autoconfig.questlog-client.option.colors.failedTextColor": "Couleur échouée",
        "text.autoconfig.questlog-client.option.colors.uncollectedTextColor": "Couleur à récupérer",
        "text.autoconfig.questlog-client.option.colors.progressTextColor": "Couleur de progression",
        "text.autoconfig.questlog-client.option.colors.hoveredTextColor": "Couleur au survol",
        "text.autoconfig.questlog-client.option.colors.searchTextColor": "Couleur de recherche",
        "text.autoconfig.questlog-client.option.colors.noQuestsColor": "Couleur vide",
        "text.autoconfig.questlog-client.option.colors.hoverFillColor": "Fond au survol",
        "text.autoconfig.questlog-client.option.colors.toastTitleColor": "Titre des notifications",
        "text.autoconfig.questlog-client.option.colors.toastDescriptionColor": "Texte des notifications",

        "text.autoconfig.questlog-client.category.preferences": "Préférences",
        "text.autoconfig.questlog-client.option.preferences.hideCompleted": "Masquer les quêtes terminées",
        "text.autoconfig.questlog-client.option.preferences.hideCompleted.@Tooltip": "Cache les quêtes déjà terminées dans le journal",
        "text.autoconfig.questlog-client.option.preferences.descriptionsCondensed": "Vue condensée",
        "text.autoconfig.questlog-client.option.preferences.descriptionsCondensed.@Tooltip": "Affiche des entrées plus compactes dans le journal",
        "text.autoconfig.questlog-client.option.preferences.completedQuestsLast": "Terminées en bas",
        "text.autoconfig.questlog-client.option.preferences.completedQuestsLast.@Tooltip": "Place toujours les quêtes terminées après les quêtes actives",
        "text.autoconfig.questlog-client.option.preferences.uncollectedQuestsFirst": "À récupérer en haut",
        "text.autoconfig.questlog-client.option.preferences.uncollectedQuestsFirst.@Tooltip": "Place les quêtes avec récompenses non récupérées en premier",

        "questlog.editor.title": "Éditeur Questlog",
        "questlog.editor.back": "Retour au journal",
        "questlog.editor.active": "Mode édition Questlog actif",
        "questlog.editor.add_quest": "Nouvelle quête",
        "questlog.editor.add_quest_short": "Quête +",
        "questlog.editor.edit_chapter": "Modifier chapitre",
        "questlog.editor.edit_chapter_short": "Édit. chap.",
        "questlog.editor.add_chapter": "Nouveau chapitre",
        "questlog.editor.add_chapter_short": "Chap. +",
        "questlog.editor.save": "Enregistrer",
        "questlog.editor.save_chapter": "Enregistrer chapitre",
        "questlog.editor.cancel": "Annuler",
        "questlog.editor.delete": "Supprimer la quête",
        "questlog.editor.duplicate": "Dupliquer",
        "questlog.editor.duplicate_trigger": "Dupliquer",
        "questlog.editor.delete_chapter": "Supprimer le chapitre",
        "questlog.menu.edit": "Modifier la quête",
        "questlog.menu.duplicate": "Dupliquer la quête",
        "questlog.menu.copy": "Copier la quête",
        "questlog.menu.paste": "Coller la quête",
        "questlog.menu.delete": "Supprimer la quête",
        "questlog.menu.add_quest": "Ajouter une quête",
        "questlog.menu.delete.confirm.title": "Confirmer la suppression",
        "questlog.menu.delete.confirm.message": "Supprimer « %s » ?",
        "questlog.menu.edit_chapter": "Modifier le chapitre",
        "questlog.menu.delete_chapter": "Supprimer le chapitre",
        "questlog.menu.add_chapter": "Ajouter un chapitre",
        "questlog.menu.edit_entry": "Modifier l'entrée",
        "questlog.menu.duplicate_entry": "Dupliquer l'entrée",
        "questlog.menu.delete_entry": "Supprimer l'entrée",
        "questlog.menu.delete_chapter.confirm.title": "Confirmer la suppression",
        "questlog.menu.delete_chapter.confirm.message": "Supprimer le chapitre « %s » ? Ses quêtes iront dans le chapitre principal.",
        "questlog.editor.id": "ID quête :",
        "questlog.editor.chapter_id": "ID chapitre :",
        "questlog.editor.title_label": "Titre :",
        "questlog.editor.description_label": "Description :",
        "questlog.editor.icon_label": "Icône (ID d'objet) :",
        "questlog.editor.chapter_label": "Chapitre :",
        "questlog.editor.order_label": "Ordre :",
        "questlog.editor.hidden": "Masquée",
        "questlog.editor.include_in_main": "Inclure dans principal",
        "questlog.editor.details_default": "Détails ouverts par défaut",
        "questlog.editor.details_disabled": "Désactiver le bouton Détails",
        "questlog.editor.objectives": "Objectifs",
        "questlog.editor.prerequisites": "Prérequis",
        "questlog.editor.rewards": "Récompenses",
        "questlog.editor.settings": "Paramètres",
        "questlog.editor.tooltip.id": "Identifiant unique de la quête (ex. questlog:ma_quete).",
        "questlog.editor.tooltip.title": "Titre affiché dans le journal.",
        "questlog.editor.tooltip.description": "Description ou instructions de la quête.",
        "questlog.editor.tooltip.icon": "Identifiant de l'objet utilisé comme icône.",
        "questlog.editor.tooltip.chapter": "Identifiant du chapitre auquel la quête appartient.",
        "questlog.editor.tooltip.order": "Indice de tri (les plus petites valeurs apparaissent en premier).",
        "questlog.editor.tooltip.hidden": "Masque totalement la quête.",
        "questlog.editor.tooltip.hide_when_completed": "Masque la quête une fois terminée et ses récompenses récupérées.",
        "questlog.editor.tooltip.include_in_main": "Affiche aussi la quête dans le chapitre principal.",
        "questlog.editor.tooltip.details_default": "Ouvre les détails de cette quête par défaut.",
        "questlog.editor.tooltip.details_disabled": "Empêche d'ouvrir la page de détails.",
        "questlog.editor.tooltip.repeatable": "Permet de refaire la quête à l'infini.",
        "questlog.editor.tooltip.global": "Valide la quête pour tous les joueurs du serveur.",
        "questlog.editor.tooltip.entry_name": "Nom affiché personnalisé (optionnel).",
        "questlog.editor.tooltip.entry_icon": "Icône personnalisée (optionnel).",
        "questlog.editor.tooltip.entry_target": "Cible (ID ou tag).",
        "questlog.editor.tooltip.entry_target.bounds": "Coordonnées ou zone cible.",
        "questlog.editor.tooltip.entry_amount": "Quantité requise ou points d'expérience.",
        "questlog.editor.tooltip.entry_range": "Rayon d'approche en blocs.",
        "questlog.editor.tooltip.entry_slot": "Emplacement : mainhand, offhand, head, chest, legs, feet.",
        "questlog.editor.auto_claim": "Auto-récupération : %s",
        "questlog.editor.tooltip.auto_claim": "Donne automatiquement la récompense à la fin de la quête.",
        "questlog.editor.tooltip.levels": "Compte en niveaux plutôt qu'en points d'expérience.",
        "questlog.editor.advanced.left_panel_width": "Largeur panneau gauche :",
        "questlog.editor.advanced.right_panel_width": "Largeur panneau droit :",
        "questlog.editor.advanced.panel_height": "Hauteur du panneau :",
        "questlog.editor.advanced.left_panel_x_offset": "Décalage X gauche :",
        "questlog.editor.advanced.left_panel_y_offset": "Décalage Y gauche :",
        "questlog.editor.advanced.right_panel_x_offset": "Décalage X droit :",
        "questlog.editor.advanced.right_panel_y_offset": "Décalage Y droit :",
        "questlog.editor.advanced.background_texture": "Texture de fond :",
        "questlog.editor.advanced.right_panel_texture": "Texture panneau droit :",
        "questlog.editor.advanced.peripheral_texture": "Texture périphérique :",
        "questlog.editor.advanced.overlay": "Texture superposée :",
        "questlog.editor.advanced.overlay_width": "Largeur overlay :",
        "questlog.editor.advanced.overlay_height": "Hauteur overlay :",
        "questlog.editor.advanced.overlay_x_offset": "Décalage X overlay :",
        "questlog.editor.advanced.overlay_y_offset": "Décalage Y overlay :",
        "questlog.editor.advanced.completed_sound": "Son de réussite :",
        "questlog.editor.advanced.triggered_sound": "Son de déblocage :",
        "questlog.editor.advanced.text_color": "Couleur texte :",
        "questlog.editor.advanced.completed_text_color": "Couleur terminé :",
        "questlog.editor.advanced.hovered_text_color": "Couleur survol :",
        "questlog.editor.advanced.title_color": "Couleur titre :",
        "questlog.editor.advanced.progress_text_color": "Couleur progression :",
        "questlog.editor.advanced.back_button_text": "Texte Retour :",
        "questlog.editor.advanced.collect_button_text": "Texte Récupérer :",
        "questlog.editor.advanced.uncollected_text": "Texte À récupérer :",
        "questlog.editor.advanced.collected_text": "Texte Récupérée :",
        "questlog.editor.advanced.description_completed": "Description (terminée) :",
        "questlog.editor.advanced.description_failed": "Description (échouée) :",
        "questlog.editor.tooltip.advanced.translatable": "Traite les textes comme des clés de traduction.",
        "questlog.editor.tooltip.advanced.toast_on_unlock": "Affiche une notification au déblocage.",
        "questlog.editor.tooltip.advanced.toast_on_complete": "Affiche une notification à la réussite.",
        "questlog.editor.tooltip.advanced.show_popup_on_unlock": "Affiche une fenêtre au déblocage.",
        "questlog.editor.tooltip.advanced.panel_size": "Taille en pixels de la texture de fond.",
        "questlog.editor.tooltip.advanced.panel_offset": "Décale le contenu du panneau.",
        "questlog.editor.tooltip.advanced.background_texture": "Texture du panneau gauche.",
        "questlog.editor.tooltip.advanced.right_panel_texture": "Texture du panneau droit.",
        "questlog.editor.tooltip.advanced.peripheral_texture": "Texture des onglets et boutons.",
        "questlog.editor.tooltip.advanced.overlay": "Texture décorative superposée.",
        "questlog.editor.tooltip.advanced.overlay_size": "Laisser vide pour garder la taille du panneau.",
        "questlog.editor.tooltip.advanced.sound": "Identifiant de son (ex. minecraft:entity.player.levelup).",
        "questlog.editor.tooltip.advanced.color": "Code couleur hexadécimal (ex. FFFFFF).",
        "questlog.editor.tooltip.advanced.button_text": "Remplace le texte par défaut.",
        "questlog.editor.tooltip.advanced.description_variant": "Remplace la description dans cet état.",
        "questlog.editor.tooltip.chapter_id": "Identifiant unique du chapitre.",
        "questlog.editor.tooltip.chapter_title": "Nom affiché sur l'onglet du chapitre.",
        "questlog.editor.tooltip.chapter_icon": "ID d'objet pour l'icône de l'onglet.",
        "questlog.editor.tooltip.chapter_order": "Indice de tri des onglets.",
        "questlog.editor.tooltip.chapter_default": "Sélectionne ce chapitre par défaut.",
        "questlog.editor.tooltip.chapter_hidden": "Masque l'onglet du chapitre.",
        "questlog.editor.chapter_hide_when_empty": "Masquer si vide : %s",
        "questlog.editor.tooltip.chapter_hide_when_empty": "Masque l'onglet tant qu'il ne contient aucune quête.",
        "questlog.editor.tooltip.duplicate_quest": "Duplique cette quête.",
        "questlog.editor.tooltip.delete_quest": "Supprime définitivement cette quête.",
        "questlog.editor.tooltip.delete_chapter": "Supprime définitivement ce chapitre.",
        "questlog.editor.tooltip.edit_entry": "Modifie cette entrée.",
        "questlog.editor.tooltip.duplicate_entry": "Duplique cette entrée.",
        "questlog.editor.tooltip.delete_entry": "Supprime cette entrée.",
        "questlog.editor.tooltip.add_entry": "Ajoute une nouvelle entrée.",
        "questlog.editor.tooltip.presets_entry": "Ajoute un modèle prédéfini.",
        "questlog.menu.add_quest_preset": "Ajouter depuis un modèle",
        "questlog.menu.back": "< Retour",
        "questlog.editor.presets": "Modèles de quêtes...",
    }
    write_json(f"{base}/assets/questlog/lang/fr_fr.json", ql)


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
    # Iris : shaders DÉSACTIVÉS par défaut pour les PC modestes.
    # Le shader léger I Like Vanilla reste pré-sélectionné (touche K pour activer, O pour choisir Complementary).
    write("config/iris.properties", "\n".join([
        "# Configuration Iris — Atelier des Saisons (profil PC modeste)",
        "shaderPack=I Like Vanilla v1.5.0b.zip",
        "enableShaders=false",
        "allowUnknownShaders=true",
        "enableDebugOptions=false",
        "disableUpdateMessage=true",
        "maxShadowRenderDistance=12",
        "colorSpace=SRGB",
        "",
    ]))

    # Sodium : profil rapide (pluie/feuilles rapides, vignette coupée, render ahead limité)
    write_json("config/sodium-options.json", {
        "quality": {
            "weather_quality": "FAST",
            "leaves_quality": "FAST",
            "enable_vignette": False,
            "use_closest_point_entity_sort": False,
        },
        "advanced": {
            "enable_memory_tracing": False,
            "use_advanced_staging_buffers": True,
            "cpu_render_ahead_limit": 2,
        },
        "performance": {
            "chunk_builder_threads": 0,
            "chunk_build_defer_mode": "ALWAYS",
            "animate_only_visible_textures": True,
            "use_entity_culling": True,
            "use_fog_occlusion": True,
            "use_block_face_culling": True,
            "use_no_error_g_l_context": True,
            "quad_splitting_mode": "SAFE",
        },
        "notifications": {
            "has_cleared_donation_button": False,
            "has_seen_donation_prompt": False,
        },
        "debug": {
            "terrain_sorting_enabled": True,
        },
    })

    # Sodium Extra : nuages rapprochés, éclaboussures pluie coupées, HUD debug stable
    write_json("config/sodium-extra-options.json", {
        "animation_settings": {
            "animation": True,
            "water": True,
            "lava": True,
            "fire": True,
            "portal": True,
            "block_animations": True,
            "sculk_sensor": True,
        },
        "particle_settings": {
            "particles": True,
            "rain_splash": False,
            "block_break": True,
            "block_breaking": True,
            "other": {},
        },
        "detail_settings": {
            "sky": True,
            "sun": True,
            "moon": True,
            "stars": True,
            "rain_snow": True,
            "biome_colors": True,
            "sky_colors": True,
        },
        "render_settings": {
            "fog_settings": {
                "advanced": False,
                "multi_dimension_fog_control": False,
                "atmospheric": {
                    "distance_chunks": 0,
                    "start_percent": 100,
                    "shape_mode": "VANILLA",
                    "cloud_fog_percent": 100,
                },
                "dimension_overrides": {},
                "protected_gameplay": {
                    "enabled_when_allowed": False,
                    "blindness_distance_blocks": 0,
                    "darkness_distance_blocks": 0,
                    "lava_distance_blocks": 0,
                    "powder_snow_distance_blocks": 0,
                    "water_distance_blocks": 0,
                },
            },
            "light_updates": True,
            "item_frame": True,
            "armor_stand": True,
            "painting": True,
            "piston": True,
            "beacon_beam": True,
            "limit_beacon_beam_height": False,
            "enchanting_table_book": True,
            "item_frame_name_tag": True,
            "player_name_tag": True,
        },
        "extra_settings": {
            "overlay_corner": "TOP_LEFT",
            "text_contrast": "NONE",
            "show_fps": False,
            "show_f_p_s_extended": True,
            "show_coords": False,
            "reduce_resolution_on_mac": False,
            "wayland_fullscreen_resolution": False,
            "wayland_fullscreen_resolution_recovery_pending": False,
            "use_adaptive_sync": False,
            "cloud_height_override": False,
            "cloud_height": 192,
            "cloud_distance": 64,
            "toasts": True,
            "advancement_toast": True,
            "recipe_toast": True,
            "system_toast": True,
            "tutorial_toast": True,
            "instant_sneak": False,
            "prevent_shaders": False,
            "panini_projection": False,
            "panini_projection_strength": 25,
            "panini_projection_quality": 150,
            "steady_debug_hud": True,
            "steady_debug_hud_refresh_interval": 1,
        },
    })

    # MoreCulling : culling agressif des feuilles (énorme gain avec Tree Giant & Pam's HC2 Trees)
    write("config/moreculling.toml", "\n".join([
        "version = 1",
        "enableSodiumMenu = true",
        "cloudCulling = true",
        "signTextCulling = true",
        "rainCulling = true",
        "dontCull = []",
        "useBlockStateCulling = true",
        "useCustomItemFrameRenderer = true",
        "itemFrameMapCulling = true",
        "useItemFrameLOD = true",
        "itemFrameLODRange = 12",
        "useItemFrame3FaceCulling = true",
        "itemFrame3FaceCullingRange = 2.0",
        "paintingCulling = true",
        'leavesCullingMode = "DEPTH"',
        "leavesCullingAmount = 2",
        "includeMangroveRoots = false",
        "endGatewayCulling = false",
        "beaconBeamCulling = true",
        "useOnModdedBlocksByDefault = true",
        "",
        "[modCompatibility]",
        "minecraft = true",
        "",
    ]))

    # Particle Rain : réduit nettement le nombre de particules de pluie/neige sur PC modestes
    write_json("config/particlerain/config.json", {
        "configVersion": 8,
        "perf": {
            "particleAmount": 400,
            "particleStormDensity": 1.0,
            "particleDistance": 12,
            "surfaceRange": 64,
        },
        "sound": {
            "rainVolume": 0.2,
            "snowVolume": 0.1,
            "windVolume": 0.1,
        },
        "wind": {
            "strength": 0.03,
            "gustFrequency": 0.15,
            "modulationSpeed": 0.1,
            "yLevelAdjustment": True,
        },
        "compat": {
            "renderDefaultRain": False,
            "renderDefaultSnow": False,
            "doDefaultSplashing": False,
            "waterTint": True,
            "tintMix": 0.6,
            "dontTintWithShaders": True,
            "crossBiomeBorder": False,
            "useHeightmapTemp": True,
            "weatherIgnoreBlocks": {
                "entries": ["#minecraft:fences", "#minecraft:all_signs", "minecraft:barrier"],
                "isWhitelist": True,
            },
            "doSpawnHeightLimit": False,
            "spawnHeightLimit": 0,
            "rippleRes": 8,
            "rippleUsePackRes": True,
        },
    })

    # Falling Leaves Plus : moins de feuilles qui tombent, durée réduite, pas de collision visuelle lourde
    write("config/fallingleavesplus-client.toml", "\n".join([
        "[vanilla]",
        "\tswirl_around = true",
        "\twind_strength = 10.0",
        "\tflow_away = false",
        "\tleaf_size = 2.0",
        "\tinitial_falling_speed = 0.021",
        "\tgravity_multiplier = 0.07",
        "",
        "[additional]",
        "\tlifetime_in_seconds = 8",
        "\twind_direction = 0.0",
        "\tthunderstorm_amplifier = 1.5",
        "\tcollide_with_visual_shapes = false",
        "\train_amplifier = 1.0",
        '\tdecay_on_ground_mode = "IMMEDIATE"',
        "",
        "[general]",
        "\tleaf_particle_chance = 0.004",
        "\tspawn_snowflakes = true",
        '\tsnow_flakes_spawning_blocks = ["minecraft:snow"]',
        "\tblock_particles = false",
        '\tdefault_leaves_blocks = ["#minecraft:leaves"]',
        "",
    ]))

    # Wakes : sillages d'eau plus légers (résolution 8, pas de particules extra, simulation allégée)
    write("config/wakes-client.toml", "\n".join([
        "disableMod = false",
        "pickBoat = true",
        'fluidWhitelist = ["minecraft:water", "minecraft:flowing_water", "tfc:salt_water", "tfc:spring_water", "tfc:river_water"]',
        "mobBlacklist = []",
        'wakeResolution = "EIGHT"',
        "wakeOpacity = 1.0",
        "blendStrength = 0.5",
        "firstPersonSplashPlane = false",
        "spawnParticles = false",
        "shaderLightPassthrough = 0.5",
        "shaderWaterHeightOffset = 0.0",
        "wakeColorIntervals = [0.05, 0.15, 0.2, 0.35, 0.52, 0.6, 0.7, 0.9]",
        'wakeColors = ["#00000000", "#289399a6", "#649ea5b0", "#b4c4cad1", "#00000000", "#b4c4cad1", "#ffffffff", "#b4c4cad1", "#649ea5b0"]',
        "debugColors = false",
        "drawDebugBoxes = false",
        "showDebugInfo = false",
        "floodFillDistance = 1",
        "floodFillTickDelay = 3",
        'renderType = "AUTO"',
        "",
        "[spawningRules]",
        '\tboatSpawning = "SIMULATION_AND_PLANES"',
        '\tplayerSpawning = "ONLY_SIMULATION"',
        '\totherPlayersSpawning = "ONLY_SIMULATION"',
        '\tmobSpawning = "ONLY_SIMULATION"',
        '\titemSpawning = "ONLY_SIMULATION"',
        '\tfishingBobberSpawning = "ONLY_SIMULATION"',
        "",
        "[wakeBehavior]",
        "\twavePropagationFactor = 0.95",
        "\twaveDecayFactor = 0.5",
        "\tinitialStrength = 20",
        "\tpaddleStrength = 100",
        "\tsplashStrength = 100",
        "",
        "[splashPlane]",
        "\tsplashPlaneWidth = 2.0",
        "\tsplashPlaneHeight = 1.5",
        "\tsplashPlaneDepth = 3.0",
        "\tsplashPlaneOffset = 0.0",
        "\tsplashPlaneGap = 1.0",
        "\tsplashPlaneResolution = 5",
        "\tmaxSplashPlaneVelocity = 0.5",
        "\tsplashPlaneScale = 0.8",
        "",
    ]))

    # Flywheel (Create) : éclairage trilinéaire plus léger que SMOOTH sans shaders
    write("config/flywheel-client.toml", "\n".join([
        'backend = "DEFAULT"',
        "limitUpdates = true",
        "workerThreads = -1",
        "",
        "[flw_backends]",
        '\tlightSmoothness = "TRI_LINEAR"',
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

    # Thirst Was Reclaimed : soif modérée, compatible Create (Sand Filter + Builder's Tea)
    write("config/thirst/common.toml", "\n".join([
        "[General]",
        "\t#How much faster is hydration depletion relative to hunger (1 means they will deplete at the same speed)",
        "\tthirstDepletionModifier = 0.85",
        "\t#Whether hydration depletion in peaceful mode",
        "\tthirstDepletionInPeace = false",
        "\t#How much is hydration depletion in nether faster than overworld",
        "\t# Default: 3.0",
        "\t# Range: 1.0 ~ 5.0",
        "\tnetherThirstDeletionModifier = 2.0",
        "\t#How much faster is hydration depletion when players with fire resistance(Range 0 to 100, 0 means not to depletion,100 means depletion like normal)",
        "\t# Default: 0",
        "\t# Range: 0 ~ 100",
        "\tfireResistanceDehydration = 0",
        "\t#Thirst depletes when player is nausea",
        "\tdepletesWhenNausea = true",
        "\t#Whether players won't be able to sprint if their thirst bar is 3 droplets or less",
        "\tmoveSlowWhenThirsty = true",
        "\t#Whether players can drink rain water",
        "\tDrinkRainWater = true",
        "\t#Whether or not drink loot will be added to vanilla loot tables",
        "\tEnableLoot = true",
        "",
        '["Drinking Mechanics"]',
        "\t#Stack size for water bottles",
        "\twaterBottleStacksize = 16",
        "\t#Whether the player can't regenerate as fast when hydration isn't full (like hunger)",
        "\tdehydrationHaltsHealthRegen = true",
        "\t#Whether hydration depletes when the player's health is regenerating (like hunger)",
        "\thealthRegenDepletesHydration = true",
        "\t#Whether dehydration from regenerating health (if enabled above) should take into account temperature and humidity",
        "\thealthRegenDehydrationIsBiomeDependent = true",
        "\t#Whether players can drink by shift-right-clicking water with an empty hand",
        "\tcanDrinkByHand = true",
        "\t#How much the player is hydrated when drinking by hand",
        "\thandDrinkingHydration = 3",
        "\t#How much the player thirst is quenched when drinking by hand",
        "\thandDrinkingQuenched = 2",
        "\t#Cooldown in ticks between drinking by hand attempts",
        "\thandDrinkingCooldown = 20",
        "\t#Whether extra hydration will convert to quenched",
        "\tExtraHydrationConvertToQuenched = true",
        "",
        "[World]",
        "\t#Y level above which water has 1 more level of purification by default (i.e Mountains)",
        "\tmountainsY = 100",
        "\t#Y level below which water has 1 more level of purification by default (i.e Caves) (for aquatic biomes, this number will be decreased by 32)",
        "\tcavesY = 48",
        "\t#How many levels of purification does running water have compared to still water",
        "\trunningWaterPurificationAmount = 1",
        "",
        '["Purity-related Effects"]',
        "\t#Whether water purity mechanics, display, propagation, and purity-related effects are enabled",
        "\tenablePurity = true",
        "\t#Whether player should gain hydration even if they recieved a purity-related debuff",
        "\tquenchThirstWhenDebuffed = true",
        "\t#% of getting poisoned after drinking dirty water",
        "\tdirtyPoisonPercentage = 20",
        "\t#% of getting sick (hunger and nausea) after drinking dirty water",
        "\tdirtyNauseaPercentage = 75",
        "\t#% of getting poisoned after drinking slightly dirty water",
        "\tslightlyDirtyPoisonPercentage = 5",
        "\t#% of getting sick (hunger and nausea) after drinking slightly dirty water",
        "\tslightlyDirtyNauseaPercentage = 30",
        "\t#% of getting poisoned after drinking acceptable water",
        "\tacceptablePoisonPercentage = 0",
        "\t#% of getting sick (hunger and nausea) after drinking acceptable water",
        "\tacceptableNauseaPercentage = 0",
        "\t#% of getting poisoned after drinking purified water",
        "\tpurifiedPoisonPercentage = 0",
        "\t#% of getting sick (hunger and nausea) after drinking purified water",
        "\tpurifiedNauseaPercentage = 0",
        "",
        '["Purification levels"]',
        "\t#How many levels of purification are added after boiling in a kettle",
        "\tkettlePurificationLevels = 2",
        "",
        '["Fermentation levels"]',
        "\t#Purification level below which fermented liquids will grow bacteria and get less purified",
        "\tfermentationMoldingThreshold = 3",
        "\t#Decrement of purification levels if water isn't purified enough when fermenting",
        "\tfermentationMoldingHarshness = 2",
        "",
        '["Create compatibility"]',
        "\t#Purification levels gained by filtering water through a Sand Filter",
        "\tsandFilterFiltrationAmount = 1",
        "\t#Millibuckets of water filtered per game tick with a Sand Filter",
        "\tsandFilterMbPerTick = 10",
        "",
    ]))

    # Thirst Was Reclaimed : hydratation des fruits de Pam's HarvestCraft 2 - Trees
    hc2_hydrating = [
        ("appleitem", 2, 3), ("apricotitem", 2, 3), ("avocadoitem", 1, 2), ("bananaitem", 1, 2),
        ("breadfruititem", 1, 2), ("cherryitem", 2, 3), ("coconutitem", 4, 5), ("dateitem", 1, 2),
        ("dragonfruititem", 3, 4), ("durianitem", 2, 3), ("figitem", 2, 3), ("gooseberryitem", 2, 3),
        ("grapefruititem", 3, 4), ("guavaitem", 2, 3), ("jackfruititem", 2, 3), ("lemonitem", 2, 3),
        ("limeitem", 2, 3), ("lycheeitem", 2, 3), ("mangoitem", 3, 4), ("maplesyrupitem", 2, 2),
        ("oliveitem", 1, 2), ("orangeitem", 3, 4), ("papayaitem", 3, 4), ("passionfruititem", 2, 3),
        ("pawpawitem", 2, 3), ("peachitem", 3, 4), ("pearitem", 3, 4), ("persimmonitem", 2, 3),
        ("plumitem", 2, 3), ("pomegranateitem", 3, 4), ("rambutanitem", 2, 3), ("soursopitem", 3, 4),
        ("starfruititem", 3, 4), ("tamarinditem", 1, 2),
    ]
    vanilla_foods = [
        ["minecraft:apple", 2, 3], ["minecraft:beetroot", 1, 2], ["minecraft:beetroot_soup", 5, 7],
        ["minecraft:carrot", 1, 2], ["minecraft:chorus_fruit", 2, 3], ["minecraft:enchanted_golden_apple", 2, 3],
        ["minecraft:glow_berries", 1, 2], ["minecraft:golden_apple", 2, 3], ["minecraft:golden_carrot", 1, 2],
        ["minecraft:honey_bottle", 3, 3], ["minecraft:melon_slice", 4, 5], ["minecraft:mushroom_stew", 2, 3],
        ["minecraft:popped_chorus_fruit", 1, 2], ["minecraft:rabbit_stew", 2, 3], ["minecraft:sweet_berries", 1, 2],
    ]
    all_foods = vanilla_foods + [[f"pamhc2trees:{k}", h, q] for k, h, q in hc2_hydrating]
    write("config/thirst/item_settings.toml", "\n".join([
        "[Drinks]",
        "\t#Defines items that will recover thirst when drunk",
        '\t#Format: [["item-id-1", hydration-amount, quenching-amount], ["item-id-2", hydration-amount, quenching-amount], ...etc]',
        '\tdrinks = [["minecraft:milk_bucket", 10, 12], ["minecraft:potion", 6, 8], ["thirst:terracotta_water_bowl", 4, 5]]',
        "",
        "[Foods]",
        "\t#Defines items that will recover thirst when eaten",
        '\t#Format: [["item-id-1", hydration-amount, quenching-amount], ["item-id-2", hydration-amount, quenching-amount], ...etc]',
        "\tfoods = " + json.dumps(all_foods),
        "",
        "[Blacklist]",
        "\t#Format: [\"examplemod:example_item_1\", \"examplemod:example_item_2\"]",
        "\titemsBlacklist = []",
        "",
        "[Remote]",
        "\t#Check GitHub for item settings for installed mods after the server starts",
        "\tenableRemoteItemSettings = true",
        "",
    ]))

    # Sable : désactive le canal UDP (basculé en TCP) pour éviter le spam UDP 254 derrière Docker / VeryCloud
    write("config/sable-common.toml", "\n".join([
        "sub_level_splitting = true",
        "sub_level_splitting_heatmap_steps = 200",
        "sub_level_tracking_range = 320.0",
        "sub_levels_with_players_cannot_unload = true",
        "sub_level_remove_min = -10000.0",
        "sub_level_remove_max = 100000.0",
        "sub_level_velocity_retained_on_load = 0.9",
        "sub_level_punch_strength_multiplier = 2.1",
        "sub_level_punch_downward_strength_multiplier = 0.175",
        "sub_level_punch_cooldown_ticks = 3",
        "disable_udp_pipeline = true",
        "attempt_udp_networking = false",
        "sub_level_saving_log_message = true",
        "verbose_serialization_logging = false",
        "",
    ]))

    # Options par défaut très optimisées pour PC modestes (profil v3 : appliquées aux nouvelles
    # installations et migrées une fois sur v1.0–v1.5.0 ; les réglages personnalisés ensuite restent intacts).
    write("defaultoptions/options.txt", "\n".join([
        "lang:fr_fr",
        "renderDistance:8",
        "simulationDistance:6",
        "entityDistanceScaling:0.5",
        "entityShadows:false",
        "particles:1",
        "graphicsMode:0",
        "maxFps:120",
        "enableVsync:true",
        "mipmapLevels:2",
        "biomeBlendRadius:0",
        'renderClouds:"fast"',
        "ao:true",
        "fullscreen:false",
        "pauseOnLostFocus:false",
        "autoJump:false",
        "soundCategory_master:1.0",
        "chatLinks:true",
        "chatLinksPrompt:true",
        "advancedItemTooltips:false",
        "skipMultiplayerWarning:true",
        "joinedFirstServer:false",
        # Raccourcis par défaut sans conflit (appliqués aux nouvelles installations)
        "key_key.sophisticatedbackpacks.open_backpack:key.keyboard.b",
        "key_key.deeperdarker.boost:key.keyboard.unknown",
        "key_key.deeperdarker.transmit:key.keyboard.unknown",
        "key_gui.xaero_open_map:key.keyboard.m",
        "key_gui.xaero_new_waypoint:key.keyboard.j",
        "key_key.voice_chat:key.keyboard.v",
        "key_key.mute_microphone:key.keyboard.n",
        "key_key.disable_voice_chat:key.keyboard.unknown",
        "key_key.veinminer_client.hold:key.keyboard.grave.accent",
        "key_key.veinminer_client.config:key.keyboard.unknown",
        "key_iris.keybind.shaderPackSelection:key.keyboard.o",
        "key_iris.keybind.reload:key.keyboard.f8",
        "key_key.createrailwaysnavigator.route_overlay_options:key.keyboard.unknown",
        "key_key.saveToolbarActivator:key.keyboard.unknown",
        "key_supplementaries.keybind.quiver:key.keyboard.unknown",
        "key_key.simplytooltips.cycle_tab:key.keyboard.unknown",
        "key_key.simplytooltips.capture_gif:key.keyboard.unknown",
        "key_treechop.key.open_settings_overlay:key.keyboard.unknown",
        "",
    ]))


def build_questlog() -> None:
    """Génère « Le Parcours de l'Atelier » : 16 chapitres et 163 quêtes en français."""
    chapters = [
        ("main", "Premiers pas", "minecraft:crafting_table", 0, True),
        ("eau_pure", "Eau pure & gourde", "thirst:sand_filter", 1, False),
        ("cuisine", "Saveurs de saison", "farmersdelight:cooking_pot", 2, False),
        ("ferme_saisons", "Ferme & saisons", "sereneseasons:calendar", 3, False),
        ("compagnons", "Compagnons", "doggytalents:training_treat", 4, False),
        ("create", "L'engrenage Create", "create:cogwheel", 5, False),
        ("magie", "Apprenti sorcier", "irons_spellbooks:copper_spell_book", 6, False),
        ("au_dela", "Au-delà", "minecraft:ender_eye", 7, False),
        ("navigation", "Navigation & stockage", "smallships:oak_cog", 8, False),
        ("quotidien", "Quotidien & confort", "comforts:hammock_white", 9, False),
        ("metiers", "Métiers & artisanat", "chipped:alchemy_bench", 10, False),
        ("batisseurs", "Bâtisseurs", "constructionwand:diamond_wand", 11, False),
        ("explorateurs", "Explorateurs", "explorerscompass:explorerscompass", 12, False),
        ("profondeurs", "Profondeurs", "spelunkery:depth_gauge", 13, False),
        ("armurerie", "Armurerie", "simplyswords:diamond_claymore", 14, False),
        ("boss", "Boss & légendes", "born_in_chaos_v1:lord_pumpkinheads_lamp", 15, False),
    ]
    for cid, name, icon, order, is_default in chapters:
        write_json(f"config/questlog/chapters/{cid}.json", {
            "name": name,
            "translatable": False,
            "icon": {"item": icon},
            "order": order,
            "default_chapter": is_default,
            "hidden": False,
        })

    def obj_obtain(item: str, label: str, count: int = 1) -> dict:
        return {
            "type": "questlog:item_obtain",
            "item": item,
            "required_amount": count,
            "display": {"name": label, "icon": {"item": item}, "translatable": False},
        }

    def obj_craft(item: str, label: str, count: int = 1) -> dict:
        return {
            "type": "questlog:item_craft",
            "item": item,
            "required_amount": count,
            "display": {"name": label, "icon": {"item": item}, "translatable": False},
        }

    def obj_place(block: str, label: str, count: int = 1) -> dict:
        return {
            "type": "questlog:block_place",
            "block": block,
            "required_amount": count,
            "display": {"name": label, "icon": {"item": block}, "translatable": False},
        }

    def obj_use(item: str, label: str, count: int = 1) -> dict:
        return {
            "type": "questlog:item_use",
            "item": item,
            "required_amount": count,
            "display": {"name": label, "icon": {"item": item}, "translatable": False},
        }

    def obj_tame(entity: str, label: str, icon: str) -> dict:
        return {
            "type": "questlog:entity_tame",
            "entity": entity,
            "required_amount": 1,
            "display": {"name": label, "icon": {"item": icon}, "translatable": False},
        }

    def obj_breed(entity: str, label: str, icon: str, count: int = 1) -> dict:
        return {
            "type": "questlog:entity_breed",
            "entity": entity,
            "required_amount": count,
            "display": {"name": label, "icon": {"item": icon}, "translatable": False},
        }

    def obj_dim(dim: str, label: str, icon: str) -> dict:
        return {
            "type": "questlog:visit_dimension",
            "dimension": dim,
            "required_amount": 1,
            "display": {"name": label, "icon": {"item": icon}, "translatable": False},
        }

    def obj_read(label: str, icon: str = "minecraft:book") -> dict:
        return {
            "type": "questlog:read",
            "display": {"name": label, "icon": {"item": icon}, "translatable": False},
        }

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

    def req_quest(qid: str) -> dict:
        return {"type": "questlog:quest_complete", "quest": f"questlog:{qid}"}

    def req_quests(*qids: str) -> list[dict]:
        return [req_quest(qid) for qid in qids]

    def rew_xp(amount: int) -> dict:
        return {"type": "questlog:experience", "experience": amount}

    def rew_item(item: str, count: int = 1) -> dict:
        return {"type": "questlog:item", "item": item, "count": count}

    def quest(qid: str, chapter: str, order: int, title: str, icon: str, desc: str,
              objectives: list[dict], rewards: list[dict], reqs: list[dict] | None = None) -> None:
        data: dict = {
            "title": title,
            "description": desc,
            "chapter": f"questlog:{chapter}",
            "sort_order": order,
            "icon": {"item": icon},
            "translatable": False,
            "toast_on_unlock": order == 1,
            "toast_on_complete": True,
            "objectives": objectives,
            "rewards": rewards,
        }
        if reqs:
            data["requirements"] = reqs
        write_json(f"config/questlog/quests/{qid}.json", data)

    # ---------------------------------------------------------------- Chapitre 1 : Premiers pas (7)
    quest("p01_bienvenue", "main", 1, "Bienvenue à l'Atelier !", "minecraft:oak_sapling",
          "Bienvenue dans Atelier des Saisons ! Ce journal regroupe votre parcours : survie, eau pure, cuisine de saison, mécanismes Create, faune et magie. Chaque saison dure 15 jours, la soif est réglée sur modérée et le chat vocal de proximité (Simple Voice Chat) est déjà actif. Cliquez sur « Lu » pour débuter !",
          [obj_read("Lire la note de bienvenue", "minecraft:oak_sapling")],
          [rew_xp(15), rew_item("minecraft:bread", 4)])
    quest("p02_bois", "main", 2, "Du bois pour bâtir", "minecraft:oak_log",
          "Coupez vos premières bûches pour démarrer votre campement.",
          [obj_obtain("minecraft:oak_log", "Récolter des bûches de chêne", 8)],
          [rew_xp(15)], [req_quest("p01_bienvenue")])
    quest("p03_etabli", "main", 3, "L'établi de l'artisan", "minecraft:crafting_table",
          "Fabriquez un établi pour débloquer vos outils et meubles.",
          [obj_craft("minecraft:crafting_table", "Fabriquer un établi")],
          [rew_xp(20), rew_item("minecraft:torch", 8)], [req_quest("p02_bois")])
    quest("p04_abri", "main", 4, "Un lit pour la nuit", "minecraft:white_bed",
          "Les nuits sont plus dangereuses qu'en vanilla : fabriquez un lit rapidement.",
          [obj_craft("minecraft:white_bed", "Fabriquer un lit blanc")],
          [rew_xp(25), rew_item("minecraft:lantern", 2)], [req_quest("p03_etabli")])
    quest("p05_four", "main", 5, "La forge du début", "minecraft:furnace",
          "Construisez un four pour cuire vos aliments, faire fondre du fer et même purifier votre eau.",
          [obj_craft("minecraft:furnace", "Fabriquer un four")],
          [rew_xp(20), rew_item("minecraft:coal", 8)], [req_quest("p03_etabli")])
    quest("p06_sac", "main", 6, "Voyager léger", "sophisticatedbackpacks:backpack",
          "Avec autant d'ingrédients, de sorts et d'outils, un sac à dos devient vite indispensable.",
          [obj_craft("sophisticatedbackpacks:backpack", "Fabriquer un sac à dos")],
          [rew_xp(35)], [req_quest("p05_four")])
    quest("p07_waystone", "main", 7, "Relier vos bases", "waystones:waystone",
          "Les pierres de téléportation (Waystones) permettent de rejoindre rapidement vos amis et vos fermes.",
          [obj_obtain("waystones:waystone", "Obtenir une Waystone")],
          [rew_xp(50), rew_item("minecraft:emerald", 4)], [req_quest("p06_sac")])

    # ---------------------------------------------------------------- Chapitre 2 : Eau pure & gourde (6)
    quest("e01_soif", "eau_pure", 1, "Une gorge sèche", "minecraft:glass_bottle",
          "La soif est active (réglage modéré) ! Accroupissez-vous et faites clic droit sur l'eau à mains nues pour boire en urgence, mais attention à la pureté : l'eau stagnante est sale. L'eau courante, en montagne ou en grotte est déjà plus propre.",
          [obj_read("Comprendre la soif et la pureté", "minecraft:glass_bottle")],
          [rew_xp(15), rew_item("minecraft:glass_bottle", 4)])
    quest("e02_bol_argile", "eau_pure", 2, "Façonner la terre cuite", "thirst:clay_bowl",
          "Façonnez un bol en argile puis cuisez-le pour obtenir un bol en terre cuite résistant.",
          [obj_craft("thirst:clay_bowl", "Fabriquer un bol en argile")],
          [rew_xp(15)], [req_quest("e01_soif")])
    quest("e03_bol_eau", "eau_pure", 3, "Bol en terre cuite", "thirst:terracotta_bowl",
          "Faites cuire un bol en argile pour obtenir un bol en terre cuite réutilisable (ou remplissez-le via un Bec verseur Create !).",
          [obj_obtain("thirst:terracotta_bowl", "Obtenir un bol en terre cuite")],
          [rew_xp(25), rew_item("minecraft:campfire", 1)], [req_quest("e02_bol_argile")])
    quest("e04_gourde", "eau_pure", 4, "La gourde du voyageur", "thirstcanteen:leather_canteen",
          "Fabriquez une gourde en cuir pour emporter plusieurs gorgées d'eau partout avec vous.",
          [obj_craft("thirstcanteen:leather_canteen", "Fabriquer une gourde en cuir")],
          [rew_xp(30), rew_item("minecraft:leather", 2)], [req_quest("e01_soif")])
    quest("e05_gourde_militaire", "eau_pure", 5, "Équipement d'expédition", "thirstcanteen:military_bottle",
          "Passez à la gourde militaire pour vos longues explorations et vos voyages dans le Nether.",
          [obj_craft("thirstcanteen:military_bottle", "Fabriquer une gourde militaire")],
          [rew_xp(45)], [req_quest("e04_gourde")])
    quest("e06_filtre_sable", "eau_pure", 6, "Purification industrielle", "thirst:sand_filter",
          "Le Filtre à sable relie Thirst Was Reclaimed à Create ! Pompez de l'eau par le dessus avec une pompe mécanique et récupérez une eau purifiée d'un cran par le dessous. Vous pouvez même en empiler plusieurs !",
          [obj_craft("thirst:sand_filter", "Fabriquer un Filtre à sable")],
          [rew_xp(60), rew_item("create:builders_tea", 2)], [req_quest("e03_bol_eau")])
    quest("e07_source", "eau_pure", 7, "L'eau au service des champs", "farm_and_charm:water_sprinkler",
          "L'eau purifiée ne désaltère pas seulement : elle fait aussi pousser les cultures. Fabriquez un arroseur automatique Farm & Charm et installez-le près de vos champs pour les hydrater sans effort. La chaîne de l'eau rejoint ainsi celle de la ferme.",
          [obj_craft("farm_and_charm:water_sprinkler", "Fabriquer un arroseur automatique")],
          [rew_xp(40)], [req_quest("e06_filtre_sable")])

    # ---------------------------------------------------------------- Chapitre 3 : Saveurs de saison (8)
    quest("c01_couteau", "cuisine", 1, "Les outils du chef", "farmersdelight:flint_knife",
          "Fabriquez votre premier couteau Farmer's Delight pour préparer vos ingrédients sur la planche à découper.",
          [obj_craft("farmersdelight:flint_knife", "Fabriquer un couteau en silex")],
          [rew_xp(15)])
    quest("c02_planche", "cuisine", 2, "Sur la planche", "farmersdelight:cutting_board",
          "La planche à découper sert aussi bien à Farmer's Delight qu'aux ponts Let's Do (laitue, poulet, bûches de cerisier noir).",
          [obj_craft("farmersdelight:cutting_board", "Fabriquer une planche à découper")],
          [rew_xp(20), rew_item("farmersdelight:tomato", 4)], [req_quest("c01_couteau")])
    quest("c03_marmite", "cuisine", 3, "À feu doux", "farmersdelight:cooking_pot",
          "Posez une marmite au-dessus d'une source de chaleur (feu de camp ou cuisinière) pour mitonner des centaines de plats !",
          [obj_craft("farmersdelight:cooking_pot", "Fabriquer une marmite")],
          [rew_xp(30), rew_item("farmersdelight:onion", 4)], [req_quest("c02_planche")])
    quest("c04_cuisine_equipee", "cuisine", 4, "Cuisine aménagée", "cookingforblockheads:cooking_table",
          "La table de cuisson de Cooking for Blockheads rassemble tous les coffres, frigos et éviers adjacents pour cuisiner sans chercher !",
          [obj_craft("cookingforblockheads:cooking_table", "Fabriquer une table de cuisson")],
          [rew_xp(40), rew_item("cookingforblockheads:sink", 1)], [req_quest("c03_marmite")])
    quest("c05_cuisine_monde", "cuisine", 5, "Cuisines du monde", "culturaldelights:avocado_toast",
          "Les addons culinaires ajoutent près de 1000 recettes : tacos, toasts à l'avocat, café, pancakes, ube, burgers et plus encore ! Goûtez ou préparez un toast à l'avocat.",
          [obj_craft("culturaldelights:avocado_toast", "Préparer un toast à l'avocat")],
          [rew_xp(35), rew_item("culturaldelights:avocado", 2)], [req_quest("c03_marmite")])
    quest("c06_cafe_matin", "cuisine", 6, "Pause café & pancakes", "rusticdelight:pancakes",
          "Préparez une pile de pancakes de Rustic Delight pour bien démarrer la journée.",
          [obj_craft("rusticdelight:pancakes", "Préparer des pancakes")],
          [rew_xp(35)], [req_quest("c03_marmite")])
    quest("c07_tonneau", "cuisine", 7, "Fermentation & cave", "brewinandchewin:keg",
          "Le tonneau (Keg) de Brewin' and Chewin' permet de brasser bières, hydromels, vins de riz et fromages. Attention : utilisez de l'eau purifiée pour éviter la moisissure !",
          [obj_craft("brewinandchewin:keg", "Fabriquer un tonneau de brassage")],
          [rew_xp(45), rew_item("brewinandchewin:tankard", 2)], [req_quest("c03_marmite")])
    quest("c08_pizza", "cuisine", 8, "Soirée pizza", "brewinandchewin:pizza",
          "Préparez une pizza entière à partager avec vos amis à l'Atelier !",
          [obj_craft("brewinandchewin:pizza", "Préparer une pizza")],
          [rew_xp(55), rew_item("brewinandchewin:flaxen_cheese_wedge", 4)], [req_quest("c07_tonneau")])
    quest("c09_boulangerie", "cuisine", 9, "Le fournil de campagne", "bakery:baguette",
          "Bakery apporte le pain et les viennoiseries de campagne : baguette et croissant se préparent sur la cuisinière Farm & Charm. Passez au fournil pour compléter votre cuisine de saison. Ces recettes passant par une station dédiée, il faut simplement obtenir les deux viennoiseries.",
          [
              obj_obtain("bakery:baguette", "Sortir une baguette du four"),
              obj_obtain("bakery:croissant", "Sortir un croissant du four"),
          ],
          [rew_xp(50)], req_quests("c03_marmite", "f03_ferme_charme"))
    quest("c10_accord_vins", "cuisine", 10, "Accord mets & vins", "candlelight:beef_wellington",
          "Candlelight et Vinery se rencontrent autour d'une table gourmande. Préparez un bœuf Wellington et produisez un vin rouge dans votre tonneau de fermentation Vinery. Un accord parfait entre cuisine et cave !",
          [
              obj_obtain("candlelight:beef_wellington", "Préparer un bœuf Wellington"),
              obj_obtain("vinery:red_wine", "Produire un vin rouge"),
          ],
          [rew_xp(80)], req_quests("c07_tonneau", "c09_boulangerie", "f08_pressoir"))
    quest("c11_salon_the", "cuisine", 11, "L'heure du thé", "herbalbrews:tea_kettle",
          "Herbal Brews ajoute un salon de thé complet à l'Atelier. Fabriquez une bouilloire à thé puis infusez un thé vert pour accompagner vos douceurs. Le petit flask de récompense se prépare au chaudron.",
          [
              obj_craft("herbalbrews:tea_kettle", "Fabriquer une bouilloire à thé"),
              obj_obtain("herbalbrews:green_tea", "Infuser un thé vert"),
          ],
          [rew_xp(60), rew_item("herbalbrews:flask", 1)],
          req_quests("c04_cuisine_equipee", "f03_ferme_charme"))
    quest("c12_douceurs_verger", "cuisine", 12, "Douceurs du verger", "rusticdelight:cherry_blossom_cheesecake",
          "Rustic Delight transforme les récoltes en desserts raffinés : cheesecake aux cerisiers, pancakes au café ou au miel. Préparez ces douceurs pour prolonger vos pauses café. Le café vient de la cuisson des grains de rusticdelight:coffee.",
          [
              obj_craft("rusticdelight:cherry_blossom_cheesecake", "Préparer un cheesecake aux cerisiers"),
              obj_craft("rusticdelight:coffee_pancakes", "Préparer des pancakes au café"),
              obj_obtain("rusticdelight:honey_pancakes", "Cuisiner des pancakes au miel"),
          ],
          [rew_xp(70)], req_quests("c06_cafe_matin", "c11_salon_the"))

    # ---------------------------------------------------------------- Chapitre 4 : Ferme & saisons (5)
    quest("f01_calendrier", "ferme_saisons", 1, "Lire les saisons", "sereneseasons:calendar",
          "Chaque saison dure 15 jours (60 jours par an). Fabriquez un calendrier pour vérifier la saison actuelle et planifier vos cultures.",
          [obj_craft("sereneseasons:calendar", "Fabriquer un calendrier")],
          [rew_xp(25), rew_item("minecraft:wheat_seeds", 8)])
    quest("f02_premiere_recolte", "ferme_saisons", 2, "Les quatre plantes", "farmersdelight:cabbage",
          "Réunissez les cultures de base de Farmer's Delight pour alimenter votre cuisine toute l'année.",
          [
              obj_obtain("farmersdelight:tomato", "Obtenir des tomates", 4),
              obj_obtain("farmersdelight:onion", "Obtenir des oignons", 4),
              obj_obtain("farmersdelight:cabbage", "Obtenir du chou", 4),
          ],
          [rew_xp(35), rew_item("farmersdelight:rice", 8)], [req_quest("f01_calendrier")])
    quest("f03_ferme_charme", "ferme_saisons", 3, "Ferme & Charme", "farm_and_charm:stove",
          "Installez une cuisinière Let's Do pour profiter des recettes croisées avec Farmer's Delight.",
          [obj_craft("farm_and_charm:stove", "Fabriquer une cuisinière Farm & Charm")],
          [rew_xp(35), rew_item("farm_and_charm:strawberry", 4)], [req_quest("f01_calendrier")])
    quest("f04_sol_riche", "ferme_saisons", 4, "La terre fertile", "farmersdelight:rich_soil",
          "Compostez de la terre organique pour créer du sol riche qui accélère la pousse de vos cultures.",
          [obj_obtain("farmersdelight:rich_soil", "Obtenir du sol riche", 4)],
          [rew_xp(40)], [req_quest("f02_premiere_recolte")])
    quest("f05_capteur", "ferme_saisons", 5, "Automatiser les saisons", "sereneseasons:season_sensor",
          "Un capteur de saison émet un signal redstone selon la saison en cours : parfait pour piloter une serre Create !",
          [obj_craft("sereneseasons:season_sensor", "Fabriquer un capteur de saison")],
          [rew_xp(45)], [req_quest("f04_sol_riche")])
    quest("f06_bucheron", "ferme_saisons", 6, "Bûcheron de l'Atelier", "minecraft:iron_axe",
          "HT's TreeChop est actif : entaille simplement la base d'un arbre (même un arbre géant Tree Giant !) pour tout faire tomber d'un coup. Accroupis-toi pour couper bloc par bloc.",
          [obj_craft("minecraft:iron_axe", "Fabriquer une hache en fer")],
          [rew_xp(25), rew_item("pamhc2trees:orange_sapling", 1)])
    quest("f07_verger", "ferme_saisons", 7, "Le verger aux 50 fruits", "pamhc2trees:mangoitem",
          "Pam's HarvestCraft 2 - Trees ajoute 50 arbres fruitiers récoltables au clic droit. Les fruits juteux réhydratent aussi ta barre de soif !",
          [obj_obtain("#c:fruits", "Récolter des fruits variés", 6)],
          [rew_xp(35), rew_item("pamhc2trees:apple_sapling", 2)], [req_quest("f06_bucheron")])
    quest("f08_pressoir", "ferme_saisons", 8, "Pressoir & cuve", "vinery:apple_press",
          "Vinery s'installe à la ferme : le pressoir à pommes, le tonneau de fermentation et le petit casier à vin posent les bases de votre cave. Le raisin récompense cette première vendange. Vous voilà prêt pour l'accord mets & vins.",
          [
              obj_craft("vinery:apple_press", "Fabriquer un pressoir à pommes"),
              obj_craft("vinery:fermentation_barrel", "Fabriquer un tonneau de fermentation"),
              obj_craft("vinery:oak_wine_rack_small", "Fabriquer un petit casier à vin"),
          ],
          [rew_xp(70), rew_item("vinery:red_grape", 4)], [req_quest("f07_verger")])
    quest("f09_poulailler", "ferme_saisons", 9, "Le poulailler", "farm_and_charm:chicken_coop",
          "Le poulailler de Farm & Charm abrite vos poules et complète la basse-cour de l'Atelier. Construisez-le puis faites se reproduire des poules pour agrandir votre petit élevage. Elles rejoignent les oiseaux de la ménagerie.",
          [
              obj_craft("farm_and_charm:chicken_coop", "Construire un poulailler"),
              obj_breed("minecraft:chicken", "Élever des poules", "minecraft:egg", 2),
          ],
          [rew_xp(60)], [req_quest("f02_premiere_recolte")])
    quest("f10_moulin", "ferme_saisons", 10, "Moulin & rôtissoire", "farm_and_charm:mincer",
          "Le hachoir et la rôtissoire de Farm & Charm préparent viandes hachées et rôtis. Installez-les près de votre cuisinière pour alimenter la cuisine de l'Atelier. Ces deux stations prolongent votre ferme gourmande.",
          [
              obj_craft("farm_and_charm:mincer", "Fabriquer un hachoir"),
              obj_craft("farm_and_charm:roaster", "Fabriquer une rôtissoire"),
          ],
          [rew_xp(60)], [req_quest("f03_ferme_charme")])
    quest("f11_potager", "ferme_saisons", 11, "Semoir & engrais", "farm_and_charm:seeder",
          "Le semoir Farm & Charm se fabrique avec des planches, une pépite de fer et des graines de blé. Il vous aide à semer proprement vos rangs de cultures. L'engrais, lui, s'obtient au séchage Farm & Charm avant de nourrir votre potager.",
          [
              obj_craft("farm_and_charm:seeder", "Fabriquer un semoir"),
              obj_obtain("farm_and_charm:fertilizer", "Obtenir 4 engrais", 4),
          ],
          [rew_xp(70), rew_item("farm_and_charm:fertilizer", 4)], [req_quest("f04_sol_riche")])

    # ---------------------------------------------------------------- Chapitre 5 : Compagnons (5)
    quest("a01_guide_faune", "compagnons", 1, "Naturaliste en herbe", "wildernature:field_guide",
          "Le monde est peuplé par Naturalist, Critters & Companions, WilderNature et Hybrid Birds. Fabriquez un filet de capture pour observer les petites bêtes.",
          [obj_craft("naturalist:capture_net", "Fabriquer un filet de capture")],
          [rew_xp(25)])
    quest("a02_chien", "compagnons", 2, "Un ami fidèle", "doggytalents:training_treat",
          "Apprivoisez un loup ! Avec Doggy Talents Next, vous pourrez l'entraîner, lui fabriquer un panier et lui apprendre des tours.",
          [obj_tame("minecraft:wolf", "Apprivoiser un loup", "minecraft:bone")],
          [rew_xp(35), rew_item("doggytalents:training_treat", 4)])
    quest("a03_panier", "compagnons", 3, "Niche douillette", "doggytalents:dog_bed",
          "Fabriquez un panier à chien pour que votre compagnon puisse se reposer et récupérer.",
          [obj_craft("doggytalents:dog_bed", "Fabriquer un panier pour chien")],
          [rew_xp(30)], [req_quest("a02_chien")])
    quest("a04_chat", "compagnons", 4, "Ronronnements à l'Atelier", "cozys-improved-cats:cat_bed",
          "Apprivoisez un chat ! Cozy's Improved Cats ajoute des paniers, jouets, gamelles et friandises.",
          [obj_tame("minecraft:cat", "Apprivoiser un chat", "minecraft:cod")],
          [rew_xp(35), rew_item("cozys-improved-cats:cat_bed", 1)])
    quest("a05_elevage", "compagnons", 5, "La basse-cour", "minecraft:wheat",
          "Lancez votre élevage en faisant se reproduire deux animaux de la ferme.",
          [obj_breed("minecraft:cow", "Élever des vaches", "minecraft:wheat", 2)],
          [rew_xp(30), rew_item("minecraft:lead", 2)])
    quest("a06_oiseaux", "compagnons", 6, "Les oiseaux de la basse-cour", "hybrid_birds:duck",
          "Hybrid Birds enrichit la basse-cour de canards, oies, dindons, cygnes et paons. Chassez quelques canards et oies pour récolter leur viande. Ces oiseaux rejoignent naturellement le poulailler et la ménagerie.",
          [
              obj_obtain("hybrid_birds:duck", "Récolter de la viande de canard"),
              obj_obtain("hybrid_birds:goose", "Récolter de la viande d'oie"),
          ],
          [rew_xp(60)], [req_quest("a05_elevage")])
    quest("a07_chat_confort", "compagnons", 7, "Un chat comme un roi", "cozys-improved-cats:cat_bed",
          "Cozy's Improved Cats complète l'adoption de votre chat avec un lit confortable et un guide dédié. Fabriquez un lit pour chat et le guide des chats pour bien vous occuper de votre félin. Ronronnements garantis à l'Atelier !",
          [
              obj_craft("cozys-improved-cats:cat_bed", "Fabriquer un lit pour chat"),
              obj_craft("cozys-improved-cats:cat_guidebook", "Fabriquer le guide des chats"),
          ],
          [rew_xp(60)], [req_quest("a04_chat")])
    quest("a08_chien_educ", "compagnons", 8, "Éduquer son chien", "doggytalents:whistle",
          "Doggy Talents Next permet d'éduquer sérieusement votre compagnon. Fabriquez un sifflet, préparez une friandise d'entraînement et une gamelle. Votre chien sera prêt à apprendre de nouveaux tours.",
          [
              obj_craft("doggytalents:whistle", "Fabriquer un sifflet"),
              obj_craft("doggytalents:training_treat", "Préparer une friandise d'entraînement"),
              obj_craft("doggytalents:food_bowl", "Fabriquer une gamelle"),
          ],
          [rew_xp(60)], [req_quest("a03_panier")])
    quest("a09_petites_betes", "compagnons", 9, "Les petites bêtes", "crittersandcompanions:silk",
          "Critters & Companions peuple les forêts de petites créatures attachantes. Récoltez de la soie sur les araignées sauteuses et leurs cocons, puis fabriquez un chapeau gland pour faire partie de la faune. Les glands se trouvent dans les feuilles de chêne.",
          [
              obj_obtain("crittersandcompanions:silk", "Récolter de la soie", 3),
              obj_craft("crittersandcompanions:acorn_hat", "Fabriquer un chapeau gland"),
          ],
          [rew_xp(70), rew_item("crittersandcompanions:silk", 2)], [req_quest("a01_guide_faune")])
    quest("a10_chasseur_primitif", "compagnons", 10, "Chasseur & naturaliste", "naturalist:knapsack",
          "Naturalist et WilderNature ajoutent cerfs, aventures et primes. Fabriquez un havresac pour partir léger, ramassez un bois de cerf laissé par les cerfs et installez un tableau de primes. La chasse devient une véritable vocation.",
          [
              obj_craft("naturalist:knapsack", "Fabriquer un havresac"),
              obj_obtain("naturalist:antler", "Ramasser un bois de cerf"),
              obj_craft("wildernature:bounty_board", "Fabriquer un tableau de primes"),
          ],
          [rew_xp(70)], [req_quest("a01_guide_faune")])
    quest("a11_menagerie", "compagnons", 11, "La ménagerie de l'Atelier", "doggytalents:canine_tracker",
          "Votre ménagerie rassemble désormais oiseaux, chats, chiens et petites bêtes. Fabriquez un traceur canin et un sac de friandises pour compléter l'équipement de vos compagnons. Cette grande famille mérite bien quatre friandises de maître !",
          [
              obj_craft("doggytalents:canine_tracker", "Fabriquer un traceur canin"),
              obj_craft("doggytalents:treat_bag", "Fabriquer un sac de friandises"),
          ],
          [rew_xp(150), rew_item("doggytalents:master_treat", 4)],
          req_quests("a06_oiseaux", "a07_chat_confort", "a08_chien_educ", "a09_petites_betes",
                      "a10_chasseur_primitif"))

    # ---------------------------------------------------------------- Chapitre 6 : L'engrenage Create (7)
    quest("cr01_andesite", "create", 1, "Alliage d'andésite", "create:andesite_alloy",
          "Tout commence par l'alliage d'andésite : le cœur de toutes vos machines Create.",
          [obj_craft("create:andesite_alloy", "Fabriquer des alliages d'andésite", 16)],
          [rew_xp(25), rew_item("create:wrench", 1)])
    quest("cr02_roue_eau", "create", 2, "Énergie hydraulique", "create:water_wheel",
          "Placez une roue à eau dans un courant pour générer vos premières unités de rotation (SU).",
          [obj_craft("create:water_wheel", "Fabriquer une roue à eau")],
          [rew_xp(30), rew_item("create:cogwheel", 8)], [req_quest("cr01_andesite")])
    quest("cr03_presse", "create", 3, "Plier le métal", "create:mechanical_press",
          "La presse mécanique transforme vos lingots en plaques indispensables pour la suite.",
          [obj_craft("create:mechanical_press", "Fabriquer une presse mécanique")],
          [rew_xp(35)], [req_quest("cr02_roue_eau")])
    quest("cr04_melangeur", "create", 4, "Mélangeur & bassin", "create:mechanical_mixer",
          "Associez un mélangeur mécanique et un bassin pour préparer du thé des bâtisseurs, du laiton et des recettes centralisées.",
          [
              obj_craft("create:mechanical_mixer", "Fabriquer un mélangeur mécanique"),
              obj_craft("create:basin", "Fabriquer un bassin"),
          ],
          [rew_xp(40), rew_item("create:builders_tea", 2)], [req_quest("cr03_presse")])
    quest("cr05_fluides", "create", 5, "La plomberie Create", "create:mechanical_pump",
          "Fabriquez des tuyaux, un réservoir et une pompe mécanique pour déplacer liquides et eau purifiée à travers le Filtre à sable.",
          [
              obj_craft("create:mechanical_pump", "Fabriquer une pompe mécanique"),
              obj_craft("create:fluid_tank", "Fabriquer un réservoir de fluide"),
          ],
          [rew_xp(45), rew_item("create:fluid_pipe", 8)], [req_quest("cr04_melangeur")])
    quest("cr06_laiton", "create", 6, "L'âge du laiton", "create:brass_ingot",
          "Utilisez un brûleur de Blaze sous le bassin pour fondre du cuivre et du zinc en laiton.",
          [obj_obtain("create:brass_ingot", "Obtenir des lingots de laiton", 8)],
          [rew_xp(50)], [req_quest("cr04_melangeur")])
    quest("cr07_train", "create", 7, "En voiture !", "create:railway_casing",
          "Posez des rails et assemblez un train pour relier les villes, les gares et les fermes de l'Atelier (Steam 'n' Rails inclus !).",
          [
              obj_craft("create:railway_casing", "Fabriquer des boîtiers ferroviaires", 2),
              obj_obtain("create:track", "Obtenir des rails Create", 16),
          ],
          [rew_xp(65), rew_item("create:controls", 1)], [req_quest("cr06_laiton")])
    quest("cr08_fer_industriel", "create", 8, "L'acier industriel", "createdeco:industrial_iron_ingot",
          "Create Deco introduit le fer industriel, décliné en coques, poutres et machines. Découpez un bloc de fer industriel Create à la scie ou récupérez neuf lingots, puis fabriquez une coque en fer industriel. Ce matériau servira bientôt aux armures steampunk de l'armurerie.",
          [
              obj_obtain("createdeco:industrial_iron_ingot", "Obtenir 9 lingots de fer industriel", 9),
              obj_craft("createdeco:industrial_iron_hull", "Fabriquer une coque en fer industriel"),
          ],
          [rew_xp(80)], [req_quest("cr06_laiton")])
    quest("cr09_logistique", "create", 9, "Logistique & colis", "create:portable_storage_interface",
          "Create 6 automatise le stockage et les colis. Fabriquez une interface de stockage portable, un commutateur de stock et une frogport à colis. Vos entrepôts n'auront jamais été aussi bien rangés.",
          [
              obj_craft("create:portable_storage_interface", "Fabriquer une interface de stockage portable"),
              obj_craft("create:stockpile_switch", "Fabriquer un commutateur de stock"),
              obj_craft("create:package_frogport", "Fabriquer une frogport à colis"),
          ],
          [rew_xp(90)], [req_quest("cr04_melangeur")])
    quest("cr10_aeronautique", "create", 10, "Rêves de ciel : enveloppes & hélices", "aeronautics:white_envelope",
          "Create Aeronautics et Sable ouvrent les airs de l'Atelier. Fabriquez une enveloppe blanche, une hélice en andésite et un palier d'hélice pour votre premier aéronef. L'ingénierie prend son envol !",
          [
              obj_craft("aeronautics:white_envelope", "Fabriquer une enveloppe blanche"),
              obj_craft("aeronautics:andesite_propeller", "Fabriquer une hélice en andésite"),
              obj_craft("aeronautics:propeller_bearing", "Fabriquer un palier d'hélice"),
          ],
          [rew_xp(100)], req_quests("cr05_fluides", "cr06_laiton"))
    quest("cr11_cockpit", "create", 11, "Le poste de pilotage", "aeronautics:aviators_goggles",
          "Il faut maintenant piloter l'appareil. Fabriquez des lunettes d'aviateur, une manette des gaz et un volant de direction Simulated. Le cockpit est prêt : cap sur les nuages.",
          [
              obj_craft("aeronautics:aviators_goggles", "Fabriquer des lunettes d'aviateur"),
              obj_craft("simulated:throttle_lever", "Fabriquer une manette des gaz"),
              obj_craft("simulated:steering_wheel", "Fabriquer un volant de direction"),
          ],
          [rew_xp(110)], [req_quest("cr10_aeronautique")])
    quest("cr12_offroad", "create", 12, "Roues & suspension tout-terrain", "offroad:tire",
          "Après le ciel, place aux chemins de terre avec Create: Offroad et Simulated. Fabriquez un pneu, un support de roue et un ressort. Votre véhicule affrontera les sentiers de l'Atelier.",
          [
              obj_craft("offroad:tire", "Fabriquer un pneu"),
              obj_craft("offroad:wheel_mount", "Fabriquer un support de roue"),
              obj_craft("simulated:spring", "Fabriquer un ressort"),
          ],
          [rew_xp(100)], [req_quest("cr11_cockpit")])
    quest("cr13_railways", "create", 13, "Signaux & chemins de fer", "railways:conductor_whistle",
          "Create Railways ajoute la signalisation et la sécurité ferroviaire. Fabriquez un sifflet de chef de gare, un sémaphore et un heurtoir. Vos trains peuvent désormais circuler en toute sérénité.",
          [
              obj_craft("railways:conductor_whistle", "Fabriquer un sifflet de chef de gare"),
              obj_craft("railways:semaphore", "Fabriquer un sémaphore"),
              obj_craft("railways:buffer", "Fabriquer un heurtoir"),
          ],
          [rew_xp(120)], [req_quest("cr07_train")])

    # ---------------------------------------------------------------- Chapitre 7 : Apprenti sorcier (6)
    quest("m01_essence", "magie", 1, "Premières étincelles", "irons_spellbooks:arcane_essence",
          "Iron's Spells 'n Spellbooks ajoute sorts, écoles de magie et grimoires. Récupérez de l'essence arcanique dans les coffres de structures ou sur les mages ennemis.",
          [obj_obtain("irons_spellbooks:arcane_essence", "Obtenir de l'essence arcanique", 4)],
          [rew_xp(30), rew_item("irons_spellbooks:common_ink", 2)])
    quest("m02_grimoire", "magie", 2, "Votre premier grimoire", "irons_spellbooks:copper_spell_book",
          "Fabriquez un grimoire en cuivre et équipez-le dans l'emplacement Curios dédié aux livres de sorts.",
          [obj_craft("irons_spellbooks:copper_spell_book", "Fabriquer un grimoire en cuivre")],
          [rew_xp(35)], [req_quest("m01_essence")])
    quest("m03_inscription", "magie", 3, "Table d'inscription", "irons_spellbooks:inscription_table",
          "La table d'inscription permet d'ajouter ou de retirer vos parchemins de sorts dans votre grimoire.",
          [obj_craft("irons_spellbooks:inscription_table", "Fabriquer une table d'inscription")],
          [rew_xp(40), rew_item("irons_spellbooks:casters_tea", 1)], [req_quest("m02_grimoire")])
    quest("m04_forge_sorts", "magie", 4, "Forge à parchemins", "irons_spellbooks:scroll_forge",
          "Assemblez une forge à parchemins pour créer vos propres sorts à partir d'encres et de catalyseurs.",
          [obj_craft("irons_spellbooks:scroll_forge", "Fabriquer une forge à parchemins")],
          [rew_xp(45), rew_item("irons_spellbooks:blank_rune", 1)], [req_quest("m03_inscription")])
    quest("m05_enclume_arcanique", "magie", 5, "Enclume arcanique", "irons_spellbooks:arcane_anvil",
          "Fusionnez deux parchemins identiques pour augmenter le niveau d'un sort ou améliorez votre équipement magique.",
          [obj_craft("irons_spellbooks:arcane_anvil", "Fabriquer une enclume arcanique")],
          [rew_xp(55)], [req_quest("m04_forge_sorts")])
    quest("m06_grimoire_fer", "magie", 6, "Mage confirmé", "irons_spellbooks:iron_spell_book",
          "Passez au grimoire en fer et forgez un lingot arcanique pour débloquer des sorts plus puissants.",
          [obj_obtain("irons_spellbooks:arcane_ingot", "Obtenir des lingots arcaniques", 4)],
          [rew_xp(70), rew_item("irons_spellbooks:epic_ink", 1)], [req_quest("m05_enclume_arcanique")])
    quest("m07_alchimie", "magie", 7, "L'alambic arcanique", "irons_spellbooks:alchemist_cauldron",
          "Iron's Spellbooks ajoute un chaudron d'alchimiste pour préparer encres et potions arcaniques. Fabriquez-le puis produisez deux encres communes au chaudron. Vos grimoires ne manqueront plus d'encre !",
          [
              obj_craft("irons_spellbooks:alchemist_cauldron", "Fabriquer un chaudron d'alchimiste"),
              obj_obtain("irons_spellbooks:common_ink", "Fabriquer 2 encres communes au chaudron", 2),
          ],
          [rew_xp(90)], [req_quest("m06_grimoire_fer")])
    quest("m08_grimoire_fer", "magie", 8, "Le grimoire de fer", "irons_spellbooks:iron_spell_book",
          "Le grimoire en fer est le palier intermédiaire de la magie Iron's Spellbooks. Assemblez une chaîne, du cuir et du papier pour le fabriquer. Il ouvre la voie aux encres supérieures et aux grimoires de pouvoir.",
          [obj_craft("irons_spellbooks:iron_spell_book", "Fabriquer un grimoire en fer")],
          [rew_xp(90)], [req_quest("m07_alchimie")])
    quest("m09_encres", "magie", 9, "Encres & parchemins", "irons_spellbooks:uncommon_ink",
          "Les encres peu communes et rares débloquent les parchemins les plus puissants. Préparez-les au chaudron d'alchimiste. Chaque encre vous rapproche des sorts de haut niveau.",
          [
              obj_obtain("irons_spellbooks:uncommon_ink", "Obtenir une encre peu commune"),
              obj_obtain("irons_spellbooks:rare_ink", "Obtenir une encre rare"),
          ],
          [rew_xp(100)], [req_quest("m08_grimoire_fer")])
    quest("m10_grimoires_pouvoir", "magie", 10, "Grimoires de pouvoir", "irons_spellbooks:gold_spell_book",
          "Les grimoires en or et en diamant exigent des matériaux rares, dont du hogskin rapporté du Nether. Fabriquez les deux ouvrages pour débloquer les sorts les plus puissants. Assurez-vous d'avoir visité le Nether avant de vous lancer.",
          [
              obj_craft("irons_spellbooks:gold_spell_book", "Fabriquer un grimoire en or"),
              obj_craft("irons_spellbooks:diamond_spell_book", "Fabriquer un grimoire en diamant"),
          ],
          [rew_xp(120)], req_quests("m09_encres", "x02_nether"))
    quest("m11_mithril_boussole", "magie", 11, "Mithril & boussole des égarements", "irons_spellbooks:mithril_ingot",
          "Le mithril est un minerai ajouté par Iron's Spellbooks, précieux pour les fabrications avancées. Fabriquez un lingot de mithril puis une boussole des égarements. La récompense en lingots arcaniques accompagnera vos prochains sorts.",
          [
              obj_craft("irons_spellbooks:mithril_ingot", "Fabriquer un lingot de mithril"),
              obj_craft("irons_spellbooks:wayward_compass", "Fabriquer une boussole des égarements"),
          ],
          [rew_xp(150), rew_item("irons_spellbooks:arcane_ingot", 2)],
          [req_quest("m10_grimoires_pouvoir")])

    # ---------------------------------------------------------------- Chapitre 8 : Au-delà (6)
    quest("x01_diamants", "au_dela", 1, "Les profondeurs", "minecraft:diamond",
          "Avec les grottes enrichies et les nouveaux minerais, préparez-vous bien avant de descendre chercher vos premiers diamants.",
          [obj_obtain("minecraft:diamond", "Obtenir des diamants", 3)],
          [rew_xp(35)])
    quest("x02_nether", "au_dela", 2, "Pénétrer dans le Nether", "minecraft:netherrack",
          "Attention : dans le Nether (Incendium), la soif descend deux fois plus vite ! La potion de Résistance au feu stoppe totalement la déshydratation.",
          [obj_dim("minecraft:the_nether", "Entrer dans le Nether", "minecraft:obsidian")],
          [rew_xp(50), rew_item("thirstcanteen:military_bottle", 1)], [req_quest("x01_diamants")])
    quest("x03_cuisine_nether", "au_dela", 3, "Gastronomie infernale", "mynethersdelight:blackstone_cooking_pot",
          "My Nether's Delight introduit une marmite en pierre noire et des recettes épicées parfaites pour résister au Nether.",
          [obj_craft("mynethersdelight:blackstone_cooking_pot", "Fabriquer une marmite en pierre noire")],
          [rew_xp(50)], [req_quest("x02_nether")])
    quest("x04_blaze", "au_dela", 4, "Bâtons de Blaze", "minecraft:blaze_rod",
          "Explorez une forteresse YUNG's pour obtenir des bâtons de Blaze indispensables aux alambics et aux brûleurs Create.",
          [obj_obtain("minecraft:blaze_rod", "Obtenir des bâtons de Blaze", 4)],
          [rew_xp(60)], [req_quest("x02_nether")])
    quest("x05_end", "au_dela", 5, "Vers l'End (Nullscape)", "minecraft:ender_eye",
          "Atteignez l'End sublimé par Nullscape et découvrez les nouvelles spécialités d'Ender's Delight.",
          [obj_dim("minecraft:the_end", "Entrer dans l'End", "minecraft:ender_eye")],
          [rew_xp(80), rew_item("thirstcanteen:dragon_bottle", 1)], [req_quest("x04_blaze")])
    quest("x06_cuisine_end", "au_dela", 6, "Le festin de l'Ender", "endersdelight:chorus_pie",
          "Célébrez votre arrivée dans l'End en préparant une tarte de chorus d'Ender's Delight !",
          [obj_craft("endersdelight:chorus_pie", "Préparer une tarte de chorus")],
          [rew_xp(90), rew_item("minecraft:golden_apple", 2)], [req_quest("x05_end")])
    quest("x07_netherite_avancee", "au_dela", 7, "Netherite enrichie", "advancednetherite:netherite_diamond_ingot",
          "Advanced Netherite permet d'alliage la Netherite avec des gemmes, sans forme fixe. Fabriquez un lingot de Netherite-diamant et un lingot de Netherite-émeraude. Ces alliages alimenteront bientôt les plastrons de l'armurerie.",
          [
              obj_craft("advancednetherite:netherite_diamond_ingot", "Fabriquer un lingot de Netherite-diamant"),
              obj_craft("advancednetherite:netherite_emerald_ingot", "Fabriquer un lingot de Netherite-émeraude"),
          ],
          [rew_xp(120)], [req_quest("x04_blaze")])
    quest("x08_netherite_fer_or", "au_dela", 8, "Maître du Nether", "advancednetherite:netherite_iron_ingot",
          "Complétez les quatre alliages Advanced Netherite avec le fer et l'or. Fabriquez un lingot de Netherite-fer et un lingot de Netherite-or. Votre maîtrise du Nether servira directement à l'armurerie.",
          [
              obj_craft("advancednetherite:netherite_iron_ingot", "Fabriquer un lingot de Netherite-fer"),
              obj_craft("advancednetherite:netherite_gold_ingot", "Fabriquer un lingot de Netherite-or"),
          ],
          [rew_xp(140)], [req_quest("x07_netherite_avancee")])

    # ---------------------------------------------------------------- Chapitre 9 : Navigation & stockage (8)
    quest("n01_canoe", "navigation", 1, "Première embarcation", "fish_n_ships:oak_canoe",
          "Fish 'N' Ships enrichit les rivières et océans avec des canoës, radeaux, voiliers et navires de pêche. Fabriquez un canoë pour longer les côtes !",
          [obj_craft("fish_n_ships:oak_canoe", "Fabriquer un canoë en chêne")],
          [rew_xp(20), rew_item("fish_n_ships:trawling_net", 1)])
    quest("n02_voilier", "navigation", 2, "Hisser la grand-voile", "fish_n_ships:oak_sailboat",
          "Passez au voilier pour traverser plus rapidement les grands océans avec un ami.",
          [obj_craft("fish_n_ships:oak_sailboat", "Fabriquer un voilier en chêne")],
          [rew_xp(35)], [req_quest("n01_canoe")])
    quest("n03_coggue", "navigation", 3, "Cap sur le large", "smallships:oak_cog",
          "Small Ships ajoute de vrais navires vanilla+ avec voiles orientables, cales et canons ! Construisez votre première coggue.",
          [obj_craft("smallships:oak_cog", "Fabriquer une coggue en chêne")],
          [rew_xp(50), rew_item("smallships:cannon_ball", 8)], [req_quest("n02_voilier")])
    quest("n04_drakkar", "navigation", 4, "Flotte d'expédition", "smallships:oak_drakkar",
          "Assemblez un drakkar rapide (ou équipez un canon !) pour vos raids côtiers et vos grandes traversées.",
          [obj_craft("smallships:oak_drakkar", "Fabriquer un drakkar en chêne")],
          [rew_xp(65), rew_item("smallships:cotton_sails", 1)], [req_quest("n03_coggue")])
    quest("n05_coffres", "navigation", 5, "Stockage évolutif", "sophisticatedstorage:barrel",
          "Sophisticated Storage permet d'améliorer vos coffres et tonneaux (fer, or, diamant) et d'y ajouter des modules comme dans vos sacs à dos.",
          [obj_craft("sophisticatedstorage:barrel", "Fabriquer un tonneau évolutif")],
          [rew_xp(25), rew_item("sophisticatedstorage:basic_to_iron_tier_upgrade", 1)])
    quest("n06_terminal", "navigation", 6, "Terminal de l'Atelier", "toms_storage:storage_terminal",
          "Reliez tous vos coffres adjacents avec un connecteur d'inventaire et posez un terminal Tom's Simple Storage pour retrouver n'importe quel ingrédient en une seconde !",
          [
              obj_craft("toms_storage:inventory_connector", "Fabriquer un connecteur d'inventaire"),
              obj_craft("toms_storage:storage_terminal", "Fabriquer un terminal de stockage"),
          ],
          [rew_xp(45)], [req_quest("n05_coffres")])
    quest("n07_enchants", "navigation", 7, "Usine à enchantements", "create_enchantment_industry:blaze_enchanter",
          "Create: Enchantment Industry automatise l'XP liquide, les livres enchantés et la copie d'enchantements : idéal avec Iron's Spells !",
          [obj_craft("create_enchantment_industry:blaze_enchanter", "Fabriquer un enchanteur Blaze")],
          [rew_xp(60)])
    quest("n08_decoupe", "navigation", 8, "Chef automatisé", "sliceanddice:slicer",
          "Associez le trancheur (Slicer) de Create: Slice & Dice à votre chaîne Farmer's Delight pour préparer vos ingrédients automatiquement.",
          [obj_craft("sliceanddice:slicer", "Fabriquer un trancheur Create")],
          [rew_xp(45)])
    quest("n09_boussoles", "navigation", 9, "Boussoles d'exploration", "explorerscompass:explorerscompass",
          "ExplorersCompass et Nature's Compass vous aident à trouver structures et biomes. Fabriquez la boussole d'explorateur et la boussole de la nature. Elles prépareront vos grandes expéditions.",
          [
              obj_craft("explorerscompass:explorerscompass", "Fabriquer une boussole d'explorateur"),
              obj_craft("naturescompass:naturescompass", "Fabriquer une boussole de la nature"),
          ],
          [rew_xp(60)], [req_quest("n02_voilier")])
    quest("n10_flottille", "navigation", 10, "Flottille de bois", "fish_n_ships:birch_canoe",
          "Fish 'N' Ships décline canoës et voiliers dans tous les bois. Fabriquez un canoë en bouleau et un voilier en sapin. De quoi varier les plaisirs sur les rivières et les côtes.",
          [
              obj_craft("fish_n_ships:birch_canoe", "Fabriquer un canoë en bouleau"),
              obj_craft("fish_n_ships:spruce_sailboat", "Fabriquer un voilier en sapin"),
          ],
          [rew_xp(80)], [req_quest("n04_drakkar")])
    quest("n11_altimetre", "navigation", 11, "Prendre de l'altitude", "supplementaries:altimeter",
          "Supplementaries et Simulated/Create permettent de mesurer l'altitude. Fabriquez un altimètre et un capteur d'altitude. Ces instruments seront précieux pour l'aéronautique.",
          [
              obj_craft("supplementaries:altimeter", "Fabriquer un altimètre"),
              obj_craft("simulated:altitude_sensor", "Fabriquer un capteur d'altitude"),
          ],
          [rew_xp(100)], req_quests("n02_voilier", "cr03_presse"))

    # ---------------------------------------------------------------- Chapitre 10 : Quotidien & confort (10)
    quest("q01_hamac", "quotidien", 1, "Un hamac pour souffler", "comforts:hammock_white",
          "Comforts ajoute des hamacs pour se reposer n'importe où. Fabriquez un hamac blanc et une corde avec un clou pour l'installer. Après l'effort, place à une petite sieste à l'Atelier.",
          [
              obj_craft("comforts:hammock_white", "Fabriquer un hamac"),
              obj_craft("comforts:rope_and_nail", "Fabriquer une corde et un clou"),
          ],
          [rew_xp(30)], [req_quest("p04_abri")])
    quest("q02_bureau", "quotidien", 2, "Le coin bureau", "furniture:oak_desk",
          "Furniture et Candlelight habillent votre intérieur d'un coin bureau studieux. Fabriquez un bureau en chêne et une machine à écrire en fer. De quoi rédiger les mémoires de l'Atelier.",
          [
              obj_craft("furniture:oak_desk", "Fabriquer un bureau en chêne"),
              obj_craft("candlelight:typewriter_iron", "Fabriquer une machine à écrire"),
          ],
          [rew_xp(35)], [req_quest("q01_hamac")])
    quest("q03_mobilier", "quotidien", 3, "Menuisier d'intérieur", "refurbished_furniture:workbench",
          "Refurbished Furniture possède son propre établi d'intérieur. Fabriquez-le, puis réalisez une table et une chaise en chêne sur cet établi dédié. Votre salle à manger prend forme.",
          [
              obj_craft("refurbished_furniture:workbench", "Fabriquer un établi d'intérieur"),
              obj_obtain("refurbished_furniture:oak_table", "Obtenir une table en chêne"),
              obj_obtain("refurbished_furniture:oak_chair", "Obtenir une chaise en chêne"),
          ],
          [rew_xp(50)], [req_quest("q02_bureau")])
    quest("q04_cuisine_moderne", "quotidien", 4, "La cuisine moderne", "refurbished_furniture:dark_fridge",
          "Équipez la cuisine de Refurbished Furniture : réfrigérateur sombre, micro-ondes sombre et placards en chêne. Rangez provisions et plats préparés dans un décor contemporain. La cuisine de l'Atelier entre dans une nouvelle ère.",
          [
              obj_obtain("refurbished_furniture:dark_fridge", "Obtenir un réfrigérateur sombre"),
              obj_obtain("refurbished_furniture:dark_microwave", "Obtenir un micro-ondes sombre"),
              obj_obtain("refurbished_furniture:oak_kitchen_cabinetry", "Obtenir des placards de cuisine en chêne"),
          ],
          [rew_xp(60)], req_quests("q03_mobilier", "c03_marmite"))
    quest("q05_salon", "quotidien", 5, "Un salon accueillant", "refurbished_furniture:light_gray_sofa",
          "Refurbished Furniture et Furniture s'unissent pour un salon chaleureux. Obtenez un canapé gris clair, fabriquez une armoire en chêne et une horloge en chêne. Vos invités seront bien installés.",
          [
              obj_obtain("refurbished_furniture:light_gray_sofa", "Obtenir un canapé gris clair"),
              obj_craft("furniture:oak_cabinet", "Fabriquer une armoire en chêne"),
              obj_craft("furniture:oak_clock", "Fabriquer une horloge en chêne"),
          ],
          [rew_xp(55)], [req_quest("q03_mobilier")])
    quest("q06_couture", "quotidien", 6, "Atelier de couture & plans", "furniture:sewing_kit",
          "Furniture fournit un nécessaire de couture et des plans de meubles. Fabriquez les deux pour compléter votre atelier d'intérieur. Dessins et tissus n'attendent plus que vous.",
          [
              obj_craft("furniture:sewing_kit", "Fabriquer un nécessaire de couture"),
              obj_craft("furniture:blueprints", "Fabriquer des plans de meubles"),
          ],
          [rew_xp(50)], [req_quest("q03_mobilier")])
    quest("q07_organisation", "quotidien", 7, "Tout est à sa place", "supplementaries:blackboard",
          "Supplementaries aide à organiser chaque pièce : tableau noir, panneau d'affichage, étagère murale et paillasson. Fabriquez ces quatre éléments pour tenir votre bureau et votre maison. L'ordre, c'est la classe !",
          [
              obj_craft("supplementaries:blackboard", "Fabriquer un tableau noir"),
              obj_craft("supplementaries:notice_board", "Fabriquer un panneau d'affichage"),
              obj_craft("supplementaries:item_shelf", "Fabriquer une étagère murale"),
              obj_craft("supplementaries:doormat", "Fabriquer un paillasson"),
          ],
          [rew_xp(55)], [req_quest("q02_bureau")])
    quest("q08_decoration", "quotidien", 8, "Objets du monde & bric-à-brac", "supplementaries:globe",
          "Supplementaries regorge d'objets décoratifs et pratiques. Le globe terrestre s'obtient auprès du marchand ambulant, dans les épaves ou en récompense ; les grilles ne font que convertir globe et globe sépia. Fabriquez aussi une table tournante, un pot de fleurs mural et un robinet pour compléter le décor.",
          [
              obj_obtain("supplementaries:globe", "Obtenir un globe terrestre"),
              obj_craft("supplementaries:turn_table", "Fabriquer une table tournante"),
              obj_craft("supplementaries:planter", "Fabriquer un pot de fleurs mural"),
              obj_craft("supplementaries:faucet", "Fabriquer un robinet"),
          ],
          [rew_xp(60)], [req_quest("q07_organisation")])
    quest("q09_village", "quotidien", 9, "Le village voisin", "village_taverns:barrel",
          "Village Taverns et Village's Plus rapprochent votre Atelier de la vie du village. Fabriquez un tonneau de taverne et une table d'horticulteur, puis échangez régulièrement avec les villageois. Les échanges déjà effectués comptent pour cette quête.",
          [
              obj_craft("village_taverns:barrel", "Fabriquer un tonneau de taverne"),
              obj_craft("villagersplus:oak_horticulturist_table", "Fabriquer une table d'horticulteur"),
              obj_stat("minecraft:traded_with_villager", "Échanger avec les villageois", "minecraft:emerald", 8),
          ],
          [rew_xp(70), rew_item("minecraft:emerald", 4)], [req_quest("q03_mobilier")])
    quest("q10_foyer", "quotidien", 10, "Le foyer de l'Atelier", "cookingforblockheads:counter",
          "Cooking for Blockheads rassemble toute votre cuisine autour d'une table de cuisson. Complétez le foyer avec un plan de travail, un placard, un évier et un porte-épices. La cuisine n'a jamais été aussi fonctionnelle.",
          [
              obj_craft("cookingforblockheads:counter", "Fabriquer un plan de travail"),
              obj_craft("cookingforblockheads:cabinet", "Fabriquer un placard de cuisine"),
              obj_craft("cookingforblockheads:sink", "Fabriquer un évier"),
              obj_craft("cookingforblockheads:spice_rack", "Fabriquer un porte-épices"),
          ],
          [rew_xp(150), rew_item("minecraft:emerald", 8)],
          req_quests("q04_cuisine_moderne", "q05_salon", "q08_decoration", "q09_village"))

    # ---------------------------------------------------------------- Chapitre 11 : Métiers & artisanat (12)
    quest("t01_initiation", "metiers", 1, "Les mains habiles", "chipped:carpenters_table",
          "Chipped décline les tables de métiers de village en de nombreux styles. Commencez par une table de charpentier et une table de maçon. Elles ouvrent la voie à tout l'artisanat de l'Atelier.",
          [
              obj_craft("chipped:carpenters_table", "Fabriquer une table de charpentier"),
              obj_craft("chipped:mason_table", "Fabriquer une table de maçon"),
          ],
          [rew_xp(50)], [req_quest("p03_etabli")])
    quest("t02_tisserand", "metiers", 2, "Tisserand de l'Atelier", "chipped:loom_table",
          "La table de tisserand Chipped complète la soie des petites bêtes de Critters & Companions. Fabriquez la table de tisserand et récoltez trois soies. Tissez ensuite vos propres créations.",
          [
              obj_craft("chipped:loom_table", "Fabriquer une table de tisserand"),
              obj_obtain("crittersandcompanions:silk", "Récolter de la soie", 3),
          ],
          [rew_xp(60)], [req_quest("t01_initiation")])
    quest("t03_verrier", "metiers", 3, "Souffleur de verre", "chipped:glassblower",
          "Ajoutez la table de souffleur de verre Chipped à votre atelier. Réunissez huit blocs de verre, par fonte de sable, achat ou butin. Le verre se mariera à merveille avec vos fenêtres Macaw's.",
          [
              obj_craft("chipped:glassblower", "Fabriquer une table de souffleur de verre"),
              obj_obtain("minecraft:glass", "Obtenir 8 blocs de verre", 8),
          ],
          [rew_xp(60)], [req_quest("t01_initiation")])
    quest("t04_bricoleur", "metiers", 4, "Bricoleur & soufflet", "chipped:tinkering_table",
          "La table de bricoleur Chipped et le soufflet de Supplementaries font bon ménage. Fabriquez ces deux éléments pour vos travaux de forge et de mécanique. Petit matériel, grands résultats.",
          [
              obj_craft("chipped:tinkering_table", "Fabriquer une table de bricoleur"),
              obj_craft("supplementaries:bellows", "Fabriquer un soufflet"),
          ],
          [rew_xp(60)], [req_quest("t01_initiation")])
    quest("t05_herboriste", "metiers", 5, "Herboriste du village", "chipped:botanist_workbench",
          "Chipped et Village's Plus ajoutent établi de botaniste et table d'horticulteur. Fabriquez-les pour lier artisanat et cultures de l'Atelier. La récolte de demain se prépare dès aujourd'hui.",
          [
              obj_craft("chipped:botanist_workbench", "Fabriquer un établi de botaniste"),
              obj_craft("villagersplus:oak_horticulturist_table", "Fabriquer une table d'horticulteur"),
          ],
          [rew_xp(70)], req_quests("t01_initiation", "f02_premiere_recolte"))
    quest("t06_alchimiste", "metiers", 6, "Alchimiste de l'Atelier", "chipped:alchemy_bench",
          "L'établi d'alchimie Chipped rencontre la table d'alchimiste Village's Plus et l'essence arcanique d'Iron's Spellbooks. Fabriquez les deux tables pour unir magie et savoir villageois. Les encres n'ont qu'à bien se tenir.",
          [
              obj_craft("chipped:alchemy_bench", "Fabriquer un établi d'alchimie"),
              obj_craft("villagersplus:alchemist_table", "Fabriquer une table d'alchimiste"),
          ],
          [rew_xp(90)], req_quests("t04_bricoleur", "m01_essence"))
    quest("t07_occultiste", "metiers", 7, "Devin & occultiste", "villagersplus:occultist_table",
          "La table d'occultiste de Village's Plus s'allie à la magie d'Iron's Spellbooks. Fabriquez-la puis réunissez deux perles de l'End. Les mystères de l'Atelier n'attendent plus que vous.",
          [
              obj_craft("villagersplus:occultist_table", "Fabriquer une table d'occultiste"),
              obj_obtain("minecraft:ender_pearl", "Obtenir 2 perles de l'End", 2),
          ],
          [rew_xp(90)], req_quests("t06_alchimiste", "m02_grimoire"))
    quest("t08_oceanographe", "metiers", 8, "Oceanographe & épaves", "villagersplus:oceanographer_table",
          "La table d'océanographe de Village's Plus et Aquamirae vous envoient explorer les mers. Fabriquez la table puis partez à la recherche d'une épave. Les océans de l'Atelier cachent bien des trésors.",
          [
              obj_craft("villagersplus:oceanographer_table", "Fabriquer une table d'océanographe"),
              obj_visit_structure("aquamirae:shipwreck", "Explorer une épave", "minecraft:map"),
          ],
          [rew_xp(80)], req_quests("t01_initiation", "n02_voilier"))
    quest("t09_cuisinier", "metiers", 9, "Cuisinier de l'Atelier", "cookingforblockheads:tool_rack",
          "Cooking for Blockheads fournit porte-ustensiles, planche à découper et panier à fruits. Fabriquez ces trois éléments pour compléter votre cuisine. Chaque outil a sa place.",
          [
              obj_craft("cookingforblockheads:tool_rack", "Fabriquer un porte-ustensiles"),
              obj_craft("cookingforblockheads:cutting_board", "Fabriquer une planche à découper"),
              obj_craft("cookingforblockheads:fruit_basket", "Fabriquer un panier à fruits"),
          ],
          [rew_xp(70)], [req_quest("c03_marmite")])
    quest("t10_cordier", "metiers", 10, "Cordier & emballeur", "supplementaries:rope",
          "Avec Supplementaries, la corde et le sac se fabriquent facilement. Confectionnez-les pour vos petits artisanats du quotidien. Ils serviront aussi bien au hamac qu'aux expéditions.",
          [
              obj_craft("supplementaries:rope", "Fabriquer de la corde"),
              obj_craft("supplementaries:sack", "Fabriquer un sac"),
          ],
          [rew_xp(50)], [req_quest("p03_etabli")])
    quest("t11_fourneaux", "metiers", 11, "Cuisinier de feu", "candlelight:cooking_pan",
          "Candlelight ajoute poêle et marmite pour les plats mijotés. Fabriquez les deux pour varier les préparations de l'Atelier. Les bons petits plats se préparent aussi sur Candlelight.",
          [
              obj_craft("candlelight:cooking_pan", "Fabriquer une poêle"),
              obj_craft("candlelight:cooking_pot", "Fabriquer une marmite Candlelight"),
          ],
          [rew_xp(60)], [req_quest("c03_marmite")])
    quest("t12_village_artisans", "metiers", 12, "Le village des artisans", "minecraft:emerald",
          "Tous les artisanats sont en place : le village tourne à plein régime. Échangez vingt fois avec les villageois et discutez dix fois avec eux ; les statistiques déjà accumulées comptent. Cette récompense célèbre votre réseau d'artisans.",
          [
              obj_stat("minecraft:traded_with_villager", "Échanger avec les villageois", "minecraft:emerald", 20),
              obj_stat("minecraft:talked_to_villager", "Discuter avec les villageois", "minecraft:book", 10),
          ],
          [rew_xp(200), rew_item("minecraft:emerald", 12)],
          req_quests("t02_tisserand", "t03_verrier", "t04_bricoleur", "t05_herboriste",
                      "t06_alchimiste", "t07_occultiste", "t08_oceanographe", "t09_cuisinier",
                      "t10_cordier", "t11_fourneaux"))

    # ---------------------------------------------------------------- Chapitre 12 : Bâtisseurs (9)
    quest("b01_baguette", "batisseurs", 1, "La baguette de construction", "constructionwand:stone_wand",
          "Construction Wand permet de poser plusieurs blocs d'un seul coup. Commencez avec la baguette en pierre pour bâtir plus vite vos premières structures. Les grands chantiers de l'Atelier commencent ici.",
          [obj_craft("constructionwand:stone_wand", "Fabriquer une baguette en pierre")],
          [rew_xp(40)], [req_quest("p03_etabli")])
    quest("b02_toits", "batisseurs", 2, "Toits & fenêtres", "mcwroofs:oak_roof",
          "Macaw's Roofs et Macaw's Windows habillent vos maisons. Fabriquez un toit en chêne et une fenêtre en chêne. Votre toit prend enfin des allures de demeure.",
          [
              obj_craft("mcwroofs:oak_roof", "Fabriquer un toit en chêne"),
              obj_craft("mcwwindows:oak_window", "Fabriquer une fenêtre en chêne"),
          ],
          [rew_xp(50)], [req_quest("b01_baguette")])
    quest("b03_portes", "batisseurs", 3, "Portes & clôtures", "mcwdoors:oak_four_panel_door",
          "Macaw's Doors et Macaw's Fences multiplient portes et barrières en bois. Fabriquez une porte à quatre panneaux et une palissade en chêne. De quoi fermer et clôturer avec style.",
          [
              obj_craft("mcwdoors:oak_four_panel_door", "Fabriquer une porte à quatre panneaux"),
              obj_craft("mcwfences:oak_picket_fence", "Fabriquer une palissade en chêne"),
          ],
          [rew_xp(50)], [req_quest("b01_baguette")])
    quest("b04_ponts", "batisseurs", 4, "Ponts & chemins", "mcwbridges:oak_log_bridge_middle",
          "Macaw's Bridges, Paths et Trapdoors relient vos constructions au paysage. Fabriquez un pont en rondins, un chemin en planches et une trappe en tonneau. Les chemins de l'Atelier ne s'arrêtent plus aux portes.",
          [
              obj_craft("mcwbridges:oak_log_bridge_middle", "Fabriquer un pont en rondins"),
              obj_craft("mcwpaths:oak_planks_path", "Fabriquer un chemin en planches"),
              obj_craft("mcwtrpdoors:oak_barrel_trapdoor", "Fabriquer une trappe en tonneau"),
          ],
          [rew_xp(60)], [req_quest("b01_baguette")])
    quest("b05_baguettes_fer", "batisseurs", 5, "Baguettes renforcées", "constructionwand:iron_wand",
          "Construction Wand propose des paliers en fer et en diamant. Fabriquez la baguette en fer puis la baguette en diamant. Chaque palier accélère encore vos chantiers.",
          [
              obj_craft("constructionwand:iron_wand", "Fabriquer une baguette en fer"),
              obj_craft("constructionwand:diamond_wand", "Fabriquer une baguette en diamant"),
          ],
          [rew_xp(70)], [req_quest("b01_baguette")])
    quest("b06_trompe_oeil", "batisseurs", 6, "L'art du trompe-l'œil", "copycats:copycat_block",
          "Copycats+ et FramedBlocks permettent d'imiter n'importe quel bloc. Fabriquez un bloc copieur, une copie de tuyau et un cube encadré. L'illusion parfaite commence dès le premier bloc !",
          [
              obj_craft("copycats:copycat_block", "Fabriquer un bloc copieur"),
              obj_craft("copycats:copycat_fluid_pipe", "Fabriquer une copie de tuyau"),
              obj_craft("framedblocks:framed_cube", "Fabriquer un cube encadré"),
          ],
          [rew_xp(80)], [req_quest("b02_toits")])
    quest("b07_copie_meca", "batisseurs", 7, "Copier la mécanique", "copycats:copycat_cogwheel",
          "Copycats+ reproduit la mécanique Create dans toutes les formes. Fabriquez une copie de roue dentée, puis obtenez une copie de poutre et une copie d'arbre par découpe (stonecutting). La technique se fond dans le décor.",
          [
              obj_craft("copycats:copycat_cogwheel", "Fabriquer une copie de roue dentée"),
              obj_obtain("copycats:copycat_beam", "Obtenir une copie de poutre"),
              obj_obtain("copycats:copycat_shaft", "Obtenir une copie d'arbre"),
          ],
          [rew_xp(90)], [req_quest("b06_trompe_oeil")])
    quest("b08_toutes_formes", "batisseurs", 8, "Toutes les formes", "copycats:copycat_slab",
          "Dalles, escaliers, murs et portes : Copycats+ imite toutes les formes. Fabriquez une copie de dalle et une copie d'escalier, puis obtenez un mur et une porte par découpe (stonecutting). Les finitions n'auront plus aucune limite.",
          [
              obj_craft("copycats:copycat_slab", "Fabriquer une copie de dalle"),
              obj_craft("copycats:copycat_stairs", "Fabriquer une copie d'escalier"),
              obj_obtain("copycats:copycat_wall", "Obtenir une copie de mur"),
              obj_obtain("copycats:copycat_door", "Obtenir une copie de porte"),
          ],
          [rew_xp(100)], [req_quest("b06_trompe_oeil")])
    quest("b09_architecte", "batisseurs", 9, "L'architecte de l'Atelier", "constructionwand:infinity_wand",
          "La baguette infinie de Construction Wand est le rêve de tout bâtisseur. Fabriquez-la avec ses deux cœurs, Ange et Destruction. Votre atelier mérite bien deux diamants pour ce chef-d'œuvre d'ingénierie.",
          [
              obj_craft("constructionwand:infinity_wand", "Fabriquer la baguette infinie"),
              obj_craft("constructionwand:core_angel", "Fabriquer le cœur Ange"),
              obj_craft("constructionwand:core_destruction", "Fabriquer le cœur Destruction"),
          ],
          [rew_xp(200), rew_item("minecraft:diamond", 2)],
          req_quests("b05_baguettes_fer", "b08_toutes_formes"))

    # ---------------------------------------------------------------- Chapitre 13 : Explorateurs (9)
    quest("ex01_campements", "explorateurs", 1, "Campements oubliés", "crittersandcompanions:grappling_hook",
          "Critters & Companions, Explorify et Structory vous emmènent hors des sentiers battus. Fabriquez un grappin, puis visitez un campement et un camp abandonné. Les premiers repères d'une grande expédition sont posés.",
          [
              obj_craft("crittersandcompanions:grappling_hook", "Fabriquer un grappin"),
              obj_visit_structure("explorify:campsite", "Visiter un campement", "minecraft:campfire"),
              obj_visit_structure("structory:abandoned_camp", "Visiter un camp abandonné", "minecraft:charcoal"),
          ],
          [rew_xp(60)], [req_quest("n02_voilier")])
    quest("ex02_donjons", "explorateurs", 2, "Donjons oubliés", "minecraft:bone",
          "YUNG's Better Dungeons remanie les donjons classiques. Explorez un donjon squelette et un donjon zombie. Les ossements et la chair putride de la récompense ne sont qu'un début.",
          [
              obj_visit_structure("betterdungeons:skeleton_dungeon", "Visiter un donjon squelette", "minecraft:bone"),
              obj_visit_structure("betterdungeons:zombie_dungeon", "Visiter un donjon zombie", "minecraft:rotten_flesh"),
          ],
          [rew_xp(80)], [req_quest("ex01_campements")])
    quest("ex03_temples", "explorateurs", 3, "Temples de pierre et de jungle", "minecraft:sandstone",
          "YUNG's Better Desert Temples et Better Jungle Temples recèlent des architectures impressionnantes. Visitez un temple du désert et un temple de la jungle. Prenez le temps d'admirer chaque salle.",
          [
              obj_visit_structure("betterdeserttemples:desert_temple", "Visiter un temple du désert", "minecraft:sandstone"),
              obj_visit_structure("betterjungletemples:jungle_temple", "Visiter un temple de la jungle", "minecraft:mossy_cobblestone"),
          ],
          [rew_xp(80)], [req_quest("ex01_campements")])
    quest("ex04_manoirs", "explorateurs", 4, "Manoirs & mausolées", "minecraft:dark_oak_planks",
          "Structory et Explorify cachent des lieux chargés d'histoire. Visitez un vieux manoir et un mausolée. Leurs couloirs n'ont pas fini de livrer leurs secrets.",
          [
              obj_visit_structure("structory:old_manor", "Visiter un vieux manoir", "minecraft:dark_oak_planks"),
              obj_visit_structure("explorify:mausoleum", "Visiter un mausolée", "minecraft:stone_bricks"),
          ],
          [rew_xp(80)], [req_quest("ex01_campements")])
    quest("ex05_forteresses", "explorateurs", 5, "Forteresses & monastères", "minecraft:bell",
          "Mowzie's Mobs et Illager Invasion dressent des lieux hostiles. Visitez un monastère et un fort illageois. Préparez vos armes avant d'y croiser leurs occupants.",
          [
              obj_visit_structure("mowziesmobs:monastery", "Visiter un monastère", "minecraft:bell"),
              obj_visit_structure("illagerinvasion:illager_fort", "Visiter un fort illageois", "minecraft:crossbow"),
          ],
          [rew_xp(100)], [req_quest("ex02_donjons")])
    quest("ex06_incendium", "explorateurs", 6, "Les terres de feu (Incendium)", "minecraft:weeping_vines",
          "Incendium ajoute biomes et structures au Nether. Visitez la Vallée des pleurs et le Château interdit. La soif y descend plus vite : n'oubliez pas votre gourde militaire !",
          [
              obj_visit_biome("incendium:weeping_valley", "Visiter la Vallée des pleurs", "minecraft:weeping_vines"),
              obj_visit_structure("incendium:forbidden_castle", "Visiter le Château interdit", "minecraft:gilded_blackstone"),
          ],
          [rew_xp(100)], [req_quest("x02_nether")])
    quest("ex07_oceans", "explorateurs", 7, "Les océans oubliés", "minecraft:map",
          "Aquamirae et YUNG's Better Ocean Monuments peuplent les mers de dangers et de mystères. Visitez un avant-poste pirate et un monument océanique. Cette expédition préparera l'armurerie abyssale et les boss des glaces.",
          [
              obj_visit_structure("aquamirae:pirate_outpost", "Visiter un avant-poste pirate", "minecraft:map"),
              obj_visit_structure("betteroceanmonuments:ocean_monument", "Visiter un monument océanique", "minecraft:prismarine_shard"),
          ],
          [rew_xp(90)], [req_quest("n03_coggue")])
    quest("ex08_merveilles", "explorateurs", 8, "Merveilles naturelles", "minecraft:amethyst_shard",
          "Terralith et Biomes We've Gone embellissent le monde de biomes spectaculaires. Visitez la Forêt de pluie d'améthyste et le Bayou. Les paysages valent à eux seuls le détour.",
          [
              obj_visit_biome("terralith:amethyst_rainforest", "Visiter la Forêt de pluie d'améthyste", "minecraft:amethyst_shard"),
              obj_visit_biome("biomeswevegone:bayou", "Visiter le Bayou", "minecraft:mangrove_propagule"),
          ],
          [rew_xp(80)], [req_quest("ex01_campements")])
    quest("ex09_grand_tour", "explorateurs", 9, "Le tour de l'Atelier", "minecraft:ender_eye",
          "Vous avez parcouru les campements, donjons, temples, manoirs, forteresses, océans et merveilles du monde. Il reste les lieux les plus reculés : une épave de l'End et le Sanctuaire d'Incendium. Ce grand tour couronne vos explorations et vous prépare aux légendes.",
          [
              obj_visit_structure("explorify:end_shipwreck", "Visiter une épave de l'End", "minecraft:ender_eye"),
              obj_visit_structure("incendium:sanctum", "Visiter le Sanctuaire", "minecraft:blaze_powder"),
          ],
          [rew_xp(300), rew_item("minecraft:diamond", 4)],
          req_quests("ex01_campements", "ex02_donjons", "ex03_temples", "ex04_manoirs",
                      "ex05_forteresses", "ex06_incendium", "ex07_oceans", "ex08_merveilles",
                      "x05_end"))

    # ---------------------------------------------------------------- Chapitre 14 : Profondeurs (8)
    quest("pr01_equipement", "profondeurs", 1, "L'équipement du spéléologue", "spelunkery:depth_gauge",
          "Spelunkery ajoute de quoi mesurer la profondeur et survivre aux ravins. Fabriquez un profondimètre et un parachute. La descente dans les profondeurs peut commencer.",
          [
              obj_craft("spelunkery:depth_gauge", "Fabriquer un profondimètre"),
              obj_craft("spelunkery:parachute", "Fabriquer un parachute"),
          ],
          [rew_xp(50)], [req_quest("p05_four")])
    quest("pr02_burins", "profondeurs", 2, "Burins & aimant", "spelunkery:flint_hammer_and_chisel",
          "Le marteau-burin en silex casse les blocs mous, et la boussole magnétique repère la magnétite. Fabriquez ces deux outils Spelunkery. Ils guideront vos premiers pas sous terre.",
          [
              obj_craft("spelunkery:flint_hammer_and_chisel", "Fabriquer un marteau-burin en silex"),
              obj_craft("spelunkery:magnetic_compass", "Fabriquer une boussole magnétique"),
          ],
          [rew_xp(70)], [req_quest("pr01_equipement")])
    quest("pr03_aimant", "profondeurs", 3, "Aimant & foreuse compacte", "spelunkery:item_magnet",
          "Spelunkery facilite la récolte avec un aimant à objets et une foreuse à compression. Fabriquez les deux pour miner plus vite et plus proprement. Les minerais n'ont qu'à bien se tenir.",
          [
              obj_craft("spelunkery:item_magnet", "Fabriquer un aimant à objets"),
              obj_craft("spelunkery:compression_blast_miner", "Fabriquer une foreuse à compression"),
          ],
          [rew_xp(80)], [req_quest("pr02_burins")])
    quest("pr04_echo_fork", "profondeurs", 4, "Écho des profondeurs", "spelunkery:echo_fork",
          "La fourche à écho détecte les trésors enfouis, tandis que le marteau-burin en obsidienne vient à bout des blocs les plus durs. Fabriquez ces deux outils Spelunkery. Les grottes profondes livreront bientôt leurs secrets.",
          [
              obj_craft("spelunkery:echo_fork", "Fabriquer une fourche à écho"),
              obj_craft("spelunkery:obsidian_hammer_and_chisel", "Fabriquer un marteau-burin en obsidienne"),
          ],
          [rew_xp(90)], [req_quest("pr03_aimant")])
    quest("pr05_autre_cote", "profondeurs", 5, "L'Autre Côté", "minecraft:sculk",
          "Deeper and Darker ouvre l'Autre Côté, la dimension des profondeurs. Entrez-y pour la première fois, en prévoyant de quoi survivre au sculk. Un tout nouveau monde vous attend.",
          [obj_dim("deeperdarker:otherside", "Entrer dans l'Autre Côté", "minecraft:sculk")],
          [rew_xp(120)], [req_quest("pr04_echo_fork")])
    quest("pr06_temple_ancien", "profondeurs", 6, "Le temple ancien", "minecraft:sculk_catalyst",
          "Le temple ancien de Deeper and Darker renferme la carapace de Warden. Explorez-le et récupérez une carapace dans ses coffres. Elle sera essentielle à la suite de votre équipement.",
          [
              obj_visit_structure("deeperdarker:ancient_temple", "Explorer un temple ancien", "minecraft:sculk_catalyst"),
              obj_obtain("deeperdarker:warden_carapace", "Obtenir une carapace de Warden"),
          ],
          [rew_xp(100)], [req_quest("pr05_autre_cote")])
    quest("pr07_echos_renforces", "profondeurs", 7, "Échos renforcés", "deeperdarker:reinforced_echo_shard",
          "Avec la carapace de Warden, forgez un éclat d'écho renforcé et une boussole antique. Fabriquez ces deux objets Deeper and Darker. Vous maîtrisez désormais les échos du temple.",
          [
              obj_craft("deeperdarker:reinforced_echo_shard", "Fabriquer un éclat d'écho renforcé"),
              obj_craft("deeperdarker:ancient_compass", "Fabriquer la boussole antique"),
          ],
          [rew_xp(100)], [req_quest("pr06_temple_ancien")])
    quest("pr08_resonarium", "profondeurs", 8, "Maître de l'Autre Côté", "deeperdarker:resonarium_pickaxe",
          "Le résonarium provient des Sludges et se forge en équipement de haut niveau. Obtenez une pioche et un plastron en résonarium, puis visitez la Forêt des échos. Vous êtes désormais un maître de l'Autre Côté.",
          [
              obj_obtain("deeperdarker:resonarium_pickaxe", "Obtenir une pioche en résonarium"),
              obj_obtain("deeperdarker:resonarium_chestplate", "Obtenir un plastron en résonarium"),
              obj_visit_biome("deeperdarker:echoing_forest", "Visiter la Forêt des échos", "deeperdarker:echo_planks"),
          ],
          [rew_xp(200), rew_item("deeperdarker:reinforced_echo_shard", 2)],
          [req_quest("pr07_echos_renforces")])

    # ---------------------------------------------------------------- Chapitre 15 : Armurerie (9)
    quest("ar01_steampunk", "armurerie", 1, "Style steampunk", "immersive_armors:steampunk_helmet",
          "Immersive Armors et Create Deco s'associent pour une panoplie steampunk. Après le fer industriel, fabriquez un casque et un plastron steampunk. Or, redstone et pistons donnent le ton.",
          [
              obj_craft("immersive_armors:steampunk_helmet", "Fabriquer un casque steampunk"),
              obj_craft("immersive_armors:steampunk_chestplate", "Fabriquer un plastron steampunk"),
          ],
          [rew_xp(80)], [req_quest("cr08_fer_industriel")])
    quest("ar02_colosses", "armurerie", 2, "Guerrier & colosse", "immersive_armors:warrior_chestplate",
          "Immersive Armors propose des plastrons robustes pour les combats rapprochés. Fabriquez un plastron de guerrier et un plastron lourd. De quoi encaisser les coups des prochaines créatures.",
          [
              obj_craft("immersive_armors:warrior_chestplate", "Fabriquer un plastron de guerrier"),
              obj_craft("immersive_armors:heavy_chestplate", "Fabriquer un plastron lourd"),
          ],
          [rew_xp(90)], [req_quest("ar01_steampunk")])
    quest("ar03_arcanes", "armurerie", 3, "Robe & ossements", "immersive_armors:robe_chestplate",
          "Immersive Armors couvre aussi les mages et les nécromants. Fabriquez une robe de mage et un plastron en os. Votre style change, votre défense aussi.",
          [
              obj_craft("immersive_armors:robe_chestplate", "Fabriquer une robe de mage"),
              obj_craft("immersive_armors:bone_chestplate", "Fabriquer un plastron en os"),
          ],
          [rew_xp(90)], [req_quest("ar01_steampunk")])
    quest("ar04_acier", "armurerie", 4, "Acier & fer", "simplyswords:iron_longsword",
          "Simply Swords fournit de nombreuses lames artisanales. Fabriquez une épée longue en fer, une rapière en fer et une claymore en fer. Cette première panoplie prépare la chasse aux boss.",
          [
              obj_craft("simplyswords:iron_longsword", "Fabriquer une épée longue en fer"),
              obj_craft("simplyswords:iron_rapier", "Fabriquer une rapière en fer"),
              obj_craft("simplyswords:iron_claymore", "Fabriquer une claymore en fer"),
          ],
          [rew_xp(60)], [req_quest("p05_four")])
    quest("ar05_exotiques", "armurerie", 5, "Hallebarde & coutelas", "simplyswords:iron_halberd",
          "Simply Swords multiplie les armes exotiques en fer. Fabriquez une hallebarde, un glaive de guerre et un coutelas. Chaque style a sa technique.",
          [
              obj_craft("simplyswords:iron_halberd", "Fabriquer une hallebarde en fer"),
              obj_craft("simplyswords:iron_warglaive", "Fabriquer un glaive de guerre en fer"),
              obj_craft("simplyswords:iron_cutlass", "Fabriquer un coutelas en fer"),
          ],
          [rew_xp(70)], [req_quest("ar04_acier")])
    quest("ar06_diamant", "armurerie", 6, "L'arsenal de diamant", "simplyswords:diamond_claymore",
          "Passez à l'arsenal de diamant de Simply Swords. Fabriquez une claymore, un glaive et une épée longue en diamant. Vos lames sont prêtes pour des adversaires plus coriaces.",
          [
              obj_craft("simplyswords:diamond_claymore", "Fabriquer une claymore en diamant"),
              obj_craft("simplyswords:diamond_glaive", "Fabriquer un glaive en diamant"),
              obj_craft("simplyswords:diamond_longsword", "Fabriquer une épée longue en diamant"),
          ],
          [rew_xp(100)], req_quests("ar05_exotiques", "x01_diamants"))
    quest("ar07_abyssal", "armurerie", 7, "Trempe abyssale", "aquamirae:terrible_upgrade_smithing_template",
          "Aquamirae ajoute des modèles de forge abyssaux. Le modèle terrible s'obtient dans les bourses pirates ou les trésors ; le modèle abyssal se fabrique ensuite en grille avec quatre éclats de cimetière de navires et quatre améthystes abyssales. Préparez votre trempe avant d'affronter les boss des glaces.",
          [
              obj_obtain("aquamirae:terrible_upgrade_smithing_template", "Obtenir un modèle de forge terrible"),
              obj_craft("aquamirae:abyssal_upgrade_smithing_template", "Fabriquer un modèle de forge abyssal"),
          ],
          [rew_xp(140)], req_quests("ar06_diamant", "ex07_oceans"))
    quest("ar08_trempe_ultime", "armurerie", 8, "Trempe ultime", "simplyswords:netherite_claymore",
          "La forge (smithing) transforme vos armes et armures en équipements ultimes. Obtenez une claymore en Netherite Simply Swords, puis des plastrons Netherite-diamant et Netherite-émeraude Advanced Netherite. Les alliages du Nether prennent enfin toute leur valeur.",
          [
              obj_obtain("simplyswords:netherite_claymore", "Obtenir une claymore en Netherite"),
              obj_obtain("advancednetherite:netherite_diamond_chestplate", "Obtenir un plastron Netherite-diamant"),
              obj_obtain("advancednetherite:netherite_emerald_chestplate", "Obtenir un plastron Netherite-émeraude"),
          ],
          [rew_xp(150)], req_quests("ar06_diamant", "x07_netherite_avancee"))
    quest("ar09_arsenal", "armurerie", 9, "L'arsenal complet", "advancednetherite:netherite_iron_chestplate",
          "Il ne manque que deux plastrons pour compléter les quatre alliages Advanced Netherite. Obtenez les plastrons Netherite-fer et Netherite-or. Votre arsenal est désormais complet, prêt pour les plus grands défis.",
          [
              obj_obtain("advancednetherite:netherite_iron_chestplate", "Obtenir un plastron Netherite-fer"),
              obj_obtain("advancednetherite:netherite_gold_chestplate", "Obtenir un plastron Netherite-or"),
          ],
          [rew_xp(200), rew_item("minecraft:netherite_scrap", 2)],
          req_quests("ar08_trempe_ultime", "x08_netherite_fer_or"))

    # ---------------------------------------------------------------- Chapitre 16 : Boss & légendes (15)
    quest("bo01_wroughtnaut", "boss", 1, "Le Colosse de fer", "minecraft:iron_block",
          "Mowzie's Mobs garde ses plus grands guerriers dans des chambres oubliées. Affrontez le Ferrous Wroughtnaut, le colosse de fer, pour ouvrir la voie à toute la branche des boss. Préparez de bonnes armes avant d'entrer dans sa chambre.",
          [obj_kill("mowziesmobs:ferrous_wroughtnaut", "Vaincre le Ferrous Wroughtnaut", "minecraft:iron_block")],
          [rew_xp(150)], [req_quest("ar04_acier")])
    quest("bo02_frostmaw", "boss", 2, "Le Croc-de-Givre", "minecraft:blue_ice",
          "Frostmaw, le monstre des glaces de Mowzie's Mobs, ne laisse aucun répit. Poursuivez-le et triomphez de lui pour dompter le froid. La glace bleue récompense les plus courageux.",
          [obj_kill("mowziesmobs:frostmaw", "Vaincre Frostmaw", "minecraft:blue_ice")],
          [rew_xp(180)], [req_quest("bo01_wroughtnaut")])
    quest("bo03_umvuthi_naga", "boss", 3, "Le Naga et l'Oiseau-Soleil", "minecraft:feather",
          "Mowzie's Mobs place sur votre route deux gardiens redoutables : Umvuthi, l'Oiseau-Soleil, et le Naga. Affrontez-les pour prouver votre valeur. Leurs plumes et écailles valent leur pesant d'or.",
          [
              obj_kill("mowziesmobs:umvuthi", "Vaincre Umvuthi, l'Oiseau-Soleil", "minecraft:feather"),
              obj_kill("mowziesmobs:naga", "Vaincre le Naga", "minecraft:green_dye"),
          ],
          [rew_xp(200)], [req_quest("bo01_wroughtnaut")])
    quest("bo04_sir_pumpkinhead", "boss", 4, "Sir Pumpkinhead", "minecraft:carved_pumpkin",
          "Born in Chaos déchaîne ses terreurs, à commencer par Sir Pumpkinhead. Vaincre ce premier boss ouvre la chaîne des créatures de cauchemar. Gardez une citrouille sculptée en souvenir.",
          [obj_kill("born_in_chaos_v1:sir_pumpkinhead", "Vaincre Sir Pumpkinhead", "minecraft:carved_pumpkin")],
          [rew_xp(150)], [req_quest("bo01_wroughtnaut")])
    quest("bo05_chevalier_chaos", "boss", 5, "Le Chevalier du Chaos", "minecraft:iron_sword",
          "Le Fallen Chaos Knight est un chevalier corrompu de Born in Chaos. Affrontez-le pour poursuivre votre ascension parmi les terreurs. Son armure ne vous facilitera pas la tâche.",
          [obj_kill("born_in_chaos_v1:fallen_chaos_knight", "Vaincre le Fallen Chaos Knight", "minecraft:iron_sword")],
          [rew_xp(180)], [req_quest("bo04_sir_pumpkinhead")])
    quest("bo06_lifestealer", "boss", 6, "Le Dévoreur & le Traqueur", "minecraft:rotten_flesh",
          "Born in Chaos envoie deux créatures de cauchemar : le Lifestealer et le Nightmare Stalker. Vaincre les deux vous rapproche du Seigneur des Citrouilles. Restez sur vos gardes, même dans l'ombre.",
          [
              obj_kill("born_in_chaos_v1:lifestealer", "Vaincre le Lifestealer", "minecraft:rotten_flesh"),
              obj_kill("born_in_chaos_v1:nightmare_stalker", "Vaincre le Nightmare Stalker", "minecraft:black_dye"),
          ],
          [rew_xp(220)], [req_quest("bo05_chevalier_chaos")])
    quest("bo07_bonescaller_krampus", "boss", 7, "Le Grand Invocateur & Krampus", "minecraft:bone",
          "Born in Chaos mêle nécromancie et terreur hivernale. Affrontez le Supreme Bonescaller et Krampus. Ces deux adversaires complètent les épreuves qui précèdent le Lord Pumpkinhead.",
          [
              obj_kill("born_in_chaos_v1:supreme_bonescaller", "Vaincre le Supreme Bonescaller", "minecraft:bone"),
              obj_kill("born_in_chaos_v1:krampus", "Vaincre Krampus", "minecraft:snowball"),
          ],
          [rew_xp(220)], [req_quest("bo05_chevalier_chaos")])
    quest("bo08_lord_pumpkinhead", "boss", 8, "Le Seigneur des Citrouilles", "born_in_chaos_v1:lord_pumpkinheads_lamp",
          "Le Lord Pumpkinhead est l'apogée de Born in Chaos. Vos combats contre le Lifestealer, le Nightmare Stalker, le Supreme Bonescaller et Krampus vous ont préparé à l'affronter. Sa lampe récompense le vainqueur.",
          [obj_kill("born_in_chaos_v1:lord_pumpkinhead", "Vaincre le Lord Pumpkinhead", "born_in_chaos_v1:lord_pumpkinheads_lamp")],
          [rew_xp(300), rew_item("born_in_chaos_v1:lord_pumpkinheads_lamp", 1)],
          req_quests("bo06_lifestealer", "bo07_bonescaller_krampus"))
    quest("bo09_mutants", "boss", 9, "Les Mutants déchaînés", "minecraft:rotten_flesh",
          "Mutant Monsters lâche les quatre mutants classiques sur votre route. Vaincre le zombie, le creeper, le squelette et l'enderman mutants demande de la préparation. Chaque victoire vous rapproche du défi final.",
          [
              obj_kill("mutantmonsters:mutant_zombie", "Vaincre un zombie mutant", "minecraft:rotten_flesh"),
              obj_kill("mutantmonsters:mutant_creeper", "Vaincre un creeper mutant", "minecraft:gunpowder"),
              obj_kill("mutantmonsters:mutant_skeleton", "Vaincre un squelette mutant", "minecraft:bone"),
              obj_kill("mutantmonsters:mutant_enderman", "Vaincre un enderman mutant", "minecraft:ender_pearl"),
          ],
          [rew_xp(250)], [req_quest("bo01_wroughtnaut")])
    quest("bo10_trois_fleaux", "boss", 10, "Le Feu, la Glace et l'Illusion", "minecraft:blaze_powder",
          "Friends & Foes rassemble trois fléaux redoutables : le Wildfire du Nether, l'Iceologer des glaces et l'Illusioner. Affrontez-les chacun dans leur élément. Le Nether et la surface n'auront plus de secrets pour vous.",
          [
              obj_kill("friendsandfoes:wildfire", "Vaincre un Wildfire", "minecraft:blaze_powder"),
              obj_kill("friendsandfoes:iceologer", "Vaincre un Iceologer", "minecraft:packed_ice"),
              obj_kill("friendsandfoes:illusioner", "Vaincre un Illusioner", "minecraft:bow"),
          ],
          [rew_xp(250)], [req_quest("x02_nether")])
    quest("bo11_cornelia_maze", "boss", 11, "Les Reines des glaces", "minecraft:heart_of_the_sea",
          "Aquamirae cache deux boss dans le labyrinthe de glace : le Capitaine Cornelia et la Maze Mother. Affrontez-les pour dominer les mers glacées. Ces victoires préparent le combat contre le Briseur de Navires.",
          [
              obj_kill("aquamirae:captain_cornelia", "Vaincre le Capitaine Cornelia", "minecraft:heart_of_the_sea"),
              obj_kill("aquamirae:maze_mother", "Vaincre la Maze Mother", "minecraft:prismarine_shard"),
          ],
          [rew_xp(220)], [req_quest("ex07_oceans")])
    quest("bo12_shipbreaker", "boss", 12, "Le Briseur de Navires", "minecraft:iron_axe",
          "Le Shipbreaker est le boss final des mers glacées d'Aquamirae. Après Cornelia et la Maze Mother, il ne vous reste plus qu'à l'abattre. Les océans de l'Atelier seront enfin pacifiés.",
          [obj_kill("aquamirae:shipbreaker", "Vaincre le Shipbreaker", "minecraft:iron_axe")],
          [rew_xp(280)], [req_quest("bo11_cornelia_maze")])
    quest("bo13_echo_tyros", "boss", 13, "L'Écho de Tyros", "minecraft:fire_charge",
          "Iron's Spellbooks vous envoie affronter l'Écho de Tyros, Premier Porteur de Flamme, dans sa citadelle enflammée. Ayez déjà vaincu le Ferrous Wroughtnaut et forgé votre grimoire en fer. Ce combat ouvre la voie au Roi Mort.",
          [obj_kill("irons_spellbooks:fire_boss", "Vaincre l'Écho de Tyros, Premier Porteur de Flamme", "minecraft:fire_charge")],
          [rew_xp(260)], req_quests("bo01_wroughtnaut", "m08_grimoire_fer"))
    quest("bo14_dead_king", "boss", 14, "Le Roi Mort", "minecraft:wither_skeleton_skull",
          "Le Dead King règne sur la citadelle d'Iron's Spellbooks. Vainquez-le, puis assemblez son phylactère à partir de ses éclats et d'une lanterne des âmes. Quatre lingots arcaniques récompensent ce triomphe.",
          [
              obj_kill("irons_spellbooks:dead_king", "Vaincre le Dead King", "minecraft:wither_skeleton_skull"),
              obj_craft("irons_spellbooks:dead_king_phylactery", "Fabriquer le phylactère du Roi Mort"),
          ],
          [rew_xp(320), rew_item("irons_spellbooks:arcane_ingot", 4)],
          [req_quest("bo13_echo_tyros")])
    quest("bo15_legende", "boss", 15, "La Légende de l'Atelier", "minecraft:sculk",
          "Toutes les légendes du pack sont tombées : Lord Pumpkinhead, les quatre mutants, le Wildfire, l'Iceologer, l'Illusioner, le Shipbreaker et le Roi Mort. Il reste le Warden, gardien ultime des profondeurs. Vaincre le Warden scelle votre parcours et fait de vous une légende de l'Atelier.",
          [obj_kill("minecraft:warden", "Vaincre le Warden", "minecraft:sculk")],
          [rew_xp(1000), rew_item("minecraft:nether_star", 1)],
          req_quests("bo08_lord_pumpkinhead", "bo09_mutants", "bo10_trois_fleaux",
                      "bo12_shipbreaker", "bo14_dead_king"))


# ---------------------------------------------------------------------------
# Datapack ? atelier_minerais ? : taux d'apparition des minerais x3
# (Overworld + Nether, minerais vanilla et mods ; nouveaux chunks uniquement).
#
# On ne surcharge que les placed_feature : un modificateur `minecraft:count`
# de 3 est prefixe a la liste `placement` d'origine, ce qui rejoue toute la
# chaine de placement (in_square, height_range, biome, rarete...) trois fois.
# Les configured_feature (blocs, tailles, cibles) ne sont jamais modifies.
# ---------------------------------------------------------------------------
ORE_MULTIPLIER = 3

# Payloads d'origine effectifs du pack (feature + placement), copies des
# sources vanilla / Incendium / Terralith / Create / Iron's Spellbooks /
# Born in Chaos / Expanded Delight / Cultural Delights / Spelunkery.
ORE_PLACED_FEATURES: dict[str, dict] = {
    "minecraft:ore_coal_lower": {
        "feature": "minecraft:ore_coal_buried",
        "placement": [
            {
                "type": "minecraft:count",
                "count": 20
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:trapezoid",
                    "max_inclusive": {
                        "absolute": 192
                    },
                    "min_inclusive": {
                        "absolute": 0
                    }
                }
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "minecraft:ore_coal_upper": {
        "feature": "minecraft:ore_coal",
        "placement": [
            {
                "type": "minecraft:count",
                "count": 30
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:uniform",
                    "max_inclusive": {
                        "below_top": 0
                    },
                    "min_inclusive": {
                        "absolute": 136
                    }
                }
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "minecraft:ore_copper": {
        "feature": "minecraft:ore_copper_small",
        "placement": [
            {
                "type": "minecraft:count",
                "count": 16
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:trapezoid",
                    "max_inclusive": {
                        "absolute": 112
                    },
                    "min_inclusive": {
                        "absolute": -16
                    }
                }
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "minecraft:ore_copper_large": {
        "feature": "minecraft:ore_copper_large",
        "placement": [
            {
                "type": "minecraft:count",
                "count": 16
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:trapezoid",
                    "max_inclusive": {
                        "absolute": 112
                    },
                    "min_inclusive": {
                        "absolute": -16
                    }
                }
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "minecraft:ore_diamond": {
        "feature": "minecraft:ore_diamond_small",
        "placement": [
            {
                "type": "minecraft:count",
                "count": 7
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:trapezoid",
                    "max_inclusive": {
                        "above_bottom": 80
                    },
                    "min_inclusive": {
                        "above_bottom": -80
                    }
                }
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "minecraft:ore_diamond_buried": {
        "feature": "minecraft:ore_diamond_buried",
        "placement": [
            {
                "type": "minecraft:count",
                "count": 4
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:trapezoid",
                    "max_inclusive": {
                        "above_bottom": 80
                    },
                    "min_inclusive": {
                        "above_bottom": -80
                    }
                }
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "minecraft:ore_diamond_large": {
        "feature": "minecraft:ore_diamond_large",
        "placement": [
            {
                "type": "minecraft:rarity_filter",
                "chance": 9
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:trapezoid",
                    "max_inclusive": {
                        "above_bottom": 80
                    },
                    "min_inclusive": {
                        "above_bottom": -80
                    }
                }
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "minecraft:ore_diamond_medium": {
        "feature": "minecraft:ore_diamond_medium",
        "placement": [
            {
                "type": "minecraft:count",
                "count": 2
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:uniform",
                    "min_inclusive": {
                        "absolute": -64
                    },
                    "max_inclusive": {
                        "absolute": -4
                    }
                }
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "minecraft:ore_emerald": {
        "feature": "minecraft:ore_emerald",
        "placement": [
            {
                "type": "minecraft:count",
                "count": 100
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:trapezoid",
                    "max_inclusive": {
                        "absolute": 480
                    },
                    "min_inclusive": {
                        "absolute": -16
                    }
                }
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "minecraft:ore_gold": {
        "feature": "minecraft:ore_gold_buried",
        "placement": [
            {
                "type": "minecraft:count",
                "count": 4
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:trapezoid",
                    "max_inclusive": {
                        "absolute": 32
                    },
                    "min_inclusive": {
                        "absolute": -64
                    }
                }
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "minecraft:ore_gold_extra": {
        "feature": "minecraft:ore_gold",
        "placement": [
            {
                "type": "minecraft:count",
                "count": 50
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:uniform",
                    "max_inclusive": {
                        "absolute": 256
                    },
                    "min_inclusive": {
                        "absolute": 32
                    }
                }
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "minecraft:ore_gold_lower": {
        "feature": "minecraft:ore_gold_buried",
        "placement": [
            {
                "type": "minecraft:count",
                "count": {
                    "type": "minecraft:uniform",
                    "max_inclusive": 1,
                    "min_inclusive": 0
                }
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:uniform",
                    "max_inclusive": {
                        "absolute": -48
                    },
                    "min_inclusive": {
                        "absolute": -64
                    }
                }
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "minecraft:ore_iron_middle": {
        "feature": "minecraft:ore_iron",
        "placement": [
            {
                "type": "minecraft:count",
                "count": 10
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:trapezoid",
                    "max_inclusive": {
                        "absolute": 56
                    },
                    "min_inclusive": {
                        "absolute": -24
                    }
                }
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "minecraft:ore_iron_small": {
        "feature": "minecraft:ore_iron_small",
        "placement": [
            {
                "type": "minecraft:count",
                "count": 10
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:uniform",
                    "max_inclusive": {
                        "absolute": 72
                    },
                    "min_inclusive": {
                        "above_bottom": 0
                    }
                }
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "minecraft:ore_iron_upper": {
        "feature": "minecraft:ore_iron",
        "placement": [
            {
                "type": "minecraft:count",
                "count": 90
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:trapezoid",
                    "max_inclusive": {
                        "absolute": 384
                    },
                    "min_inclusive": {
                        "absolute": 80
                    }
                }
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "minecraft:ore_lapis": {
        "feature": "minecraft:ore_lapis",
        "placement": [
            {
                "type": "minecraft:count",
                "count": 2
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:trapezoid",
                    "max_inclusive": {
                        "absolute": 32
                    },
                    "min_inclusive": {
                        "absolute": -32
                    }
                }
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "minecraft:ore_lapis_buried": {
        "feature": "minecraft:ore_lapis_buried",
        "placement": [
            {
                "type": "minecraft:count",
                "count": 4
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:uniform",
                    "max_inclusive": {
                        "absolute": 64
                    },
                    "min_inclusive": {
                        "above_bottom": 0
                    }
                }
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "minecraft:ore_redstone": {
        "feature": "minecraft:ore_redstone",
        "placement": [
            {
                "type": "minecraft:count",
                "count": 4
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:uniform",
                    "max_inclusive": {
                        "absolute": 15
                    },
                    "min_inclusive": {
                        "above_bottom": 0
                    }
                }
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "minecraft:ore_redstone_lower": {
        "feature": "minecraft:ore_redstone",
        "placement": [
            {
                "type": "minecraft:count",
                "count": 8
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:trapezoid",
                    "max_inclusive": {
                        "above_bottom": 32
                    },
                    "min_inclusive": {
                        "above_bottom": -32
                    }
                }
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "minecraft:ore_gold_deltas": {
        "feature": "minecraft:ore_nether_gold",
        "placement": [
            {
                "type": "count",
                "count": 2
            },
            {
                "count": 20,
                "type": "minecraft:count"
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "height": {
                    "min_inclusive": {
                        "above_bottom": 10
                    },
                    "max_inclusive": {
                        "below_top": 10
                    },
                    "type": "minecraft:uniform"
                },
                "type": "minecraft:height_range"
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "minecraft:ore_gold_nether": {
        "feature": "minecraft:ore_nether_gold",
        "placement": [
            {
                "type": "count",
                "count": 2
            },
            {
                "count": 10,
                "type": "minecraft:count"
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "height": {
                    "min_inclusive": {
                        "above_bottom": 10
                    },
                    "max_inclusive": {
                        "below_top": 10
                    },
                    "type": "minecraft:uniform"
                },
                "type": "minecraft:height_range"
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "minecraft:ore_quartz_deltas": {
        "feature": "minecraft:ore_quartz",
        "placement": [
            {
                "type": "count",
                "count": 2
            },
            {
                "count": 32,
                "type": "minecraft:count"
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "height": {
                    "min_inclusive": {
                        "above_bottom": 10
                    },
                    "max_inclusive": {
                        "below_top": 10
                    },
                    "type": "minecraft:uniform"
                },
                "type": "minecraft:height_range"
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "minecraft:ore_quartz_nether": {
        "feature": "minecraft:ore_quartz",
        "placement": [
            {
                "type": "count",
                "count": 2
            },
            {
                "count": 16,
                "type": "minecraft:count"
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "height": {
                    "min_inclusive": {
                        "above_bottom": 10
                    },
                    "max_inclusive": {
                        "below_top": 10
                    },
                    "type": "minecraft:uniform"
                },
                "type": "minecraft:height_range"
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "minecraft:ore_ancient_debris_large": {
        "feature": "minecraft:ore_ancient_debris_large",
        "placement": [
            {
                "type": "minecraft:in_square"
            },
            {
                "height": {
                    "min_inclusive": {
                        "absolute": 8
                    },
                    "max_inclusive": {
                        "absolute": 24
                    },
                    "type": "minecraft:trapezoid"
                },
                "type": "minecraft:height_range"
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "minecraft:ore_debris_small": {
        "feature": "minecraft:ore_ancient_debris_small",
        "placement": [
            {
                "type": "count",
                "count": 2
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "height": {
                    "min_inclusive": {
                        "above_bottom": 8
                    },
                    "max_inclusive": {
                        "below_top": 8
                    },
                    "type": "minecraft:uniform"
                },
                "type": "minecraft:height_range"
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "terralith:cave/fungal/ore_coal_extra": {
        "feature": "minecraft:ore_coal",
        "placement": [
            {
                "type": "minecraft:count",
                "count": 50
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:uniform",
                    "max_inclusive": {
                        "absolute": 160
                    },
                    "min_inclusive": {
                        "absolute": -32
                    }
                }
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "create:zinc_ore": {
        "feature": "create:zinc_ore",
        "placement": [
            {
                "type": "minecraft:count",
                "count": 8
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:uniform",
                    "max_inclusive": {
                        "absolute": 70
                    },
                    "min_inclusive": {
                        "absolute": -63
                    }
                }
            },
            {
                "type": "create:config_filter"
            }
        ]
    },
    "irons_spellbooks:ore_mithril_placement": {
        "feature": "irons_spellbooks:ore_mithril_feature",
        "placement": [
            {
                "type": "minecraft:count",
                "count": 7
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:uniform",
                    "max_inclusive": {
                        "absolute": -38
                    },
                    "min_inclusive": {
                        "absolute": -63
                    }
                }
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "born_in_chaos_v1:infected_diamond_ore_feature": {
        "feature": "born_in_chaos_v1:infected_diamond_ore_feature",
        "placement": [
            {
                "type": "minecraft:count",
                "count": 1
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:trapezoid",
                    "min_inclusive": {
                        "absolute": 0
                    },
                    "max_inclusive": {
                        "absolute": 16
                    }
                }
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "born_in_chaos_v1:infected_deepslate_diamond_ore_feature": {
        "feature": "born_in_chaos_v1:infected_deepslate_diamond_ore_feature",
        "placement": [
            {
                "type": "minecraft:count",
                "count": 1
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:trapezoid",
                    "min_inclusive": {
                        "absolute": -128
                    },
                    "max_inclusive": {
                        "absolute": -8
                    }
                }
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "expandeddelight:salt_ore": {
        "feature": "expandeddelight:salt_ore",
        "placement": [
            {
                "type": "minecraft:count",
                "count": 6
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:uniform",
                    "max_inclusive": {
                        "absolute": 60
                    },
                    "min_inclusive": {
                        "absolute": -20
                    }
                }
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "culturaldelights:salt_placed": {
        "feature": "culturaldelights:salt",
        "placement": [
            {
                "type": "minecraft:count",
                "count": 16
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:trapezoid",
                    "max_inclusive": {
                        "below_top": 0
                    },
                    "min_inclusive": {
                        "above_bottom": 0
                    }
                }
            },
            {
                "type": "minecraft:biome"
            }
        ]
    },
    "spelunkery:diamond_ore_lava": {
        "feature": "spelunkery:diamond_ore_lava",
        "placement": [
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:noise_based_count",
                "noise_to_count_ratio": 5,
                "noise_factor": 50,
                "noise_offset": 0
            },
            {
                "type": "minecraft:noise_threshold_count",
                "noise_level": 1,
                "below_noise": 1,
                "above_noise": 1
            },
            {
                "type": "minecraft:count_on_every_layer",
                "count": {
                    "type": "minecraft:uniform",
                    "min_inclusive": 1,
                    "max_inclusive": 5
                }
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:uniform",
                    "min_inclusive": {
                        "above_bottom": -80
                    },
                    "max_inclusive": {
                        "above_bottom": 80
                    }
                }
            },
            {
                "type": "minecraft:block_predicate_filter",
                "predicate": {
                    "type": "minecraft:any_of",
                    "predicates": [
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                0,
                                -2,
                                0
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                0,
                                0,
                                -2
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                -2,
                                0,
                                0
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                0,
                                0,
                                2
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                2,
                                0,
                                0
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                0,
                                2,
                                0
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                -2,
                                -2,
                                0
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                -2,
                                0,
                                -2
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                0,
                                -2,
                                -2
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                2,
                                2,
                                0
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                2,
                                0,
                                2
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                0,
                                2,
                                2
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                -2,
                                -2,
                                -2
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                2,
                                -2,
                                0
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                2,
                                0,
                                -2
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                0,
                                2,
                                -2
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                -2,
                                2,
                                0
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                -2,
                                0,
                                2
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                0,
                                -2,
                                2
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                2,
                                2,
                                2
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                -2,
                                2,
                                2
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                2,
                                -2,
                                2
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                2,
                                2,
                                -2
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                2,
                                -2,
                                -2
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                -2,
                                2,
                                -2
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                -2,
                                -2,
                                2
                            ],
                            "fluids": [
                                "minecraft:lava"
                            ]
                        }
                    ]
                }
            }
        ]
    },
    "spelunkery:ore_aquifer": {
        "feature": "spelunkery:ore_aquifer",
        "placement": [
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:noise_based_count",
                "noise_to_count_ratio": 10,
                "noise_factor": 60,
                "noise_offset": 0
            },
            {
                "type": "minecraft:noise_threshold_count",
                "noise_level": 1,
                "below_noise": 1,
                "above_noise": 1
            },
            {
                "type": "minecraft:count_on_every_layer",
                "count": {
                    "type": "minecraft:uniform",
                    "min_inclusive": 1,
                    "max_inclusive": 5
                }
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:uniform",
                    "min_inclusive": {
                        "absolute": -55
                    },
                    "max_inclusive": {
                        "absolute": 56
                    }
                }
            },
            {
                "type": "minecraft:block_predicate_filter",
                "predicate": {
                    "type": "minecraft:any_of",
                    "predicates": [
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                0,
                                -1,
                                0
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                0,
                                0,
                                -1
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                -1,
                                0,
                                0
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                0,
                                0,
                                1
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                1,
                                0,
                                0
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                0,
                                1,
                                0
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                -1,
                                -1,
                                0
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                -1,
                                0,
                                -1
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                0,
                                -1,
                                -1
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                1,
                                1,
                                0
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                1,
                                0,
                                1
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                0,
                                1,
                                1
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                -1,
                                -1,
                                -1
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                1,
                                -1,
                                0
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                1,
                                0,
                                -1
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                0,
                                1,
                                -1
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                -1,
                                1,
                                0
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                -1,
                                0,
                                1
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                0,
                                -1,
                                1
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                1,
                                1,
                                1
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                -1,
                                1,
                                1
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                1,
                                -1,
                                1
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                1,
                                1,
                                -1
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                1,
                                -1,
                                -1
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                -1,
                                1,
                                -1
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        },
                        {
                            "type": "minecraft:matching_fluids",
                            "offset": [
                                -1,
                                -1,
                                1
                            ],
                            "fluids": [
                                "minecraft:water"
                            ]
                        }
                    ]
                }
            }
        ]
    },
    "spelunkery:large_coal_vein": {
        "feature": "spelunkery:large_coal_vein",
        "placement": [
            {
                "type": "minecraft:biome"
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:noise_based_count",
                "noise_to_count_ratio": 16,
                "noise_factor": 100,
                "noise_offset": -0.5
            },
            {
                "type": "minecraft:noise_based_count",
                "noise_to_count_ratio": 1,
                "noise_factor": 5
            },
            {
                "type": "minecraft:count_on_every_layer",
                "count": 1
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:uniform",
                    "min_inclusive": {
                        "above_bottom": 1
                    },
                    "max_inclusive": {
                        "absolute": -1
                    }
                }
            }
        ]
    },
    "spelunkery:large_emerald_vein": {
        "feature": "spelunkery:large_emerald_vein",
        "placement": [
            {
                "type": "minecraft:biome"
            },
            {
                "type": "minecraft:random_offset",
                "xz_spread": 7,
                "y_spread": 0
            },
            {
                "type": "minecraft:noise_based_count",
                "noise_to_count_ratio": 8,
                "noise_factor": 250,
                "noise_offset": -0.3
            },
            {
                "type": "minecraft:noise_based_count",
                "noise_to_count_ratio": 1,
                "noise_factor": 5
            },
            {
                "type": "minecraft:count_on_every_layer",
                "count": 4
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:uniform",
                    "min_inclusive": {
                        "absolute": 128
                    },
                    "max_inclusive": {
                        "absolute": 256
                    }
                }
            }
        ]
    },
    "spelunkery:large_gold_vein": {
        "feature": "spelunkery:large_gold_vein",
        "placement": [
            {
                "type": "minecraft:noise_based_count",
                "noise_to_count_ratio": 50,
                "noise_factor": 100,
                "noise_offset": -0.5
            },
            {
                "type": "minecraft:noise_based_count",
                "noise_to_count_ratio": 1,
                "noise_factor": 5
            },
            {
                "type": "minecraft:count_on_every_layer",
                "count": 1
            }
        ]
    },
    "spelunkery:large_lapis_vein": {
        "feature": "spelunkery:large_lapis_vein",
        "placement": [
            {
                "type": "minecraft:biome"
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:noise_based_count",
                "noise_to_count_ratio": 5,
                "noise_factor": 100,
                "noise_offset": -0.25
            },
            {
                "type": "minecraft:noise_based_count",
                "noise_to_count_ratio": 1,
                "noise_factor": 5
            },
            {
                "type": "minecraft:count_on_every_layer",
                "count": 2
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:uniform",
                    "min_inclusive": {
                        "absolute": 1
                    },
                    "max_inclusive": {
                        "absolute": 64
                    }
                }
            }
        ]
    },
    "spelunkery:rock_salt": {
        "feature": "spelunkery:rock_salt",
        "placement": [
            {
                "type": "minecraft:biome"
            },
            {
                "type": "minecraft:count",
                "count": {
                    "type": "minecraft:uniform",
                    "min_inclusive": 1,
                    "max_inclusive": 8
                }
            },
            {
                "type": "minecraft:noise_based_count",
                "noise_to_count_ratio": 2,
                "noise_factor": 55,
                "noise_offset": 0
            },
            {
                "type": "minecraft:in_square"
            },
            {
                "type": "minecraft:height_range",
                "height": {
                    "type": "minecraft:uniform",
                    "min_inclusive": {
                        "absolute": 30
                    },
                    "max_inclusive": {
                        "absolute": 100
                    }
                }
            },
            {
                "type": "minecraft:environment_scan",
                "direction_of_search": "up",
                "max_steps": 12,
                "target_condition": {
                    "type": "minecraft:has_sturdy_face",
                    "direction": "down"
                },
                "allowed_search_condition": {
                    "type": "minecraft:matching_blocks",
                    "blocks": "minecraft:air"
                }
            },
            {
                "type": "minecraft:random_offset",
                "xz_spread": 0,
                "y_spread": -1
            }
        ]
    }
}


def build_ore_datapack() -> None:
    base = "config/paxi/datapacks/atelier_minerais"
    write_json(f"{base}/pack.mcmeta", {
        "pack": {
            "pack_format": 48,
            "description": "Atelier des Saisons ? minerais ?3 (Overworld & Nether)",
        }
    })
    for fid, body in ORE_PLACED_FEATURES.items():
        namespace, path = fid.split(":", 1)
        override = {
            "feature": body["feature"],
            "placement": [{"type": "minecraft:count", "count": ORE_MULTIPLIER}] + body["placement"],
        }
        write_json(f"{base}/data/{namespace}/worldgen/placed_feature/{path}.json", override)


def main() -> None:
    # Nettoie uniquement ce que ce script génère (pas les shaderpacks / Fresh Animations)
    for rel in ["config/paxi/datapacks/atelier_compat", "config/paxi/datapacks/atelier_minerais", "config/paxi/datapacks/atelier_recettes", "config/paxi/datapacks/atelier_integrations", "config/paxi/datapacks/atelier_tresors",
                "config/paxi/resourcepacks/AtelierFrancais",
                "config/sereneseasons", "config/thirst", "config/questlog", "config/ftbquests",
                "config/paxi/datapacks/atelier_chroniques", "config/particlerain", "defaultoptions"]:
        p = OV / rel
        if p.exists():
            shutil.rmtree(p)
    build_compat_datapack()
    build_recipe_repairs()
    build_chest_loot()
    build_integration_patches()
    build_ore_datapack()
    build_french_pack()
    build_animation_patches()
    build_configs()
    build_questlog()
    # Questlog definitions are used as migration input only; the shipped pack
    # exposes a single quest system, FTB Quests.
    from build_ftb_quests import build as build_ftb_quests
    build_ftb_quests()
    shutil.rmtree(OV / "config/questlog")
    files = sorted(str(p.relative_to(OV)).replace("\\", "/") for p in OV.rglob("*") if p.is_file())
    print(f"Overrides générés: {len(files)} fichiers")
    for f in files:
        print(" -", f)


if __name__ == "__main__":
    main()
