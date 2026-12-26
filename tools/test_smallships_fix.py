import hashlib,json,tempfile,unittest,zipfile
from pathlib import Path
import build_smallships_fix as fix

class SmallShipsFixTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (fix.ROOT/'build').mkdir(exist_ok=True)

    def test_patch_preserves_original_and_declares_mixin(self):
        base=fix.ROOT/'pack_stage/mods/aeronauticshotairfix-1.1.1.jar'
        if not base.exists(): base=fix.ROOT/'build/upstream/aeronauticshotairfix-1.1.1.jar'
        before=hashlib.sha256(base.read_bytes()).hexdigest()
        with tempfile.TemporaryDirectory(dir=fix.ROOT/'build') as d:
            out=Path(d)/'patched.jar'
            fix.make_patched_jar(base,out)
            with zipfile.ZipFile(out) as z:
                self.assertIn('com/katzzotik/aeronauticshotairfix/mixin/SmallShipsConfigMixin.class',z.namelist())
                config=json.loads(z.read('atelier-smallships.mixins.json'))
                self.assertEqual(['SmallShipsConfigMixin'],config['mixins'])
                meta=z.read('META-INF/neoforge.mods.toml').decode()
                self.assertIn('license="0BSD"',meta)
                self.assertIn('config="atelier-smallships.mixins.json"',meta)
            self.assertEqual(before,hashlib.sha256(base.read_bytes()).hexdigest())

    def test_rejects_unexpected_source(self):
        with tempfile.TemporaryDirectory(dir=fix.ROOT/'build') as d:
            base=Path(d)/'bad.jar';base.write_bytes(b'not original')
            with self.assertRaises(ValueError):fix.make_patched_jar(base,Path(d)/'out.jar')

if __name__=='__main__':unittest.main()
