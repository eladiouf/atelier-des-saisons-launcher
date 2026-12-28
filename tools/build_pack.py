#!/usr/bin/env python3
"""Télécharge et vérifie tous les fichiers du pack Atelier des Saisons.

Produit :
  - pack_stage/mods/*.jar                      (mods, uploadés en assets GitHub)
  - pack_overrides/shaderpacks/*.zip           (shaderpacks, dans le bundle overrides)
  - pack_overrides/config/paxi/resourcepacks/* (resource packs chargés par Paxi)
  - build/pack_meta.json                       (métadonnées pour publication / serveur)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STAGE = ROOT / "pack_stage"
OVERRIDES = ROOT / "pack_overrides"
BUILD = ROOT / "build"
UA = {"User-Agent": "AtelierDesSaisons-publisher/1.0 (+https://github.com/eladiouf/atelier-des-saisons-launcher)"}

CATEGORIES: dict[str, list[str]] = {
    "Create & technique": [
        "create-aeronautics", "create", "sable", "create-pipes-n-physics",
        "create-steam-n-rails-1.21.1", "copycats", "create-deco",
        "create-railways-navigator", "create-aeronautics-transmission-linkage",
        "create-aeronautics-encased-fluid-pipes", "create-aeronautics-toolgun",
        "create-central-kitchen", "create-dragons-plus", "create-integrated-farming",
        "slice-and-dice", "create-enchantment-industry",
    ],
    "Navigation & bateaux": ["small-ships", "fish-n-ships"],
    "Saisons": ["serene-seasons"],
    "Soif & survie": ["thirst-was-reclaimed", "thirst-canteen"],
    "Hands-On & immersion": [
        "handson-vanilla", "handson-delight", "handson-furniture", "handson-letsdo",
        "visual-workbench", "treechop", "sound-physics-remastered", "ambientsounds", "pf-neoforge",
        "presence-footsteps-x-sable", "falling-leaves-plus",
    ],
    "Agriculture & mobilier": [
        "farmers-delight", "pams-harvestcraft-2-trees", "lets-do-farm-charm", "lets-do-vinery",
        "lets-do-candlelight-farmcharm-compat", "lets-do-herbalbrews",
        "lets-do-bakery-farmcharm-compat", "lets-do-furniture",
    ],
    "Cuisine & gastronomie": [
        "cultural-delights", "rustic-delight", "ubes-delight", "my-nethers-delight",
        "enders-delight", "expanded-delight", "more-delight", "brewin-and-chewin",
        "cooking-for-blockheads",
    ],
    "Exploration & monde": [
        "terralith", "tectonic", "oh-the-biomes-weve-gone", "geophilic",
        "terralith-restoned", "incendium", "nullscape",
        "structory", "towns-and-towers", "explorify",
        "yungs-better-dungeons", "yungs-better-mineshafts", "yungs-better-strongholds",
        "yungs-better-desert-temples", "yungs-better-nether-fortresses",
        "yungs-better-ocean-monuments", "yungs-better-jungle-temples",
        "yungs-better-witch-huts", "natures-compass", "explorers-compass",
        "travelers-titles", "artifacts", "tree-giant",
    ],
    "Animaux & faune": [
        "naturalist", "critters-and-companions", "lets-do-wildernature",
        "hybrid-birds", "doggy-talents-next", "cozys-improved-cats",
    ],
    "Hostilité": [
        "borninchaos", "mutant-monsters", "illager-invasion", "creeper-overhaul",
        "mowzies-mobs", "deeperdarker", "friends-and-foes-forge", "aquamirae",
        "bossesrise",
    ],
    "Gear & combat": [
        "simply-swords", "better-combat", "immersive-armors", "advanced-netherite",
        "cosmetic-armor-reworked-forked",
    ],
    "Magie": ["irons-spells-n-spellbooks"],
    "Mobilité": ["parcool"],
    "Soins": ["ffbandage"],
    "Élevage": ["smart-feeding-troughs", "untitled-duck-mod"],
    "Mining": ["just-hammers", "veinminer", "veinminer-client", "create-ore-excavation", "spelunkery"],
    "Building & déco": [
        "macaws-bridges", "macaws-doors", "macaws-roofs", "macaws-windows",
        "macaws-trapdoors", "macaws-fences-and-walls", "macaws-paths-and-pavings",
        "chipped", "supplementaries", "framedblocks", "construction-wand-kots",
    ],
    "Villages & quotidien": [
        "guard-villagers", "villagersplus", "villager-names-serilum",
        "village-taverns", "bountiful", "chefs-delight", "open-parties-and-claims",
    ],
    "Parcours & quêtes": [],
    "Visuel & voix": [
        "simple-voice-chat", "iris", "colorwheel", "aeronautics-hot-air-fix",
        "entity-model-features", "entitytexturefeatures", "3dskinlayers",
        "not-enough-animations", "particle-rain", "visuality-forge",
        "wakes-reforged", "paxi", "chat-heads",
    ],
    "Confort & performance": [
        "inventory-profiles-next",
        "jei", "jade", "jade-addons-forge", "just-enough-effect-descriptions-jeed",
        "appleskin", "mouse-tweaks", "better-advancements", "polymorph", "controlling",
        "xaeros-minimap", "xaeros-world-map",
        "xaeros-minimap-world-map-waystones-compatibility-forge", "waystones",
        "sophisticated-backpacks", "sophisticated-storage", "toms-storage", "storagedrawers",
        "lootr", "leaves-be-gone", "corpse", "comforts", "carry-on",
        "sodium", "sodium-extra", "ferrite-core",
        "modernfix", "immediatelyfast", "entityculling", "clumps",
        "lithium", "noisium", "dynamic-fps", "moreculling",
        "structure-layout-optimizer", "badoptimizations",
    ],
}

# Mods ajoutés uniquement au pack serveur (jamais dans le client)
SERVER_ONLY: list[dict] = [
    {"slug": "servercore", "version": "1.5.19+1.21.1"},
    {"slug": "chunky", "version": "1.4.23"},
]

# Versions épinglées (quand la dernière publication n'est pas celle qu'on veut)
VERSION_OVERRIDES: dict[str, str] = {
    "create-steam-n-rails-1.21.1": "0.3.0-beta.2+neoforge-mc1.21.1",
    "create-railways-navigator": "0.10.1-beta+1.21.1-neoforge",
    "modernfix": "5.29.0+mc1.21.1",
    "simple-voice-chat": "neoforge-1.21.1-2.6.28",
    "iris": "1.8.14-beta.1+1.21.1-neoforge",
    "falling-leaves-plus": "21.1.2",
    "paxi": "1.21.1-NeoForge-5.1.3",
    "jei": "19.76.1.484",
    # Aquamirae 7.2.13 casse avec Fragmentum 5.5+/5.6 (NoSuchElementException au registre) : on reste sur 5.4.0
    "fragmentum": "5.4.0",
    # Faune & animaux (v1.2.0)
    "naturalist": "2.0.7+1.21.1-neoforge",
    "critters-and-companions": "2.7.1",
    "lets-do-wildernature": "1.1.9",  # dernière bêta (correctifs) ; 1.1.4 = dernière release
    "hybrid-birds": "mc1.21.1-1.3.4-neoforge",
    "doggy-talents-next": "1.19.3",
    "cozys-improved-cats": "2.3.0-NeoForge-1.21.1",
    "yacl": "3.8.2+1.21.1-neoforge",
    "hybrid-api": "mc1.21.1-1.2.1-neoforge",
    # Magie, soif, cuisine, parcours & bonus (v1.3.0)
    "irons-spells-n-spellbooks": "1.21.1-3.16.5",
    "curios": "9.6.1+1.21.1",
    "irons-lib": "1.21.1-2.5.0",
    "thirst-was-reclaimed": "1.21.1-3.1.0",
    "thirst-canteen": "1.21.1-3.7",
    "cultural-delights": "0.19.9-1.21.1",
    "rustic-delight": "1.7.1",
    "ubes-delight": "neoforge-1.21.1-0.4.16",
    "my-nethers-delight": "1.10.4.1",
    "enders-delight": "1.3.1",
    "expanded-delight": "0.1.4-neoforge",  # dernière bêta (pas de release)
    "more-delight": "26.05.20a-1.21-neoforge",
    "delight-lib": "26.05.18-1.21-neoforge",
    "brewin-and-chewin": "4.5.0+1.21.1-neoforge",
    "cooking-for-blockheads": "21.1.26+neoforge-1.21.1",
    "travelers-titles": "1.21.1-NeoForge-5.1.3",
    "better-advancements": "0.4.3.21",  # dernière bêta (pas de release)
    # Finition, multijoueur & navigation (v1.4.0)
    "polymorph": "1.1.0+1.21.1",
    "lootr": "1.21.1-1.11.38.128",
    "sophisticated-storage": "1.21.1-1.6.31.2284",
    "untitled-duck-mod": "2.0.0-neoforge+1.21.1",
    "inventory-profiles-next": "neoforge-1.21.1-2.2.5",
    "libipn": "neoforge-1.21.1-6.6.3",
    "just-hammers": "21.1.0",
    "parcool": "1.21.1-4.0.2.0",
    "dirigo": "1.21.1-1.3.0",
    "ffbandage": "0.2.1+1.21.1-neoforge",
    "smart-feeding-troughs": "1.21.1-1.2.0",
    "storagedrawers": "1.21.1-13.9.2",
    "toms-storage": "1.21-2.4.2",
    "controlling": "19.0.7",
    "searchables": "1.0.2",
    "just-enough-effect-descriptions-jeed": "1.21-2.3.6",
    "leaves-be-gone": "v21.1.1-1.21.1-NeoForge",
    "chat-heads": "0.15.7",
    "open-parties-and-claims": "neoforge-1.21.1-0.34.1",  # dernière bêta (pas de release)
    "cosmetic-armor-reworked-forked": "1.21.1-0.0.4",
    "slice-and-dice": "4.3.4",
    "create-enchantment-industry": "2.4.2",
    "artifacts": "13.2.5",
    "visual-workbench": "21.1.2",
    "small-ships": "2.0.2-neoforge-1.21.1",
    "fish-n-ships": "mc1.21.1-1.1.2-neoforge",
    # Forêts & vergers (v1.5.0)
    "treechop": "0.19.3",
    "tree-giant": "2.0.1",
    "pams-harvestcraft-2-trees": "1.0.4",
    # Bosses finaux (v1.10.0)
    "bossesrise": "2.1.2",
}

# Mods CurseForge uniquement (pas présents sur Modrinth)
CURSEFORGE_MODS: list[dict] = [
    {
        "slug": "malisisdoorsreborn",
        "title": "MalisisDoors Reborn",
        "version": "1.0.14",
        "filename": "malisisdoorsreborn-neoforge-1.21.1-1.0.14.jar",
        "url": "https://mediafilez.forgecdn.net/files/8896/122/malisisdoorsreborn-neoforge-1.21.1-1.0.14.jar",
        "size": 4569532,
        "category": "Building & decoration",
    },
    {
        "slug": "solcarrot",
        "title": "Spice of Life: Carrot Edition",
        "version": "1.16.6",
        "filename": "solcarrot-1.21.1-1.16.6.jar",
        "url": "https://mediafilez.forgecdn.net/files/7374/98/solcarrot-1.21.1-1.16.6.jar",
        "size": 105355,
        "category": "Agriculture & mobilier",
    },
    {
        "slug": "refurbished-furniture",
        "title": "MrCrayfish's Furniture Mod: Refurbished",
        "version": "1.0.22",
        "filename": "refurbished_furniture-neoforge-1.21.1-1.0.22.jar",
        "url": "https://mediafilez.forgecdn.net/files/7473/565/refurbished_furniture-neoforge-1.21.1-1.0.22.jar",
        "size": 7133477,
        "category": "Agriculture & mobilier",
        "required_by": [],
    },
    {
        "slug": "framework",
        "title": "Framework",
        "version": "0.13.11",
        "filename": "framework-neoforge-1.21.1-0.13.11.jar",
        "url": "https://mediafilez.forgecdn.net/files/7530/361/framework-neoforge-1.21.1-0.13.11.jar",
        "size": 0,  # vérifiée au téléchargement
        "category": "Bibliothèques",
        "required_by": ["Refurbished Furniture"],
    },
    {
        "slug": "hands-on-fishing",
        "title": "Hands-On Fishing",
        "version": "1.2.0",
        "filename": "handson_fishing-neoforge-1.21.1-1.2.0.jar",
        "url": "https://mediafilez.forgecdn.net/files/10542/838/handson_fishing-neoforge-1.21.1-1.2.0.jar",
        "size": 1640185,
        "category": "Hands-On & immersion",
        "required_by": [],
    },
]

# Bibliothèques dont la dépendance n'est pas déclarée côté Modrinth
MANUAL_LIBS: list[dict] = [
    {"slug": "dirigo", "version": "1.21.1-1.3.0", "reason": "Smart Feeding Troughs"},
    {"slug": "dragonlib", "version": "3.1.1+1.21.1-neoforge", "reason": "Create Railways Navigator"},
    {"slug": "kambrik", "version": "8.0.0-beta.2", "reason": "Bountiful"},
]

SHADER_AND_RESOURCE_PACKS: list[dict] = [
    {
        "kind": "shaderpack",
        "project": "complementary-reimagined",
        "title": "Complementary Shaders - Reimagined",
        "version": "r5.10.1",
        "filename": "ComplementaryReimagined_r5.10.1.zip",
    },
    {
        "kind": "shaderpack",
        "project": "i-like-vanilla",
        "title": "I Like Vanilla",
        "version": "v1.5.0b",
        "filename": "I Like Vanilla v1.5.0b.zip",
    },
    {
        "kind": "resourcepack",
        "project": "fresh-animations",
        "title": "Fresh Animations",
        "version": "1.11.2",
        "filename": "FreshAnimations_v1.11.2_1.20+.zip",
    },
]


def log(*a):
    print(*a, flush=True)


class Http:
    def __init__(self):
        self._cache: dict[str, object] = {}

    def get(self, url: str, *, raw: bool = False, retries: int = 5, timeout: int = 120, headers: dict | None = None):
        last = None
        for attempt in range(retries):
            try:
                req = urllib.request.Request(url, headers={**UA, **(headers or {})})
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    data = r.read()
                if raw:
                    return data
                try:
                    return json.loads(data)
                except Exception:
                    return data
            except Exception as e:  # noqa: BLE001
                last = e
                time.sleep(1.5 * (attempt + 1))
        raise RuntimeError(f"GET {url} échoué: {last}")

    def json(self, url: str):
        if url not in self._cache:
            self._cache[url] = self.get(url)
        return self._cache[url]


HTTP = Http()


def project(ident: str) -> dict:
    try:
        return HTTP.json(f"https://api.modrinth.com/v2/project/{ident}")
    except Exception as e:  # noqa: BLE001
        return {"error": str(e), "title": ident, "slug": ident}


def versions(slug: str) -> list[dict]:
    q = urllib.parse.urlencode({"game_versions": json.dumps(["1.21.1"]), "loaders": json.dumps(["neoforge"])})
    return HTTP.json(f"https://api.modrinth.com/v2/project/{slug}/version?{q}")


def choose_version(slug: str, versions_list: list[dict], explicit: str | None = None) -> dict:
    if explicit:
        for v in versions_list:
            if v["version_number"] == explicit:
                return v
        raise RuntimeError(f"Version {explicit!r} introuvable pour {slug}")
    rel = [v for v in versions_list if v.get("version_type") == "release"]
    if rel:
        return rel[0]
    return versions_list[0]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def sha1_file(path: Path) -> str:
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def sha512_file(path: Path) -> str:
    h = hashlib.sha512()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def valid_zip(path: Path) -> bool:
    try:
        with zipfile.ZipFile(path) as z:
            return z.testzip() is None
    except Exception:  # noqa: BLE001
        return False


def download_verified(url: str, dest: Path, *, size: int | None = None, sha1: str | None = None,
                      sha512: str | None = None, retries: int = 4) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)

    def ok() -> bool:
        if not dest.is_file():
            return False
        if size and dest.stat().st_size != size:
            return False
        if sha1 and sha1_file(dest).lower() != sha1.lower():
            return False
        if sha512 and sha512_file(dest).lower() != sha512.lower():
            return False
        return valid_zip(dest)

    if ok():
        return
    last = None
    part = dest.with_name(dest.name + ".part")
    for attempt in range(retries):
        try:
            log(f"  ↓ {dest.name} ({size/1048576:.1f} Mo)" if size else f"  ↓ {dest.name}")
            data = HTTP.get(url, raw=True, timeout=600)
            part.write_bytes(data)
            if size and part.stat().st_size != size:
                raise RuntimeError(f"taille {part.stat().st_size} != {size}")
            if sha1 and sha1_file(part).lower() != sha1.lower():
                raise RuntimeError("SHA-1 incorrect")
            if sha512 and sha512_file(part).lower() != sha512.lower():
                raise RuntimeError("SHA-512 incorrect")
            if not valid_zip(part):
                raise RuntimeError("archive ZIP/JAR invalide")
            os.replace(part, dest)
            return
        except Exception as e:  # noqa: BLE001
            last = e
            try:
                part.unlink(missing_ok=True)
            except OSError:
                pass
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"Téléchargement de {dest.name} impossible: {last}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Télécharge et vérifie les fichiers du pack.")
    ap.add_argument(
        "--reuse-existing", action="store_true",
        help="Réutilise les versions de build/pack_meta.json quand le jar local correspond (build reproductible).",
    )
    args = ap.parse_args()

    (STAGE / "mods").mkdir(parents=True, exist_ok=True)
    (OVERRIDES / "shaderpacks").mkdir(parents=True, exist_ok=True)
    (OVERRIDES / "config" / "paxi" / "resourcepacks").mkdir(parents=True, exist_ok=True)
    BUILD.mkdir(parents=True, exist_ok=True)

    previous: dict[str, dict] = {}
    if args.reuse_existing and (BUILD / "pack_meta.json").is_file():
        try:
            prev_meta = json.loads((BUILD / "pack_meta.json").read_text(encoding="utf-8"))
            previous = {m["slug"]: m for m in prev_meta.get("mods", []) if m.get("slug")}
            log(f"Mode reproductible: {len(previous)} mods connus dans build/pack_meta.json")
        except Exception as e:  # noqa: BLE001
            log(f"  ! pack_meta.json précédent illisible ({e}), résolution en ligne")

    root_to_cat: dict[str, str] = {}
    for cat, slugs in CATEGORIES.items():
        for s in slugs:
            root_to_cat[s] = cat
    manual_by_slug = {m["slug"]: m for m in MANUAL_LIBS}

    selected: dict[str, dict] = {}
    auto_notes: dict[str, list[str]] = {}

    if previous:
        reused = 0
        for slug, prev in previous.items():
            if prev.get("source") not in ("modrinth", "atelier-0bsd"):
                continue
            staged = STAGE / "mods" / prev.get("filename", "")
            if not (prev.get("filename") and staged.is_file()
                    and staged.stat().st_size == prev.get("size")
                    and sha256_file(staged) == prev.get("sha256")):
                continue
            entry = {k: v for k, v in prev.items() if k not in ("manual_reason", "required_by")}
            if slug in root_to_cat:
                entry["category"] = root_to_cat[slug]
            if slug in manual_by_slug:
                entry["manual_reason"] = manual_by_slug[slug]["reason"]
            entry["_reused"] = True
            selected[slug] = entry
            reused += 1
        log(f"  {reused} mods réutilisés depuis build/pack_meta.json")

    def resolve(slug: str, parent: str | None = None):
        if slug in selected:
            if parent and slug not in root_to_cat:
                auto_notes.setdefault(slug, [])
                if parent not in auto_notes[slug]:
                    auto_notes[slug].append(parent)
            return
        prev = previous.get(slug)
        if prev and prev.get("filename"):
            staged = STAGE / "mods" / prev["filename"]
            if (staged.is_file() and staged.stat().st_size == prev.get("size")
                    and sha256_file(staged) == prev.get("sha256")):
                entry = {k: v for k, v in prev.items() if k not in ("manual_reason", "required_by")}
                if slug in root_to_cat:
                    entry["category"] = root_to_cat[slug]
                if slug in manual_by_slug:
                    entry["manual_reason"] = manual_by_slug[slug]["reason"]
                entry["_reused"] = True
                selected[slug] = entry
                if parent and slug not in root_to_cat:
                    auto_notes.setdefault(slug, [])
                    if parent not in auto_notes[slug]:
                        auto_notes[slug].append(parent)
                return
            log(f"  ↻ {slug}: jar local absent ou modifié, résolution de la version {prev.get('version')}")
        p = project(slug)
        if "error" in p:
            raise RuntimeError(f"Projet Modrinth introuvable: {slug} ({p['error']})")
        vs = versions(slug)
        if not vs:
            raise RuntimeError(f"Aucune version 1.21.1 NeoForge pour {slug}")
        prev_version = prev.get("version") if prev and prev.get("source") == "modrinth" else None
        explicit = VERSION_OVERRIDES.get(slug) or (manual_by_slug.get(slug) or {}).get("version") or prev_version
        v = choose_version(slug, vs, explicit)
        f = next((x for x in v["files"] if x.get("primary")), v["files"][0])
        cat = root_to_cat.get(slug, "Bibliothèques")
        selected[slug] = {
            "slug": slug,
            "project_id": p["id"],
            "title": p["title"],
            "version": v["version_number"],
            "version_type": v.get("version_type"),
            "date": (v.get("date_published") or "")[:10],
            "category": cat,
            "source": "modrinth",
            "url": f["url"],
            "filename": f["filename"],
            "size": f["size"],
            "hashes": f.get("hashes", {}),
            "client_side": p.get("client_side"),
            "server_side": p.get("server_side"),
        }
        if slug in manual_by_slug:
            selected[slug]["manual_reason"] = manual_by_slug[slug]["reason"]
        if parent and slug not in root_to_cat:
            auto_notes.setdefault(slug, []).append(parent)
        for d in v.get("dependencies", []):
            if d.get("dependency_type") != "required":
                continue
            pid = d.get("project_id")
            if not pid and d.get("version_id"):
                try:
                    pid = HTTP.json(f"https://api.modrinth.com/v2/version/{d['version_id']}").get("project_id")
                except Exception:  # noqa: BLE001
                    pid = None
            if not pid:
                continue
            dp = project(pid)
            if "error" in dp:
                raise RuntimeError(f"Dépendance introuvable de {slug}: {pid}")
            dslug = dp["slug"]
            if dslug in ("neoforge", "minecraft", "forge", "fabricloader"):
                continue
            resolve(dslug, parent=slug)
            if dslug not in root_to_cat:
                auto_notes.setdefault(dslug, [])
                if slug not in auto_notes[dslug]:
                    auto_notes[dslug].append(slug)

    for cat, slugs in CATEGORIES.items():
        for slug in slugs:
            resolve(slug)
    for m in MANUAL_LIBS:
        resolve(m["slug"])

    # Mods CurseForge
    for m in CURSEFORGE_MODS:
        if m["filename"] in {e["filename"] for e in selected.values()}:
            continue
        p = project(m["slug"]) if m["slug"] != "framework" else {"error": "cf-only"}
        selected[f"cf:{m['slug']}"] = {
            "slug": m["slug"],
            "project_id": None,
            "title": m["title"],
            "version": m["version"],
            "version_type": "release",
            "date": "",
            "category": m["category"],
            "source": "curseforge",
            "url": m["url"],
            "filename": m["filename"],
            "size": m["size"],
            "hashes": {},
            "client_side": "required",
            "server_side": "required",
            "required_by": m.get("required_by", []),
        }

    # FTB's official Maven artifacts are not available through Modrinth.
    ftb_releases = [
        ("ftb-quests", "2101.1.42", 1748879, "e458a70ce2eae777a406ace7775b05b4e49881a914e7680be70dc598548240ec117ef255035f5b9fa4742cd106d91c41737078a0265f34683b7603c95f80c709"),
        ("ftb-library", "2101.1.41", 1709635, "aa924709204103a4bd60186e463d0172448c8f4806eb8799bf6facb80d98e9987581df50865033c9e7423d495836509e2b9ef7a9e5800480e0c02d3d4218820c"),
        ("ftb-teams", "2101.1.9", 291847, "f1542136eb2c857c9f278a2fe5b605186f2e1307c1b217812ed3f677b9ef5af01d86cb8269a5ce039325312f7d3f5d2ccb94c364a5aea52c28455de86e1cff9d"),
    ]
    for slug, version, size, sha512 in ftb_releases:
        artifact = f"{slug}-neoforge"
        filename = f"{artifact}-{version}.jar"
        selected[f"ftb:{slug}"] = {
            "slug": slug, "project_id": None, "title": slug,
            "version": version, "version_type": "release", "date": "",
            "category": "Parcours & quêtes" if slug == "ftb-quests" else "Bibliothèques",
            "source": "ftb-maven", "filename": filename, "size": size,
            "url": f"https://maven.ftb.dev/releases/dev/ftb/mods/{artifact}/{version}/{filename}",
            "hashes": {"sha512": sha512}, "client_side": "required", "server_side": "required",
        }
    log(f"Résolution terminée: {len(selected)} mods")

    # Téléchargement des mods
    manifest_entries: list[dict] = []
    meta_mods: list[dict] = []
    for key in sorted(selected.keys(), key=lambda k: selected[k]["filename"].lower()):
        e = selected[key]
        dest = STAGE / "mods" / e["filename"]
        if not e.get("_reused"):
            hashes = e.get("hashes") or {}
            download_verified(
                e["url"], dest,
                size=e["size"] or None,
                sha1=hashes.get("sha1"),
                sha512=hashes.get("sha512"),
            )
            if e["slug"] == "aeronautics-hot-air-fix":
                from build_smallships_fix import PATCHED_NAME, make_patched_jar
                patched = STAGE / "mods" / PATCHED_NAME
                make_patched_jar(dest, patched)
                upstream = BUILD / "upstream" / dest.name
                upstream.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(dest, upstream)
                dest = patched
                e["filename"] = PATCHED_NAME
                e["version"] = "1.1.1-atelier.1"
                e["source"] = "atelier-0bsd"
        sha = sha256_file(dest)
        size = dest.stat().st_size
        # Renseigne la taille réelle (utile pour Framework)
        e["size"] = size
        e["sha256"] = sha
        meta_mods.append({k: v for k, v in e.items() if k not in ("hashes", "_reused")})
        manifest_entries.append({
            "path": f"mods/{e['filename']}",
            "size": size,
            "sha256": sha,
            "filename": e["filename"],
        })

    # Nettoie les anciens jars qui ne font plus partie du pack
    expected_names = {e["filename"] for e in selected.values()}
    for old in (STAGE / "mods").iterdir():
        if old.is_file() and old.name not in expected_names:
            log(f"  - retrait ancien fichier: {old.name}")
            old.unlink(missing_ok=True)

    # Shaderpacks et resource packs
    meta_packs: list[dict] = []
    for spec in SHADER_AND_RESOURCE_PACKS:
        q = urllib.parse.urlencode({"game_versions": json.dumps(["1.21.1"])})
        vs = HTTP.json(f"https://api.modrinth.com/v2/project/{spec['project']}/version?{q}")
        v = next((x for x in vs if x["version_number"] == spec["version"]), None)
        if not v:
            raise RuntimeError(f"Version {spec['version']} introuvable pour {spec['project']} (dispo: {[x['version_number'] for x in vs[:6]]})")
        f = next((x for x in v["files"] if x.get("primary")), v["files"][0])
        if spec["kind"] == "shaderpack":
            dest = OVERRIDES / "shaderpacks" / spec["filename"]
        else:
            dest = OVERRIDES / "config" / "paxi" / "resourcepacks" / spec["filename"]
        hashes = f.get("hashes", {})
        download_verified(f["url"], dest, size=f["size"], sha1=hashes.get("sha1"), sha512=hashes.get("sha512"))
        meta_packs.append({
            **spec,
            "size": dest.stat().st_size,
            "sha256": sha256_file(dest),
            "url": f["url"],
            "rel": str(dest.relative_to(OVERRIDES)).replace("\\", "/"),
        })

    # Mods réservés au serveur (ServerCore, Chunky) : téléchargés à part, hors manifeste client
    server_only_meta: list[dict] = []
    so_dir = STAGE / "server_only"
    so_dir.mkdir(parents=True, exist_ok=True)
    for spec in SERVER_ONLY:
        p = project(spec["slug"])
        vs = versions(spec["slug"])
        v = choose_version(spec["slug"], vs, spec.get("version"))
        f = next((x for x in v["files"] if x.get("primary")), v["files"][0])
        dest = so_dir / f["filename"]
        hashes = f.get("hashes", {})
        download_verified(f["url"], dest, size=f["size"], sha1=hashes.get("sha1"), sha512=hashes.get("sha512"))
        server_only_meta.append({
            "slug": spec["slug"], "title": p["title"], "version": v["version_number"],
            "filename": f["filename"], "size": dest.stat().st_size, "sha256": sha256_file(dest),
        })

    # Métadonnées
    by_cat: dict[str, int] = {}
    for m in meta_mods:
        by_cat[m["category"]] = by_cat.get(m["category"], 0) + 1
    meta = {
        "name": "Atelier des Saisons",
        "minecraft": "1.21.1",
        "neoforge": "21.1.268",
        "mod_count": len(meta_mods),
        "library_count": by_cat.get("Bibliothèques", 0),
        "content_count": len(meta_mods) - by_cat.get("Bibliothèques", 0),
        "by_category": by_cat,
        "total_mod_bytes": sum(m["size"] for m in meta_mods),
        "mods": meta_mods,
        "packs": meta_packs,
        "manifest_files": manifest_entries,
        "server_only": server_only_meta,
    }
    (BUILD / "pack_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    log(f"Terminé: {meta['mod_count']} mods ({meta['content_count']} contenus + {meta['library_count']} bibliothèques), "
        f"{meta['total_mod_bytes']/1048576:.1f} Mo")
    log("Catégories:", json.dumps(by_cat, ensure_ascii=False))
    auto_libs = sorted(k for k in selected if k not in root_to_cat and not k.startswith("cf:") and not selected[k].get("manual_reason"))
    log("Bibliothèques auto:", ", ".join(f"{selected[k]['title']} ({selected[k]['version']})" for k in auto_libs))
    missing_manual = [k for k in manual_by_slug if k not in selected]
    if missing_manual:
        log("ATTENTION bibliothèques manuelles non résolues:", missing_manual)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001
        log("ERREUR:", e)
        sys.exit(1)
