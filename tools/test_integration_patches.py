import json
import unittest
import zipfile
from pathlib import Path
import build_overrides as builder

class IntegrationPatches(unittest.TestCase):
    def test_copycats_board_physics_matches_original(self):
        builder.build_integration_patches()
        out=builder.OV/'config/paxi/datapacks/atelier_integrations/data/copycats/physics_block_properties/copycat_catwalk.json'
        with zipfile.ZipFile(next((builder.ROOT/'pack_stage/mods').glob('copycats-*.jar'))) as z:
            board=json.loads(z.read('data/copycats/physics_block_properties/copycat_board.json'))
        self.assertEqual(board,json.loads(out.read_text(encoding='utf8')))

    def test_rails_preserve_original_loot_and_guard_optional_items(self):
        builder.build_integration_patches()
        base=builder.OV/'config/paxi/datapacks/atelier_integrations'
        with zipfile.ZipFile(next((builder.ROOT/'pack_stage/mods').glob('railways-*.jar'))) as z:
            names=[n for n in z.namelist() if n.startswith('data/railways/loot_table/blocks/track_') and n.endswith('.json')]
            self.assertGreater(len(names),100)
            for name in names:
                original=json.loads(z.read(name)); actual=json.loads((base/name).read_text(encoding='utf8'))
                guard=actual.pop('neoforge:conditions')
                self.assertEqual([{'type':'neoforge:item_exists','item':'railways:'+Path(name).stem}],guard)
                self.assertEqual(original,actual,name)

    def test_animation_repairs_are_localized(self):
        builder.build_animation_patches()
        root=builder.OV/'config/paxi/resourcepacks/AtelierFrancais/assets'
        for name in ['elokosa','umvuthi']:
            text=(root/'mowziesmobs/animations'/f'{name}.animation.json').read_text(encoding='utf8')
            self.assertNotIn('NaN',text)
            with zipfile.ZipFile(next((builder.ROOT/'pack_stage/mods').glob('mowziesmobs-*.jar'))) as z:
                original=z.read(f'assets/mowziesmobs/animations/{name}.animation.json').decode('utf8')
            self.assertEqual(json.loads(original.replace('NaN','0')),json.loads(text))
        for name in ['babyskeleton','babyskeletondeamon','boneimp','scarletpersecutor']:
            d=json.loads((root/'born_in_chaos_v1/animations'/f'{name}.animation.json').read_text(encoding='utf8'))
            self.assertNotIn('"-"',json.dumps(d))
        child=json.loads((root/'crittersandcompanions/animations/entity/baby_snail.animation.json').read_text(encoding='utf8'))
        z=zipfile.ZipFile(next((builder.ROOT/'pack_stage/mods').glob('crittersandcompanions-*.jar')))
        adult=json.loads(z.read('assets/crittersandcompanions/animations/entity/snail.animation.json'))
        self.assertEqual(adult['animations']['sit'],child['animations']['sit'])
        previous=json.loads(z.read('assets/crittersandcompanions/animations/entity/baby_snail.animation.json'))
        previous['animations']['sit']=adult['animations']['sit']
        self.assertEqual(previous,child)

    def test_avocado_loot_fixes_only_misspelled_block(self):
        builder.build_integration_patches()
        name='data/pamhc2trees/loot_table/blocks/pamavocado.json'
        with zipfile.ZipFile(next((builder.ROOT/'pack_stage/mods').glob('pamhc2trees-*.jar'))) as z:
            text=z.read(name).decode('utf8')
        self.assertEqual(1,text.count('pamhc2trees:pamavacado'))
        original=json.loads(text.replace('pamhc2trees:pamavacado','pamhc2trees:pamavocado'))
        actual=json.loads((builder.OV/'config/paxi/datapacks/atelier_integrations'/name).read_text(encoding='utf8'))
        self.assertEqual(original,actual)

    def test_create_optional_loot_keeps_original_data(self):
        builder.build_integration_patches()
        names=['gem_cutter','affix_augmentor','brass_bookshelf','creative_bookshelf','ender_woven_bag','infuser']
        with zipfile.ZipFile(next((builder.ROOT/'pack_stage/mods').glob('create-enchantment-industry-*.jar'))) as z:
            for name in names:
                path=f'data/create_enchantment_industry/loot_table/blocks/{name}.json'
                original=json.loads(z.read(path))
                actual=json.loads((builder.OV/'config/paxi/datapacks/atelier_integrations'/path).read_text(encoding='utf8'))
                self.assertEqual([{'type':'neoforge:item_exists','item':'create_enchantment_industry:'+name}],actual.pop('neoforge:conditions'))
                self.assertEqual(original,actual)

    def test_legacy_loot_modifiers_keep_their_targets(self):
        builder.build_integration_patches()
        specs=[('expandeddelight-*.jar','expandeddelight',5),('MyNethersDelight-*.jar','mynethersdelight',2)]
        for pattern,namespace,expected in specs:
            with zipfile.ZipFile(next((builder.ROOT/'pack_stage/mods').glob(pattern))) as z:
                names=[n for n in z.namelist() if n.startswith(f'data/{namespace}/loot_modifiers/') and n.endswith('.json')
                       and json.loads(z.read(n)).get('type')=='farmersdelight:add_loot_table']
                self.assertEqual(expected,len(names))
                for name in names:
                    original=json.loads(z.read(name)); actual=json.loads((builder.OV/'config/paxi/datapacks/atelier_integrations'/name).read_text(encoding='utf8'))
                    original['table']=original.pop('lootTable')
                    self.assertEqual(original,actual,name)

if __name__=='__main__':unittest.main()
