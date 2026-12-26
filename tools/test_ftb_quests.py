import json
import re
import shutil
import unittest
import zipfile
from pathlib import Path
import build_ftb_quests as builder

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
        self.assertEqual(17,len(self.chapters))
        self.assertEqual(174,len(self.quests))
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

if __name__=='__main__':unittest.main()
