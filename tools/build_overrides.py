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
    """Génère « Le Parcours de l'Atelier » : 8 chapitres et 50 quêtes en français."""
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

    def req_quest(qid: str) -> dict:
        return {"type": "questlog:quest_complete", "quest": f"questlog:{qid}"}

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


def main() -> None:
    # Nettoie uniquement ce que ce script génère (pas les shaderpacks / Fresh Animations)
    for rel in ["config/paxi/datapacks/atelier_compat", "config/paxi/resourcepacks/AtelierFrancais",
                "config/sereneseasons", "config/thirst", "config/questlog", "config/particlerain", "defaultoptions"]:
        p = OV / rel
        if p.exists():
            shutil.rmtree(p)
    build_compat_datapack()
    build_french_pack()
    build_configs()
    build_questlog()
    files = sorted(str(p.relative_to(OV)).replace("\\", "/") for p in OV.rglob("*") if p.is_file())
    print(f"Overrides générés: {len(files)} fichiers")
    for f in files:
        print(" -", f)


if __name__ == "__main__":
    main()
