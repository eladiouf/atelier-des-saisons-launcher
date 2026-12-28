import json
import re
import shutil
import unittest
import zipfile
from pathlib import Path
import build_ftb_quests as builder

BOSS_CHAPTERS = {
    'ashlord': ('§4Ashlord', 'block_factorys_bosses:dragon_bone'),
    'kraken': ('§3Nerakyss', 'block_factorys_bosses:kraken_tooth'),
    'sirok': ('§6Sirok', 'block_factorys_bosses:sandworm_gauntlet'),
    'skor': ('§bSkor', 'block_factorys_bosses:ice_gauntlet'),
    'helvar': ('§5Helvar', 'block_factorys_bosses:knight_sword'),
}

class ConversionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.created_source = not (builder.SOURCE/'quests').exists()
        if cls.created_source:
            import build_overrides
            build_overrides.build_questlog()
        builder.build()
        cls.chapters=[json.loads(p.read_text(encoding='utf8')) for p in (builder.OUT/'chapters').glob('*.snbt')]
        cls.quests=[q for c in cls.chapters for q in c['quests']]

    @classmethod
    def tearDownClass(cls):
        if cls.created_source:
            shutil.rmtree(builder.SOURCE)

    def test_counts_and_unique_ids(self):
        self.assertEqual(22,len(self.chapters))
        self.assertEqual(192,len(self.quests))
        objects=self.chapters+self.quests+[t for q in self.quests for t in q['tasks']+q['rewards']]
        self.assertEqual(len(objects),len({o['id'] for o in objects}))
        self.assertTrue(all(0 < int(o['id'],16) <= 0x7FFFFFFFFFFFFFFF for o in objects))

    def test_dependencies_are_valid_and_one_root(self):
        known={q['id'] for q in self.quests}
        self.assertEqual(1,sum(not q['dependencies'] for q in self.quests))
        self.assertTrue(all(d in known for q in self.quests for d in q['dependencies']))

    def test_layout_has_distinct_shapes_and_no_overlapping_quests(self):
        available={'circle','diamond','gear','heart','hexagon','square'}
        self.assertEqual(available,{q['shape'] for q in self.quests})
        for chapter in self.chapters:
            by_id={q['id']:q for q in chapter['quests']}
            coords=[(q['x'],q['y']) for q in chapter['quests']]
            self.assertEqual(len(coords),len(set(coords)),chapter['filename'])
            for q in chapter['quests']:
                for dep in q['dependencies']:
                    if dep in by_id:
                        self.assertLess(by_id[dep]['x'],q['x'],chapter['filename'])

    def test_crafting_and_obtaining_differ(self):
        both=builder.objectives('example',[{'type':'questlog:item_craft','item':'minecraft:stone_sword'},
                                             {'type':'questlog:item_obtain','item':'minecraft:stone_sword'}])
        self.assertTrue(both[0]['only_from_crafting'])
        self.assertNotIn('only_from_crafting',both[1])
        self.assertFalse(both[0]['consume_items'])

    def test_smithing_output_does_not_require_grid_crafting(self):
        item={'type':'questlog:item_craft','item':'create_enchantment_industry:blaze_enchanter'}
        task=builder.objectives('n07_enchants',[item])[0]
        self.assertNotIn('only_from_crafting',task)

    def test_create_item_application_does_not_require_grid_crafting(self):
        task=builder.objectives('cr07_train',[{'type':'questlog:item_craft','item':'create:railway_casing'}])[0]
        self.assertNotIn('only_from_crafting',task)

    def test_dockyard_ships_use_entity_observation(self):
        for quest,item,entity in [('n03_coggue','smallships:oak_cog','smallships:cog'),
                                  ('n04_drakkar','smallships:oak_drakkar','smallships:drakkar')]:
            with self.subTest(quest=quest):
                task=builder.objectives(quest,[{'type':'questlog:item_craft','item':item}])[0]
                self.assertEqual('observation',task['type'])
                self.assertEqual('entity_type',task['observation_type'])
                self.assertEqual(entity,task['to_observe'])

    def test_species_are_distinct(self):
        for (kind,entity), animal in builder.ANIMALS.items():
            task=builder.objectives('animal',[{'type':'questlog:'+kind,'entity':entity}])[0]
            self.assertEqual('atelier_chroniques:'+animal,task['advancement'])
            self.assertTrue((builder.DATA/'data/atelier_chroniques/advancement'/f'{animal}.json').is_file())

    def test_unknown_types_fail_closed(self):
        with self.assertRaises(ValueError):builder.objectives('bad',[{'type':'questlog:unknown'}])

    def test_translation_covers_english_keys_and_format_tokens(self):
        translated=json.loads((builder.ROOT/'tools/ftb_fr.json').read_text(encoding='utf8'))
        jar=builder.ROOT/'pack_stage/mods/ftb-quests-neoforge-2101.1.42.jar'
        with zipfile.ZipFile(jar) as archive:
            english=json.loads(archive.read('assets/ftbquests/lang/en_us.json'))
        self.assertEqual(set(english),set(translated))
        tokens=re.compile(r'%(?:\d+\$)?[sdfox%]|\{[^{}\n]+\}|§[0-9a-fk-orA-FK-OR]')
        for key,value in english.items():
            with self.subTest(key=key):self.assertEqual(tokens.findall(value),tokens.findall(translated[key]))

    def test_boss_chapters_are_grouped_after_boss(self):
        by_chapter={c['filename']:c for c in self.chapters}
        self.assertNotIn('colosses',sorted(by_chapter))
        self.assertNotIn('colosses',builder.CHAPTERS)
        self.assertEqual(('§cÉpreuves',('armurerie','magie','boss','ashlord','kraken','sirok','skor','helvar')),builder.GROUPS['epreuves'])
        previous=by_chapter['boss']['order_index']
        for key,(title,icon) in BOSS_CHAPTERS.items():
            with self.subTest(chapter=key):
                chapter=by_chapter[key]
                self.assertEqual(title,chapter['title'])
                self.assertEqual(title,builder.CHAPTERS[key])
                self.assertEqual(icon,chapter['icon'])
                self.assertEqual(builder.uid('group','epreuves'),chapter['group'])
                self.assertGreater(chapter['order_index'],previous)
                previous=chapter['order_index']

    def test_each_boss_chapter_goes_from_prep_to_victory(self):
        by_chapter={c['filename']:c for c in self.chapters}
        legende=builder.uid('quest','bo15_legende')
        specs={
            'ashlord':{
                'chain':[
                    ('co01_ashlord_prep',['item','item'],[]),
                    ('co01_ashlord_tour',['structure'],['co01_ashlord_prep']),
                    ('co01_ashlord',['kill'],['co01_ashlord_tour']),
                ],
                'structure':'block_factorys_bosses:dragon_tower',
                'boss':('co01_ashlord','block_factorys_bosses:infernal_dragon','Dragon infernal','block_factorys_bosses:dragon_bone'),
                'prep':{'minecraft:bow':(1,True),'minecraft:golden_apple':(2,True)},
            },
            'kraken':{
                'chain':[
                    ('co02_nerakyss_prep',['item','item'],[]),
                    ('co02_nerakyss_epave',['structure'],['co02_nerakyss_prep']),
                    ('co02_nerakyss_equipage',['kill','kill','kill'],['co02_nerakyss_epave']),
                    ('co02_nerakyss',['kill'],['co02_nerakyss_equipage']),
                ],
                'structure':'block_factorys_bosses:kraken_ship',
                'boss':('co02_nerakyss','block_factorys_bosses:kraken','Kraken','block_factorys_bosses:kraken_tooth'),
                'prep':{'block_factorys_bosses:rope_roll':(1,True),'minecraft:bread':(5,True)},
            },
            'sirok':{
                'chain':[
                    ('co03_sirok_prep',['item','item'],[]),
                    ('co03_sirok_nid',['structure'],['co03_sirok_prep']),
                    ('co03_sirok',['kill'],['co03_sirok_nid']),
                ],
                'structure':'block_factorys_bosses:sandworm_nest',
                'boss':('co03_sirok','block_factorys_bosses:sandworm','Ver des sables','block_factorys_bosses:sandworm_gauntlet'),
                'prep':{'minecraft:shield':(1,True),'thirstcanteen:leather_canteen':(1,False)},
            },
            'skor':{
                'chain':[
                    ('co04_skor_prep',['item','item'],[]),
                    ('co04_skor_repaire',['structure'],['co04_skor_prep']),
                    ('co04_skor',['kill'],['co04_skor_repaire']),
                ],
                'structure':'block_factorys_bosses:yeti_hideout',
                'boss':('co04_skor','block_factorys_bosses:yeti','Yéti','block_factorys_bosses:ice_gauntlet'),
                'prep':{'minecraft:leather_chestplate':(1,False),'minecraft:golden_apple':(2,True)},
            },
            'helvar':{
                'chain':[
                    ('co05_helvar_prep',['item','item'],[]),
                    ('co05_helvar_arene',['structure'],['co05_helvar_prep']),
                    ('co05_helvar_cle',['item'],['co05_helvar_arene']),
                    ('co05_helvar',['kill'],['co05_helvar_cle']),
                    ('co06_unbound',['checkmark'],['co05_helvar']),
                ],
                'structure':'block_factorys_bosses:underworld_arena',
                'boss':('co05_helvar','block_factorys_bosses:underworld_knight','Chevalier des enfers','block_factorys_bosses:knight_sword'),
                'prep':{'minecraft:diamond_sword':(1,False),'minecraft:golden_apple':(2,False)},
            },
        }
        for chapter_key,spec in specs.items():
            with self.subTest(chapter=chapter_key):
                chapter=by_chapter[chapter_key]
                by_id={q['id']:q for q in chapter['quests']}
                chapter_ids=set(by_id)
                chain=spec['chain']
                self.assertEqual([builder.uid('quest',key) for key,_,_ in chain],[q['id'] for q in chapter['quests']])
                for position,(key,task_types,in_chapter_deps) in enumerate(chain):
                    node=by_id[builder.uid('quest',key)]
                    self.assertEqual(task_types,[t['type'] for t in node['tasks']])
                    self.assertTrue(all(t['title'].strip() for t in node['tasks']),key)
                    self.assertEqual([builder.uid('quest',dep) for dep in in_chapter_deps],
                                     [dep for dep in node['dependencies'] if dep in chapter_ids],key)
                    if position==0:
                        self.assertEqual([legende],node['dependencies'])
                    self.assertTrue(node['description'][0].endswith('Légendes — Journal du Maître'),key)
                prep=by_id[builder.uid('quest',chain[0][0])]
                self.assertEqual(spec['prep'],{t['item']:(t['count'],t.get('only_from_crafting',False)) for t in prep['tasks']})
                find_node=next(by_id[builder.uid('quest',key)] for key,types,_ in chain if types==['structure'])
                self.assertEqual(spec['structure'],find_node['tasks'][0]['structure'])
                self.assertEqual('structure',find_node['tasks'][0]['type'])
                boss_key,entity,title,icon=spec['boss']
                boss=by_id[builder.uid('quest',boss_key)]
                self.assertEqual(title,boss['title'])
                self.assertEqual(icon,boss['icon'])
                self.assertEqual(1,len(boss['tasks']))
                self.assertEqual(('kill',entity,1),(boss['tasks'][0]['type'],boss['tasks'][0]['entity'],boss['tasks'][0]['value']))
                self.assertIn('Bosses’Rise',' '.join(boss['description']))
        kraken=by_chapter['kraken']
        crew=next(q for q in kraken['quests'] if q['id']==builder.uid('quest','co02_nerakyss_equipage'))
        self.assertEqual(['block_factorys_bosses:pirate_captain','block_factorys_bosses:pirate_rook','block_factorys_bosses:crossbow_pirate'],
                         [t['entity'] for t in crew['tasks']])
        self.assertTrue(all(t['value']==1 for t in crew['tasks']))
        helvar=by_chapter['helvar']
        key_quest=next(q for q in helvar['quests'] if q['id']==builder.uid('quest','co05_helvar_cle'))
        self.assertEqual(('block_factorys_bosses:underworld_arena_key',1),(key_quest['tasks'][0]['item'],key_quest['tasks'][0]['count']))

    def test_unbound_concludes_all_five_bosses(self):
        by_chapter={c['filename']:c for c in self.chapters}
        by_id={q['id']:q for q in self.quests}
        unbound=by_id[builder.uid('quest','co06_unbound')]
        self.assertEqual('Unbound',unbound['title'])
        self.assertEqual('block_factorys_bosses:ancient_trial_key',unbound['icon'])
        kill_ids={builder.uid('quest',key) for key in ('co01_ashlord','co02_nerakyss','co03_sirok','co04_skor','co05_helvar')}
        self.assertEqual(kill_ids,set(unbound['dependencies']))
        self.assertEqual(['checkmark'],[t['type'] for t in unbound['tasks']])
        self.assertEqual([{'type':'xp','xp':3000}],[{k:v for k,v in r.items() if k!='id'} for r in unbound['rewards']])
        self.assertEqual(('diamond',1.65),(unbound['shape'],unbound['size']))
        helvar=by_chapter['helvar']
        self.assertEqual(unbound['id'],helvar['quests'][-1]['id'])
        hiver=next(q for q in by_chapter['main']['quests'] if q['title']=='Hiver')
        self.assertIn(unbound['id'],hiver['dependencies'])
        self.assertIn('Colosses',' '.join(hiver['description']))
        legende=by_id[builder.uid('quest','bo15_legende')]
        self.assertIn('Colosses',' '.join(legende['description']))

    def test_build_removes_stale_chapter_files(self):
        stale=builder.OUT/'chapters'/'colosses.snbt'
        stale.write_text('{}',encoding='utf8')
        builder.build()
        self.assertFalse(stale.exists())
        self.assertEqual(set(builder.CHAPTERS),{p.stem for p in (builder.OUT/'chapters').glob('*.snbt')})

    def test_bossesrise_translation_covers_jar_and_entities(self):
        jar=builder.ROOT/'pack_stage/mods/block_factorys_bosses-2.1.2-neo-1.21.1.jar'
        fr_path=builder.ROOT/'pack_overrides/config/paxi/resourcepacks/AtelierFrancais/assets/block_factorys_bosses/lang/fr_fr.json'
        self.assertTrue(jar.is_file())
        self.assertTrue(fr_path.is_file())
        with zipfile.ZipFile(jar) as archive:
            english=json.loads(archive.read('assets/block_factorys_bosses/lang/en_us.json'))
            models={Path(n).stem for n in archive.namelist() if n.startswith('assets/block_factorys_bosses/models/item/') and n.endswith('.json')}
        translated=json.loads(fr_path.read_text(encoding='utf8'))
        self.assertEqual(set(english),set(translated))
        tokens=re.compile(r'%(?:\d+\$)?[sdfox%]|\{[^{}\n]+\}|§[0-9a-fk-orA-FK-OR]')
        for key,value in english.items():
            with self.subTest(key=key):
                self.assertTrue(translated[key].strip())
                self.assertEqual(tokens.findall(value),tokens.findall(translated[key]))
        boss_chapters=[c for c in self.chapters if c['filename'] in BOSS_CHAPTERS]
        self.assertEqual(5,len(boss_chapters))
        for chapter in boss_chapters:
            for quest in chapter['quests']:
                if quest['icon'].startswith('block_factorys_bosses:'):
                    self.assertIn(quest['icon'].split(':',1)[1],models)
                for task in quest['tasks']:
                    if task['type']=='kill':
                        self.assertIn('entity.block_factorys_bosses.'+task['entity'].split(':',1)[1],english)

if __name__=='__main__':unittest.main()
