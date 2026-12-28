#!/usr/bin/env python3
"""Convert the v1.7 Questlog definitions into an experimental FTB quest book.

Run against a copy of the old quest definitions; no player data is changed.
The emitted files require validation in an actual FTB Quests instance.
"""
from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / 'pack_overrides/config/questlog'
OUT = ROOT / 'pack_overrides/config/ftbquests/quests'
DATA = ROOT / 'pack_overrides/config/paxi/datapacks/atelier_chroniques'

CHAPTERS = {
    'main': '§eDépart', 'eau_pure': '§bEau', 'cuisine': '§6Cuisine',
    'ferme_saisons': '§aFerme', 'compagnons': '§dCompagnons',
    'armurerie': '§7Armurerie', 'create': '§6Create', 'navigation': '§bNavigation',
    'metiers': '§eMétiers', 'batisseurs': '§aConstruction', 'quotidien': '§dDécoration',
    'magie': '§5Magie', 'explorateurs': '§aExploration', 'profondeurs': '§3Profondeurs',
    'au_dela': '§5Dimensions', 'boss': '§cBoss',
    'ashlord': '§4Ashlord', 'kraken': '§3Nerakyss', 'sirok': '§6Sirok',
    'skor': '§bSkor', 'helvar': '§5Helvar', 'rangement': '§bRangement',
}
GROUPS = {
    'foyer': ('§aFoyer', ('eau_pure', 'ferme_saisons', 'cuisine', 'compagnons')),
    'atelier': ('§6Atelier', ('metiers', 'create', 'rangement', 'batisseurs', 'quotidien')),
    'voyage': ('§bAventure', ('explorateurs', 'navigation', 'profondeurs', 'au_dela')),
    'epreuves': ('§cÉpreuves', ('armurerie', 'magie', 'boss', 'ashlord', 'kraken', 'sirok', 'skor', 'helvar')),
}
BOSS_CHAPTERS = ('ashlord', 'kraken', 'sirok', 'skor', 'helvar')
BOSS_ICONS = {
    'ashlord': 'block_factorys_bosses:dragon_bone',
    'kraken': 'block_factorys_bosses:kraken_tooth',
    'sirok': 'block_factorys_bosses:sandworm_gauntlet',
    'skor': 'block_factorys_bosses:ice_gauntlet',
    'helvar': 'block_factorys_bosses:knight_sword',
}
BOSS_KILL_QUESTS = ('co01_ashlord', 'co02_nerakyss', 'co03_sirok', 'co04_skor', 'co05_helvar')
SHORT_TITLES = {
    'p01_bienvenue': 'Bienvenue', 'p02_bois': 'Bois', 'p03_etabli': 'Établi',
    'p04_abri': 'Abri', 'p05_four': 'Four', 'p06_sac': 'Sac à dos', 'p07_waystone': 'Pierre de retour',
    'e02_bol_argile': 'Bol en argile', 'e04_gourde': 'Gourde', 'e05_gourde_militaire': 'Gourde militaire',
    'e06_filtre_sable': 'Filtre à sable', 'e07_source': 'Arrosage', 'c06_cafe_matin': 'Café et pancakes',
    'c09_boulangerie': 'Boulangerie', 'f05_capteur': 'Capteur de saison', 'f06_bucheron': 'Bûcheron',
    'f07_verger': 'Verger', 'a04_chat': 'Chat', 'a06_oiseaux': 'Basse-cour',
    'a10_chasseur_primitif': 'Chasse', 'a11_menagerie': 'Ménagerie',
    'cr10_aeronautique': 'Aéronautique', 'cr12_offroad': 'Tout-terrain', 'cr13_railways': 'Signalisation',
    'm02_grimoire': 'Grimoire', 'm11_mithril_boussole': 'Boussole de mithril',
    'x02_nether': 'Nether', 'x03_cuisine_nether': 'Cuisine du Nether', 'x05_end': 'End',
    'n02_voilier': 'Voilier', 'n06_terminal': 'Terminal', 'n07_enchants': 'Enchantements',
    'n09_boussoles': 'Boussoles', 'n11_altimetre': 'Altimètre',
    'q01_hamac': 'Hamac', 'q03_mobilier': 'Mobilier', 'q06_couture': 'Couture',
    'q08_decoration': 'Décoration', 'q10_foyer': 'Foyer',
    't02_tisserand': 'Tisserand', 't05_herboriste': 'Herboriste', 't06_alchimiste': 'Alchimiste',
    't08_oceanographe': 'Océanographe', 't09_cuisinier': 'Cuisinier', 't12_village_artisans': 'Village des artisans',
    'b01_baguette': 'Baguette', 'b06_trompe_oeil': 'Trompe-l’œil', 'b09_architecte': 'Architecte',
    'ex03_temples': 'Temples', 'ex05_forteresses': 'Forteresses', 'ex06_incendium': 'Incendium',
    'ex08_merveilles': 'Merveilles', 'pr01_equipement': 'Spéléologie', 'pr03_aimant': 'Aimant et foreuse',
    'pr08_resonarium': 'Resonarium', 'ar05_exotiques': 'Armes exotiques',
    'bo03_umvuthi_naga': 'Naga et Umvuthi', 'bo05_chevalier_chaos': 'Chevalier du Chaos',
    'bo06_lifestealer': 'Dévoreur et Traqueur', 'bo07_bonescaller_krampus': 'Invocateur et Krampus',
    'bo08_lord_pumpkinhead': 'Roi des citrouilles', 'bo09_mutants': 'Mutants',
    'bo10_trois_fleaux': 'Trois Fléaux', 'bo11_cornelia_maze': 'Reines des glaces',
    'bo12_shipbreaker': 'Briseur de navires', 'bo15_legende': 'Légende',
    'bo16_ender_dragon': 'Dragon final', 'ar00_premiere_lame': 'Première lame',
    'co01_ashlord_prep': 'Arc et pommes', 'co01_ashlord_tour': 'Tour du Dragon',
    'co01_ashlord': 'Dragon infernal',
    'co02_nerakyss_prep': 'Corde et pains', 'co02_nerakyss_epave': 'Épave du Kraken',
    'co02_nerakyss_equipage': 'Équipage pirate', 'co02_nerakyss': 'Kraken',
    'co03_sirok_prep': 'Bouclier et gourde', 'co03_sirok_nid': 'Nid du Ver',
    'co03_sirok': 'Ver des sables',
    'co04_skor_prep': 'Tenue du froid', 'co04_skor_repaire': 'Repaire du Yéti',
    'co04_skor': 'Yéti',
    'co05_helvar_prep': 'Lame pour le Nether', 'co05_helvar_arene': 'Arène des enfers',
    'co05_helvar_cle': 'Clé de l’Arène', 'co05_helvar': 'Chevalier des enfers',
    'co06_unbound': 'Unbound',
    'h01_printemps': 'Printemps', 'h02_ete': 'Été', 'h03_automne': 'Automne', 'h04_hiver': 'Hiver',
}
SEASONS = {
 'main': 'Printemps', 'eau_pure': 'Printemps', 'cuisine': 'Printemps',
 'ferme_saisons': 'Printemps', 'compagnons': 'Printemps',
 'armurerie': 'Forge', 'create': 'Été', 'navigation': 'Été',
 'metiers': 'Été', 'batisseurs': 'Été', 'quotidien': 'Été',
 'magie': 'Automne', 'explorateurs': 'Automne', 'profondeurs': 'Automne',
 'au_dela': 'Automne', 'boss': 'Légendes',
 'ashlord': 'Légendes', 'kraken': 'Légendes', 'sirok': 'Légendes', 'skor': 'Légendes', 'helvar': 'Légendes',
}
ANIMALS = {('entity_tame','minecraft:wolf'):'loup', ('entity_tame','minecraft:cat'):'chat',
           ('entity_breed','minecraft:cow'):'vache', ('entity_breed','minecraft:chicken'):'poule'}
