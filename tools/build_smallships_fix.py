"""Add a targeted Small Ships unload fix to the existing 0BSD hot-air mod.

Original mod copyright and 0BSD license remain in its metadata. The included
Java source documents the additional mixin; the compiled class targets Java 21.
"""
import base64
import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE_SHA256 = 'f1bf36c1be7fd6393cc2001a9f8deb7751d7b51f1eabe2f05bdf91a32d36285c'
PATCHED_NAME = 'aeronauticshotairfix-1.1.1-atelier.1.jar'
CLASS_NAME = 'com/katzzotik/aeronauticshotairfix/mixin/SmallShipsConfigMixin.class'

def make_patched_jar(source: Path, destination: Path) -> None:
    source, destination = Path(source), Path(destination)
    if source.resolve() == destination.resolve(): raise ValueError('Source and destination must differ')
    if hashlib.sha256(source.read_bytes()).hexdigest() != BASE_SHA256:
        raise ValueError('Unexpected upstream hot-air-fix jar; review before patching')
    class_file=ROOT/'tools/hotfix/SmallShipsConfigMixin.class.b64'
    destination.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(source) as original, zipfile.ZipFile(destination,'w',zipfile.ZIP_DEFLATED) as patched:
        for entry in original.infolist():
            data=original.read(entry.filename)
            if entry.filename=='META-INF/neoforge.mods.toml':
                meta=data.decode('utf8')
                if meta.count('version="1.1.1"')!=1 or 'license="0BSD"' not in meta:
                    raise ValueError('Unexpected original mod metadata')
                meta=meta.replace('version="1.1.1"','version="1.1.1-atelier.1"',1)
                meta+='\n[[mixins]]\nconfig="atelier-smallships.mixins.json"\n'
                data=meta.encode('utf8')
            patched.writestr(entry,data)
        info=zipfile.ZipInfo(CLASS_NAME, (1980,1,1,0,0,0)); info.compress_type=zipfile.ZIP_DEFLATED
        patched.writestr(info,base64.b64decode(class_file.read_bytes()))
        config={'required':True,'minVersion':'0.8','package':'com.katzzotik.aeronauticshotairfix.mixin',
                'compatibilityLevel':'JAVA_21','mixins':['SmallShipsConfigMixin'],'injectors':{'defaultRequire':1}}
        info=zipfile.ZipInfo('atelier-smallships.mixins.json', (1980,1,1,0,0,0)); info.compress_type=zipfile.ZIP_DEFLATED
        patched.writestr(info,json.dumps(config,indent=2))
