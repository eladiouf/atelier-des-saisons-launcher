import json
import unittest
from pathlib import Path
import build_overrides as builder

class RecipeRepairTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        builder.build_recipe_repairs()
        cls.root=builder.OV/'config/paxi/datapacks/atelier_recettes/data'

    def test_pizza_accepts_shared_dough_and_keeps_original_output(self):
        recipe=json.loads((self.root/'brewinandchewin/recipe/pizza_from_dough.json').read_text(encoding='utf8'))
        dough=json.loads((self.root/'c/tags/item/foods/dough.json').read_text(encoding='utf8'))
        self.assertEqual({'tag':'c:foods/dough'},recipe['ingredients'][0])
        self.assertIn('farmersdelight:wheat_dough',dough['values'])
        self.assertEqual('brewinandchewin:pizza',recipe['result']['id'])
        self.assertEqual(5,len(recipe['ingredients']))

    def test_melon_juice_stays_disabled_in_favour_of_juicer(self):
        for path in ['farmersdelight/recipe/melon_juice.json',
                     'farmersrespite/recipe/brewing/melon_juice_from_water.json']:
            with self.subTest(path=path):
                data=json.loads((self.root/path).read_text(encoding='utf8'))
                self.assertEqual([{'type':'neoforge:false'}],data['neoforge:conditions'])

if __name__=='__main__':unittest.main()