LORE = {
 'main':'Le journal du dernier Maître guide les pas de l’héritier de l’Atelier.',
 'eau_pure':'Les sources nourrissent le premier foyer du Cœur des Saisons.',
 'cuisine':'Un foyer se reconnaît aux repas partagés autour de sa table.',
 'ferme_saisons':'Les récoltes rendent au monde le rythme des saisons.',
 'compagnons':'Les compagnons de l’Atelier gardent vivante la mémoire du foyer.',
 'armurerie':'Chaque lame forgée prépare l’héritier aux gardiens des sceaux.',
 'create':'Les rouages réveillent les anciennes machines du Maître.',
 'navigation':'Les routes maritimes relient l’Atelier aux sceaux oubliés.',
 'metiers':'Les métiers transmettent le savoir des anciens artisans.',
 'batisseurs':'Les bâtisseurs réparent les chemins entre les foyers.',
 'quotidien':'Une maison accueillante protège les souvenirs de l’Atelier.',
 'magie':'Le souffle arcanique révèle les traces laissées par les anciens.',
 'explorateurs':'Au-delà des chemins connus reposent les fragments du passé.',
 'profondeurs':'Sous la pierre, les échos du Cœur guident les explorateurs.',
 'au_dela':'Le Voile sépare l’Atelier des royaumes où dorment les sceaux.',
 'boss':'Les Légendes protègent les sceaux dispersés du Cœur.',
 'ashlord':"Premier Colosse de Bosses’Rise, Ashlord règne sur la Tour du Dragon.",
 'kraken':"Nerakyss hante les épaves des océans profonds, gardé par son équipage pirate.",
 'sirok':"Sirok, le Ver des sables, attend dans son nid au cœur du désert.",
 'skor':"Skor, le Yéti, veille dans son repaire des plaines enneigées avec ses squelettes gelés.",
 'helvar':"Helvar scelle l’Arène des enfers derrière une porte qui exige sa clé.",
}
FRENCH = {
 'item.ftbquests.book':'Livre de quêtes', 'item.ftbquests.book.tooltip':'Clic droit pour ouvrir les quêtes',
 'key.ftbquests.quests':'Ouvrir les quêtes', 'ftbquests.progress':'Progression',
 'ftbquests.chapter.completed':'Chapitre terminé !', 'ftbquests.quest.completed':'Quête terminée !',
 'ftbquests.quest.dependencies':'Prérequis', 'ftbquests.quest.description':'Description',
 'ftbquests.quest.locked':'Verrouillée : prérequis non terminés',
 'ftbquests.quest.locked.excluded':'Verrouillée par une autre quête',
 'ftbquests.quest.locked.cooldown':'Disponible à nouveau dans %s',
 'ftbquests.quest.dependency_requirement.all_completed':'Tous terminés',
 'ftbquests.quest.dependency_requirement.one_completed':'Un terminé',
 'ftbquests.gui.no_tasks':'Aucun objectif', 'ftbquests.gui.no_rewards':'Aucune récompense',
 'ftbquests.gui.requires':'Nécessite', 'ftbquests.gui.required_by':'Nécessaire pour',
 'ftbquests.gui.collect_rewards':'Cliquer pour récupérer les récompenses !',
 'ftbquests.gui.reward_selector':'Choisir les récompenses',
 'ftbquests.gui.all_rewards_claimed':'Toutes les récompenses ont été récupérées',
 'ftbquests.gui.pin':'Épingler', 'ftbquests.gui.unpin':'Désépingler',
 'ftbquests.gui.preferences':'Préférences du joueur',
 'ftbquests.task.completed':'Objectif terminé !',
 'ftbquests.task.click_to_submit':'Cliquer pour valider',
 'ftbquests.task.click_to_submit_all':'Cliquer pour tout valider',
 'ftbquests.task.auto_detected':'Les objets sont détectés automatiquement',
 'ftbquests.file.completed':'Tous les chapitres sont terminés !',
}

