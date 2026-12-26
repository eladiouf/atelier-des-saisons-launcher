import json
import unittest
from pathlib import Path
import build_overrides as builder

class ChestLootTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        builder.build_chest_loot()
        cls.root=builder.OV/'config/paxi/datapacks/atelier_tresors/data'

    def test_unique_targets_include_vanilla_and_modded_chests(self):
        targets=[chest for profile in builder.CHEST_LOOT.values() for chest in profile['chests']]
        self.assertEqual(len(targets),len(set(targets)))
        self.assertIn('minecraft:chests/simple_dungeon',targets)
        self.assertIn('minecraft:chests/end_city_treasure',targets)
        self.assertIn('aquamirae:chests/frozen_chest',targets)
        self.assertIn('mowziesmobs:chests/monastery_chest',targets)

    def test_modifiers_add_loot_without_replacing_original_chests(self):
        registry=json.loads((self.root/'neoforge/loot_modifiers/global_loot_modifiers.json').read_text(encoding='utf8'))
        self.assertFalse(registry['replace'])
        targets=[chest for profile in builder.CHEST_LOOT.values() for chest in profile['chests']]
        self.assertEqual(len(targets),len(registry['entries']))
        self.assertFalse((self.root/'minecraft/loot_table/chests').exists())
        for entry in registry['entries']:
            name=entry.split(':',1)[1]
            modifier=json.loads((self.root/'atelier_tresors/loot_modifiers'/f'{name}.json').read_text(encoding='utf8'))
            self.assertEqual('farmersdelight:add_loot_table',modifier['type'])
            self.assertIn(modifier['conditions'][0]['loot_table_id'],targets)
            self.assertTrue(modifier['table'].startswith('atelier_tresors:chests/'))

    def test_pools_are_bounded_and_no_endgame_shortcuts(self):
        forbidden={'minecraft:elytra','minecraft:nether_star','minecraft:netherite_ingot'}
        for name in builder.CHEST_LOOT:
            table=json.loads((self.root/'atelier_tresors/loot_table/chests'/f'{name}.json').read_text(encoding='utf8'))
            self.assertEqual('minecraft:chest',table['type'])
            self.assertEqual(1,len(table['pools']))
            self.assertLessEqual(table['pools'][0]['rolls'],2)
            for e in table['pools'][0]['entries']:
                self.assertNotIn(e.get('name'),forbidden)

if __name__=='__main__':unittest.main()
