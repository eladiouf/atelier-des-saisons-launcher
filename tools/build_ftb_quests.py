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
 'main': 'Les Chroniques', 'eau_pure': "Les Eaux de l’Aube",
 'cuisine': 'Le Festin des Saisons', 'ferme_saisons': 'Les Racines du Monde',
 'compagnons': 'Les Gardiens du Foyer', 'armurerie': 'La Forge des Saisons',
 'create': 'L’Ère des Machines', 'navigation': 'Les Voies du Large',
 'metiers': 'Le Cercle des Métiers', 'batisseurs': 'Bâtisseurs de Légende',
 'quotidien': 'La Maison des Saisons', 'magie': 'Le Souffle Arcanique',
 'explorateurs': 'Les Terres Oubliées', 'profondeurs': 'Les Abysses',
 'au_dela': 'Au-delà du Voile', 'boss': 'La Geste des Légendes',
}
SEASONS = {
 'main': 'Printemps', 'eau_pure': 'Printemps', 'cuisine': 'Printemps',
 'ferme_saisons': 'Printemps', 'compagnons': 'Printemps',
 'armurerie': 'Forge', 'create': 'Été', 'navigation': 'Été',
 'metiers': 'Été', 'batisseurs': 'Été', 'quotidien': 'Été',
 'magie': 'Automne', 'explorateurs': 'Automne', 'profondeurs': 'Automne',
 'au_dela': 'Automne', 'boss': 'Légendes',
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
    """Lay out each chapter left-to-right in dependency order, without overlap."""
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
    positions = {}
    for col in sorted(layers):
        def order(key):
            parents = [positions[p][1] for p in graph[key] if p in positions]
            return (sum(parents) / len(parents) if parents else 0, rank[key])
        layer = sorted(layers[col], key=order)
        for row, key in enumerate(layer):
            positions[key] = (float(col * 2.5), float((row - (len(layer)-1)/2) * 2.0))
    return positions

def quest_shape(chapter: str, key: str) -> tuple[str, float]:
    if key.startswith('h0'): return 'hexagon', 1.3
    if chapter == 'boss': return 'diamond', 1.15
    if chapter == 'compagnons': return 'heart', 1.0
    if chapter == 'create': return 'gear', 1.0
    if chapter == 'armurerie': return 'square', 1.0
    return 'circle', 1.0

def build():
    qs={p.stem:json.loads(p.read_text(encoding='utf8')) for p in (SOURCE/'quests').glob('*.json')}
    chapters={p.stem:json.loads(p.read_text(encoding='utf8')) for p in (SOURCE/'chapters').glob('*.json')}
    assert len(qs)==163 and set(chapters)==set(CHAPTERS)
    craft=lambda item:{'type':'questlog:item_craft','item':item,'required_amount':1}
    kill=lambda entity:{'type':'questlog:entity_kill','entity':entity,'required_amount':1}
    xp=lambda n:{'type':'questlog:experience','experience':n}
    newquest(qs,'ar00_premiere_lame','armurerie','La Première Lame',
             'Le premier foyer réclame des outils simples. Fabrique une épée et une hache de pierre pour défendre ton atelier.',
             'minecraft:stone_sword',[craft('minecraft:stone_sword'),craft('minecraft:stone_axe')],[xp(25)],['p03_etabli'])
    newquest(qs,'bo16_ender_dragon','boss','Le Dragon de l’Éclipse',
             'Le Dragon garde le ciel de l’End. Vaincs-le pour retrouver le sceau de l’Automne.',
             'minecraft:dragon_head',[kill('minecraft:ender_dragon')],[xp(600)],['x05_end','ar06_diamant'])
    newquest(qs,'bo17_wither','boss','Le Fléau',
             'Le Wither menace le dernier foyer. Invoque-le et vaincs-le pour ouvrir la route du Cœur.',
             'minecraft:wither_skeleton_skull',[kill('minecraft:wither')],[xp(500)],['bo14_dead_king','ar08_trempe_ultime'])
    chronicles=[
      ('h01_printemps','Chronique I — Le Réveil', 'Le premier foyer reprend vie. L’eau, le pain et le fer ont rendu l’espoir à l’Atelier.', ['p07_waystone','e04_gourde','c03_marmite','f03_ferme_charme','a05_elevage','ar04_acier','bo01_wroughtnaut'],150,'minecraft:oak_sapling'),
      ('h02_ete','Chronique II — L’Essor', 'Les roues tournent et les voiles se lèvent. Le sceau de l’Été réchauffe de nouveau le Cœur.', ['bo02_frostmaw','bo03_umvuthi_naga','bo09_mutants','cr08_fer_industriel','n03_coggue','t08_oceanographe','b04_ponts','q03_mobilier','ar01_steampunk'],250,'minecraft:sunflower'),
      ('h03_automne','Chronique III — Les Ombres', 'Tu as traversé les mers, les profondeurs et l’End. Le troisième sceau éclaire les ombres.', ['bo08_lord_pumpkinhead','bo10_trois_fleaux','bo12_shipbreaker','bo16_ender_dragon','m06_grimoire_fer','ex06_incendium','pr05_autre_cote','ar07_abyssal'],400,'minecraft:pumpkin'),
      ('h04_hiver','Chronique IV — Le Cœur', 'Les quatre foyers brillent à nouveau. Le Cœur des Saisons bat, et l’Atelier retrouve son avenir.', ['bo15_legende'],2000,'minecraft:nether_star')]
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
      'bo15_legende':['bo08_lord_pumpkinhead','bo09_mutants','bo10_trois_fleaux','bo12_shipbreaker','bo14_dead_king','bo16_ender_dragon','bo17_wither','ar09_arsenal'],
    }
    for q,deps in changes.items(): setdeps(qs,q,*deps)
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
    for order,(chapter,title) in enumerate(CHAPTERS.items()):
        data={'id':uid('chapter',chapter),'filename':chapter,'title':title,'icon':chapters[chapter]['icon']['item'], 'order_index':order,'quests':[]}
        positions = layout_chapter(chapter, grouped[chapter], graph)
        for index,(key,q) in enumerate(sorted(grouped[chapter],key=lambda kv:(kv[1]['sort_order'],kv[0]))):
            description=q.get('description','')
            icon=q['icon']['item']
            if key == 'f07_verger': description += ' Pour cette étape, récolte six pommes.'
            if key in ('n03_coggue', 'n04_drakkar'):
                description += ' Construis le navire au chantier naval puis observe-le pour valider la quête.'
            if key == 'cr07_train':
                description += ' Récupère le boîtier ferroviaire après l’avoir assemblé pour valider cet objectif.'
            if key == 'x03_cuisine_nether':
                icon='farmersdelight:cooking_pot'
                description='Même au-delà du Voile, le foyer rassemble les voyageurs. Fabrique une marmite de Farmer’s Delight pour cuisiner dans le Nether.'
            if key in ('a05_elevage','f09_poulailler'):
                description+=' Pour cette quête, une reproduction de cette espèce suffit.'
            shape, size = quest_shape(chapter, key)
            node={'id':uid('quest',key),'title':q['title'], 'shape':shape, 'size':size,
                  'description':[f'&6{SEASONS[chapter]} — Journal du Maître',LORE[chapter],description],
                  'icon':icon,'x':positions[key][0],'y':positions[key][1],
                  'tasks':objectives(key,q['objectives']),'rewards':rewards(key,q['rewards']),
                  'dependencies':[uid('quest',x) for x in graph[key]]}
            data['quests'].append(node)
        save(OUT/'chapters'/f'{chapter}.snbt',data)
    save(DATA/'pack.mcmeta',{'pack':{'pack_format':48,'description':'Chroniques de l’Atelier : objectifs animaux'}})
    for (typ,entity),name in ANIMALS.items():
        trigger='minecraft:tame_animal' if typ=='entity_tame' else 'minecraft:bred_animals'
        conditions={'entity':{'type':entity}} if typ=='entity_tame' else {'parent':{'type':entity}}
        save(DATA/'data/atelier_chroniques/advancement'/f'{name}.json',{'criteria':{'action':{'trigger':trigger,'conditions':conditions}}})
    translations = json.loads((ROOT/'tools/ftb_fr.json').read_text(encoding='utf8'))
    translations.update(FRENCH)
    save(ROOT/'pack_overrides/config/paxi/resourcepacks/AtelierFrancais/assets/ftbquests/lang/fr_fr.json', translations)
    print(f'Generated {len(qs)} quests in {len(CHAPTERS)} chapters; roots: {[k for k,v in graph.items() if not v]}')

if __name__=='__main__': build()