def uid(kind: str, name: str) -> str:
    digest = hashlib.sha256(('atelier-chroniques-v1:' + kind + ':' + name).encode()).hexdigest()[:16]
    return f'{int(digest, 16) & 0x7FFFFFFFFFFFFFFF:016X}'

def save(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf8')

def objectives(qid: str, entries: list[dict]) -> list[dict]:
    tasks = []
    for i, o in enumerate(entries):
        typ = o['type'].split(':', 1)[-1]
        t = {'id': uid('task', f'{qid}:{i}')}
        amount = o.get('required_amount', 1)
        ships = {'n03_coggue': 'smallships:cog', 'n04_drakkar': 'smallships:drakkar'}
        if qid in ships and typ == 'item_craft':
            # The dockyard creates a ship entity directly; it does not craft an item.
            t.update(type='observation', observation_type='entity_type', to_observe=ships[qid], timer=20)
        elif typ in ('item_craft', 'item_obtain'):
            item = {'#c:fruits':'minecraft:apple',
                    'mynethersdelight:blackstone_cooking_pot':'farmersdelight:cooking_pot'}.get(o['item'], o['item'])
            t.update(type='item', item=item, count=amount, consume_items=False)
            # Smithing and Create item application do not use the crafting grid.
            special = {'create_enchantment_industry:blaze_enchanter', 'create:railway_casing'}
            if typ == 'item_craft' and item not in special:
                t['only_from_crafting'] = True
        elif typ == 'entity_kill': t.update(type='kill', entity=o['entity'], value=amount)
        elif typ in ('visit_structure', 'visit_biome', 'visit_dimension'):
            field = typ.removeprefix('visit_'); t.update(type=field, **{field:o[field]})
        elif typ == 'stat': t.update(type='stat', stat=o['stat'], value=amount)
        elif typ == 'read': t.update(type='checkmark')
        elif typ in ('entity_tame','entity_breed'):
            animal = ANIMALS[(typ,o['entity'])]
            t.update(type='advancement', advancement='atelier_chroniques:'+animal)
        else: raise ValueError(f'Unsupported objective {qid}: {typ}')
        t['title'] = ('Observer le navire construit' if qid in ships and typ == 'item_craft'
                      else o.get('display', {}).get('name', ''))
        tasks.append(t)
    return tasks

def rewards(qid: str, entries: list[dict]) -> list[dict]:
    result=[]
    for i,r in enumerate(entries):
        typ=r['type'].split(':',1)[-1]
        d={'id':uid('reward',f'{qid}:{i}')}
        if typ=='experience': d.update(type='xp',xp=r['experience'])
        elif typ=='item':
            item=r['item']; item=item if isinstance(item,str) else item['item']
            if item == 'irons_spellbooks:casters_tea': item='minecraft:experience_bottle'
            d.update(type='item', item=item, count=r.get('count',r.get('amount',1)))
        else: raise ValueError(f'Unsupported reward {qid}: {r}')
        result.append(d)
    return result

def setdeps(qs: dict, q: str, *deps: str) -> None:
    qs[q]['requirements']=[{'type':'questlog:quest_complete','quest':'questlog:'+d} for d in deps]

def newquest(qs, key, chapter, title, desc, icon, objs, reward, deps):
    qs[key]={'chapter':'questlog:'+chapter,'title':title,'description':desc,'icon':{'item':icon},
             'sort_order':100+len(qs), 'objectives':objs, 'rewards':reward}
    setdeps(qs,key,*deps)

def layout_chapter(chapter: str, items: list, graph: dict) -> dict:
    """Lay out each chapter cleanly left-to-right without overlap or extreme aspect ratios."""
    keys = {key for key, _ in items}
    rank = {key: (q['sort_order'], key) for key, q in items}
    depth = {}
    def level(key):
        if key not in depth:
            parents = [p for p in graph[key] if p in keys]
            depth[key] = 1 + max((level(p) for p in parents), default=-1)
            if chapter == 'main' and key.startswith('h0'):
                depth[key] = max(depth[key], 6 + int(key[1]))
        return depth[key]
    for key in keys: level(key)
    layers = defaultdict(list)
    for key in keys: layers[depth[key]].append(key)
    max_per_col = 5
    dx = 2.0 if len(layers) >= 8 and max(len(v) for v in layers.values()) == 1 else 2.4
    dy = 1.85
    positions = {}
    x_cursor = 0.0
    for col in sorted(layers):
        def order(key):
            parents = [positions[p][1] for p in graph[key] if p in positions]
            return (sum(parents) / len(parents) if parents else 0, rank[key])
        layer = sorted(layers[col], key=order)
        if len(layer) > max_per_col:
            # Split very tall columns into two balanced side-by-side sub-columns.
            half = (len(layer) + 1) // 2
            subcols = [layer[:half], layer[half:]]
        else:
            subcols = [layer]
        for sub in subcols:
            for row, key in enumerate(sub):
                positions[key] = (float(x_cursor), float((row - (len(sub) - 1) / 2) * dy))
            x_cursor += dx
    return positions

def quest_shape(chapter: str, key: str) -> tuple[str, float]:
    if key.startswith('h0'): return 'hexagon', 1.3
    if chapter == 'boss' or chapter in BOSS_CHAPTERS: return 'diamond', 1.15
    if chapter == 'compagnons': return 'heart', 1.0
    if chapter == 'create': return 'gear', 1.0
    if chapter == 'armurerie': return 'square', 1.0
    return 'circle', 1.0

def build():
    qs={p.stem:json.loads(p.read_text(encoding='utf8')) for p in (SOURCE/'quests').glob('*.json')}
    chapters={p.stem:json.loads(p.read_text(encoding='utf8')) for p in (SOURCE/'chapters').glob('*.json')}
    assert len(qs)==163 and set(chapters)==set(CHAPTERS) - {'rangement',*BOSS_CHAPTERS}
    craft=lambda item:{'type':'questlog:item_craft','item':item,'required_amount':1}
    kill=lambda entity:{'type':'questlog:entity_kill','entity':entity,'required_amount':1}
    xp=lambda n:{'type':'questlog:experience','experience':n}
    bcraft=lambda item,name,amount=1:{'type':'questlog:item_craft','item':item,'required_amount':amount,'display':{'name':name}}
    bobtain=lambda item,name,amount=1:{'type':'questlog:item_obtain','item':item,'required_amount':amount,'display':{'name':name}}
    bkill=lambda entity,name,amount=1:{'type':'questlog:entity_kill','entity':entity,'required_amount':amount,'display':{'name':name}}
    bstructure=lambda structure,name:{'type':'questlog:visit_structure','structure':structure,'required_amount':1,'display':{'name':name}}
    newquest(qs,'ar00_premiere_lame','armurerie','La Première Lame',
             'Le premier foyer réclame des outils simples. Fabrique une épée et une hache de pierre pour défendre ton atelier.',
             'minecraft:stone_sword',[craft('minecraft:stone_sword'),craft('minecraft:stone_axe')],[xp(25)],['p03_etabli'])
    newquest(qs,'bo16_ender_dragon','boss','Le Dragon de l’Éclipse',
             'Épreuve majeure de l’Atelier. Termine l’Automne, complète ton arsenal et vaincs le Wither avant d’affronter le Dragon de l’End. Les Colosses de Bosses’Rise restent l’ultime défi.',
             'minecraft:dragon_head',[kill('minecraft:ender_dragon')],[xp(1200)],['x05_end','h03_automne','ar09_arsenal','bo17_wither'])
    newquest(qs,'bo17_wither','boss','Le Fléau',
             'Le Wither menace le dernier foyer. Invoque-le et vaincs-le pour ouvrir la route du Cœur.',
             'minecraft:wither_skeleton_skull',[kill('minecraft:wither')],[xp(500)],['bo14_dead_king','ar08_trempe_ultime'])
    # Chapitre Ashlord — préparation, Tour du Dragon, victoire.
    newquest(qs,'co01_ashlord_prep','ashlord','Chasse au dragon',
             'Ashlord crache le feu et domine la tour de haut. Fabrique un arc et deux pommes dorées avant de partir en expédition.',
             'minecraft:bow',[bcraft('minecraft:bow','Fabriquer un arc'),bcraft('minecraft:golden_apple','Fabriquer deux pommes dorées',2)],[xp(150)],['bo15_legende'])
    newquest(qs,'co01_ashlord_tour','ashlord','La Tour du Dragon',
             'Utilise la Boussole d’explorateur et cherche « block_factorys_bosses:dragon_tower » (plaines, jungles, marais, savanes, collines venteuses). Gravis ses étages gardés : le spawner d’Ashlord trône au sommet.',
             'explorerscompass:explorerscompass',[bstructure('block_factorys_bosses:dragon_tower','Repérer la Tour du Dragon')],[xp(200)],['co01_ashlord_prep'])
    newquest(qs,'co01_ashlord','ashlord','Ashlord, le Dragon infernal',
             'Ashlord s’éveille dès que tu approches du spawner, au sommet de la Tour du Dragon. Terrasse le Dragon infernal de Bosses’Rise pour briser le premier sceau.',
             'block_factorys_bosses:dragon_bone',[bkill('block_factorys_bosses:infernal_dragon','Vaincre Ashlord')],[xp(800)],['co01_ashlord_tour'])
    # Chapitre Nerakyss — préparation, épave, équipage pirate, victoire.
    newquest(qs,'co02_nerakyss_prep','kraken','Armer l’abordage',
             'Nerakyss ne surgit qu’une fois l’équipage pirate anéanti. Fabrique un rouleau de corde pour l’abordage et cinq pains pour tenir le siège.',
             'block_factorys_bosses:rope_roll',[bcraft('block_factorys_bosses:rope_roll','Fabriquer un rouleau de corde'),bcraft('minecraft:bread','Fabriquer cinq pains',5)],[xp(150)],['bo15_legende'])
    newquest(qs,'co02_nerakyss_epave','kraken','L’Épave du Kraken',
             'Utilise la Boussole d’explorateur et cherche « block_factorys_bosses:kraken_ship » (océans profonds, froids, tièdes ou tempérés). À moins de 32 blocs du spawner, l’équipage pirate monte à l’abordage.',
             'explorerscompass:explorerscompass',[bstructure('block_factorys_bosses:kraken_ship','Trouver l’épave du Kraken')],[xp(200)],['co02_nerakyss_prep'])
    newquest(qs,'co02_nerakyss_equipage','kraken','Déloger l’équipage',
             'Un capitaine, un fou et un arbalétrier gardent l’épave. Élimine l’équipage pirate : quand il tombe, l’orage éclate et Nerakyss jaillit près de l’épave.',
             'block_factorys_bosses:pirate_saber',[bkill('block_factorys_bosses:pirate_captain','Vaincre le capitaine pirate'),bkill('block_factorys_bosses:pirate_rook','Vaincre le pirate fou'),bkill('block_factorys_bosses:crossbow_pirate','Vaincre le pirate arbalétrier')],[xp(250)],['co02_nerakyss_epave'])
    newquest(qs,'co02_nerakyss','kraken','Nerakyss, le Kraken',
             'L’équipage tombé, l’orage éclate et Nerakyss jaillit près de l’épave. Abats le Kraken de Bosses’Rise pour libérer les mers et briser le deuxième sceau.',
             'block_factorys_bosses:kraken_tooth',[bkill('block_factorys_bosses:kraken','Vaincre Nerakyss')],[xp(800)],['co02_nerakyss_equipage'])
    # Chapitre Sirok — préparation, nid, victoire.
    newquest(qs,'co03_sirok_prep','sirok','Braver le désert',
             'Le désert brûle et Sirok frappe sous le sable. Fabrique un bouclier et emporte une gourde en cuir pour tenir dans la chaleur.',
             'minecraft:shield',[bcraft('minecraft:shield','Fabriquer un bouclier'),bobtain('thirstcanteen:leather_canteen','Avoir une gourde en cuir')],[xp(150)],['bo15_legende'])
    newquest(qs,'co03_sirok_nid','sirok','Le Nid du Ver des sables',
             'Utilise la Boussole d’explorateur et cherche « block_factorys_bosses:sandworm_nest » au cœur du désert. Repère le terrier : le Ver des sables y attend, prêt à jaillir.',
             'explorerscompass:explorerscompass',[bstructure('block_factorys_bosses:sandworm_nest','Trouver le nid de Sirok')],[xp(200)],['co03_sirok_prep'])
    newquest(qs,'co03_sirok','sirok','Sirok, le Ver des sables',
             'Sirok surgit du nid et empoisonne tout autour de lui. Terrasse le Ver des sables de Bosses’Rise pour briser le troisième sceau ; il laisse tomber son gantelet.',
             'block_factorys_bosses:sandworm_gauntlet',[bkill('block_factorys_bosses:sandworm','Vaincre Sirok')],[xp(800)],['co03_sirok_nid'])
    # Chapitre Skor — préparation, repaire, victoire.
    newquest(qs,'co04_skor_prep','skor','Braver le grand froid',
             'Les plaines enneigées ne pardonnent pas. Enfile une tunique en cuir et fabrique deux pommes dorées avant d’affronter Skor.',
             'minecraft:leather_chestplate',[bobtain('minecraft:leather_chestplate','Porter une tunique en cuir'),bcraft('minecraft:golden_apple','Fabriquer deux pommes dorées',2)],[xp(150)],['bo15_legende'])
    newquest(qs,'co04_skor_repaire','skor','Le Repaire de Skor',
             'Utilise la Boussole d’explorateur et cherche « block_factorys_bosses:yeti_hideout » dans les plaines enneigées. Le repaire est gardé par cinq squelettes gelés.',
             'explorerscompass:explorerscompass',[bstructure('block_factorys_bosses:yeti_hideout','Trouver le repaire de Skor')],[xp(200)],['co04_skor_prep'])
    newquest(qs,'co04_skor','skor','Skor, le Yéti',
             'Skor et ses cinq squelettes gelés défendent le repaire. Brise la glace et terrasse le Yéti de Bosses’Rise pour briser le quatrième sceau.',
             'block_factorys_bosses:ice_gauntlet',[bkill('block_factorys_bosses:yeti','Vaincre Skor')],[xp(800)],['co04_skor_repaire'])
    # Chapitre Helvar — préparation, arène, clé, victoire, puis conclusion Unbound.
    newquest(qs,'co05_helvar_prep','helvar','Une lame pour l’Outreterre',
             'Helvar règne sur une arène du Nether. Assure-toi d’avoir une épée en diamant et deux pommes dorées avant de franchir le Voile.',
             'minecraft:diamond_sword',[bobtain('minecraft:diamond_sword','Avoir une épée en diamant'),bobtain('minecraft:golden_apple','Avoir deux pommes dorées',2)],[xp(150)],['bo15_legende'])
    newquest(qs,'co05_helvar_arene','helvar','L’Arène des enfers',
             'Dans le Nether, utilise la Boussole d’explorateur et cherche « block_factorys_bosses:underworld_arena » (vallées d’âmes et terres désolées). Le donjon, la tour et les coffres-forts recèlent la clé de Helvar.',
             'explorerscompass:explorerscompass',[bstructure('block_factorys_bosses:underworld_arena','Trouver l’Arène des enfers')],[xp(200)],['co05_helvar_prep'])
    newquest(qs,'co05_helvar_cle','helvar','La Clé de l’Arène',
             'La grande porte de l’arène ne s’ouvre qu’avec une clé d’Arène des enfers, consommée à l’ouverture. Fouille les coffres rares et les spawners d’épreuve de l’arène, les coffres-forts (environ 35 %, ouverts avec une clé d’épreuve ancienne) ou les âmes et chevaliers de l’arène (environ 1,5 %).',
             'block_factorys_bosses:underworld_arena_key',[bobtain('block_factorys_bosses:underworld_arena_key','Obtenir une clé d’Arène des enfers')],[xp(250)],['co05_helvar_arene'])
    newquest(qs,'co05_helvar','helvar','Helvar, le Chevalier des enfers',
             'La porte franchie, Helvar t’attend dans l’arène avec sa lame et ses rifts. Mets fin au règne du Chevalier des enfers de Bosses’Rise pour briser le cinquième sceau.',
             'block_factorys_bosses:knight_sword',[bkill('block_factorys_bosses:underworld_knight','Vaincre Helvar')],[xp(800)],['co05_helvar_cle'])
    newquest(qs,'co06_unbound','helvar','Unbound',
             'Les cinq Colosses de Bosses’Rise sont tombés : Ashlord, Nerakyss, Sirok, Skor et Helvar. Le dernier sceau se brise ; le Cœur des Saisons peut enfin renaître.',
             'block_factorys_bosses:ancient_trial_key',[{'type':'questlog:read','display':{'name':'Les cinq Colosses sont tombés'}}],[xp(3000)],
             list(BOSS_KILL_QUESTS))
    qs['bo15_legende']['description']=(
        'Toutes les légendes du pack sont tombées : Lord Pumpkinhead, les quatre mutants, le Wildfire, l’Iceologer, '
        'l’Illusioner, le Shipbreaker et le Roi Mort. Vaincre le Warden scelle ce parcours et ouvre la route des cinq Colosses de Bosses’Rise : Ashlord, Nerakyss, Sirok, Skor et Helvar.'
    )
    if not any(r.get('item') == 'explorerscompass:explorerscompass' for r in qs['bo15_legende'].get('rewards', [])):
        qs['bo15_legende'].setdefault('rewards', []).append({'type': 'questlog:item', 'item': 'explorerscompass:explorerscompass', 'count': 1})
    chronicles=[
      ('h01_printemps','Chronique I — Le Réveil', 'Le premier foyer reprend vie. L’eau, le pain et le fer ont rendu l’espoir à l’Atelier.', ['p07_waystone','e04_gourde','c03_marmite','f03_ferme_charme','a05_elevage','ar04_acier','bo01_wroughtnaut'],150,'minecraft:oak_sapling'),
      ('h02_ete','Chronique II — L’Essor', 'Les roues tournent et les voiles se lèvent. Le sceau de l’Été réchauffe de nouveau le Cœur.', ['bo02_frostmaw','bo03_umvuthi_naga','bo09_mutants','cr08_fer_industriel','n03_coggue','t08_oceanographe','b04_ponts','q03_mobilier','ar01_steampunk'],250,'minecraft:sunflower'),
      ('h03_automne','Chronique III — Les Ombres', 'Tu as traversé les mers, les profondeurs et le Nether. Le troisième sceau éclaire les ombres.', ['bo08_lord_pumpkinhead','bo10_trois_fleaux','bo12_shipbreaker','m06_grimoire_fer','ex06_incendium','pr05_autre_cote','ar07_abyssal'],400,'minecraft:pumpkin'),
      ('h04_hiver','Chronique IV — Le Cœur', 'Les cinq Colosses sont tombés. Le Cœur des Saisons bat à nouveau : tu as terminé la campagne de l’Atelier.', ['bo15_legende','co06_unbound'],2000,'minecraft:nether_star')]
    for key,title,desc,deps,exp,icon in chronicles:
        newquest(qs,key,'main',title,desc,icon,[{'type':'questlog:read'}],[xp(exp)],deps)
    # These links are already implied by the boss branches. Adding them to the
    # visible chapter connects the four seasonal milestones without changing
    # which quests are reachable.
    for current, previous in [('h02_ete','h01_printemps'),
                              ('h03_automne','h02_ete'),
                              ('h04_hiver','h03_automne')]:
        qs[current]['requirements'].append({'type':'questlog:quest_complete','quest':'questlog:'+previous})
    changes={
      'e01_soif':['p03_etabli'],'c01_couteau':['p03_etabli'],'f01_calendrier':['e04_gourde'],
      'f06_bucheron':['f01_calendrier'],'a01_guide_faune':['p04_abri'],'a02_chien':['p04_abri'],
      'a04_chat':['p04_abri'],'a05_elevage':['p04_abri'],
      'ar04_acier':['ar00_premiere_lame','p05_four'],'ar05_exotiques':['ar04_acier','bo01_wroughtnaut'],
      'ar03_arcanes':['ar01_steampunk','m02_grimoire'],'ar08_trempe_ultime':['ar07_abyssal','x07_netherite_avancee','h03_automne'],
      'cr01_andesite':['h01_printemps'],'n01_canoe':['h01_printemps'],'n05_coffres':['h01_printemps'],
      'n07_enchants':['h01_printemps'],'n08_decoupe':['h01_printemps'],'t01_initiation':['h01_printemps'],
      't09_cuisinier':['c03_marmite','t01_initiation'],'t10_cordier':['p03_etabli','t01_initiation'],
      't11_fourneaux':['c03_marmite','t01_initiation'],'b01_baguette':['h01_printemps'],
      'q01_hamac':['h01_printemps'],'m01_essence':['h02_ete'],'x01_diamants':['h02_ete'],
      'ex01_campements':['h02_ete'],'ex07_oceans':['n03_coggue','h02_ete'],'pr01_equipement':['h02_ete'],
      'bo02_frostmaw':['h01_printemps','ar05_exotiques'],'bo03_umvuthi_naga':['h01_printemps','ar05_exotiques'],
      'bo09_mutants':['h01_printemps','ar05_exotiques'],'bo04_sir_pumpkinhead':['h02_ete','ar06_diamant'],
      'bo10_trois_fleaux':['x02_nether','ar06_diamant'],'bo11_cornelia_maze':['h02_ete','ex07_oceans','ar06_diamant'],
      'bo13_echo_tyros':['h03_automne','m08_grimoire_fer'],
      'x05_end':['x04_blaze','h03_automne','ar09_arsenal','bo17_wither'],
      'bo15_legende':['bo08_lord_pumpkinhead','bo09_mutants','bo10_trois_fleaux','bo12_shipbreaker','bo14_dead_king','bo16_ender_dragon','bo17_wither','ar09_arsenal'],
    }
    for q,deps in changes.items(): setdeps(qs,q,*deps)
    drawer = 'storagedrawers:oak_full_drawers_1'
    chapters['rangement'] = {'icon': {'item': drawer}}
    for key, icon in BOSS_ICONS.items():
        chapters[key] = {'icon': {'item': icon}}
    for key, title, description, item, parent in (
        ('st01_tiroir', 'Tiroir', 'Fabrique un tiroir pour stocker tes ressources en vrac.', drawer, 'p03_etabli'),
        ('st02_cle', 'Clé', 'Verrouille le type de ressource du tiroir avec une clé.', 'storagedrawers:drawer_key', 'st01_tiroir'),
        ('st03_capacite', 'Capacité', 'Prépare une amélioration en fer pour augmenter la capacité du tiroir.', 'storagedrawers:iron_storage_upgrade', 'st01_tiroir'),
        ('st04_controleur', 'Contrôleur', 'Fabrique un contrôleur pour accéder à plusieurs tiroirs connectés.', 'storagedrawers:controller', 'st01_tiroir'),
    ):
        newquest(qs, key, 'rangement', title, description, item, [craft(item)], [xp(30)], [parent])
    graph={q:[r['quest'].split(':',1)[1] for r in v.get('requirements',[])] for q,v in qs.items()}
    done=set(); active=set()
    def visit(q):
        if q in active: raise ValueError('Cyclic dependency at '+q)
        if q in done:return
        active.add(q)
        for dep in graph[q]:
            if dep not in graph: raise ValueError('Missing dependency '+dep)
            visit(dep)
        active.remove(q); done.add(q)
    for q in graph: visit(q)
    grouped=defaultdict(list)
    for k,q in qs.items(): grouped[q['chapter'].split(':',1)[1]].append((k,q))
    save(OUT/'data.snbt',{'version':13,'title':'Les Chroniques de l’Atelier','default_consume_items':False,'progression_mode':'flexible'})
    save(OUT/'chapter_groups.snbt', {'chapter_groups': [
        {'id': uid('group', key), 'title': title} for key, (title, _) in GROUPS.items()
    ]})
    group_for = {chapter: (uid('group', key), order)
                 for key, (_, chapters_in_group) in GROUPS.items()
                 for order, chapter in enumerate(chapters_in_group)}
    for order,(chapter,title) in enumerate(CHAPTERS.items()):
        data={'id':uid('chapter',chapter),'filename':chapter,'title':title,'icon':chapters[chapter]['icon']['item'], 'order_index':order,'quests':[]}
        if chapter in group_for:
            data['group'], data['order_index'] = group_for[chapter]
        positions = layout_chapter(chapter, grouped[chapter], graph)
        for index,(key,q) in enumerate(sorted(grouped[chapter],key=lambda kv:(kv[1]['sort_order'],kv[0]))):
            description=q.get('description','')
            icon=q['icon']['item']
            if key == 'f07_verger': description += ' Pour cette étape, récolte six pommes.'
            if key in ('n03_coggue', 'n04_drakkar'):
                description += ' Construis le navire au chantier naval puis observe-le pour valider la quête.'
            if key == 'cr07_train':
                description += ' Récupère le boîtier ferroviaire après l’avoir assemblé pour valider cet objectif.'
            if key == 'x05_end':
                description += ' Le serveur ouvre le passage lorsque ton équipe a terminé l’Automne, complété son arsenal et vaincu le Wither.'
            if key == 'x03_cuisine_nether':
                icon='farmersdelight:cooking_pot'
                description='Même au-delà du Voile, le foyer rassemble les voyageurs. Fabrique une marmite de Farmer’s Delight pour cuisiner dans le Nether.'
            if key in ('a05_elevage','f09_poulailler'):
                description+=' Pour cette quête, une reproduction de cette espèce suffit.'
            shape, size = quest_shape(chapter, key)
            if key in ('bo16_ender_dragon', 'co06_unbound'):
                shape, size = 'diamond', 1.65
            elif key in BOSS_KILL_QUESTS:
                shape, size = 'diamond', 1.30
            elif not any(parent in positions for parent in graph[key]):
                shape, size = 'diamond', 1.35
            lore = LORE.get(chapter)
            description_lines = [f'&6{SEASONS[chapter]} — Journal du Maître', lore, description] if lore else [description]
            node={'id':uid('quest',key),'title':SHORT_TITLES.get(key, q['title']), 'shape':shape, 'size':size,
                  'description':description_lines,
                  'icon':icon,'x':positions[key][0],'y':positions[key][1],
                  'tasks':objectives(key,q['objectives']),'rewards':rewards(key,q['rewards']),
                  'dependencies':[uid('quest',x) for x in graph[key]]}
            data['quests'].append(node)
        save(OUT/'chapters'/f'{chapter}.snbt',data)
    for stale in (OUT/'chapters').glob('*.snbt'):
        if stale.stem not in CHAPTERS:
            stale.unlink()
    save(DATA/'pack.mcmeta',{'pack':{'pack_format':48,'description':'Chroniques de l’Atelier : objectifs animaux'}})
    for (typ,entity),name in ANIMALS.items():
        trigger='minecraft:tame_animal' if typ=='entity_tame' else 'minecraft:bred_animals'
        conditions={'entity':{'type':entity}} if typ=='entity_tame' else {'parent':{'type':entity}}
        save(DATA/'data/atelier_chroniques/advancement'/f'{name}.json',{'criteria':{'action':{'trigger':trigger,'conditions':conditions}}})
    translations = json.loads((ROOT/'tools/ftb_fr.json').read_text(encoding='utf8'))
    translations.update(FRENCH)
    save(ROOT/'pack_overrides/config/paxi/resourcepacks/AtelierFrancais/assets/ftbquests/lang/fr_fr.json', translations)
    bossesrise_fr = json.loads((ROOT/'tools/bossesrise_fr.json').read_text(encoding='utf8'))
    save(ROOT/'pack_overrides/config/paxi/resourcepacks/AtelierFrancais/assets/block_factorys_bosses/lang/fr_fr.json', bossesrise_fr)
    print(f'Generated {len(qs)} quests in {len(CHAPTERS)} chapters; roots: {[k for k,v in graph.items() if not v]}')

if __name__=='__main__': build()
