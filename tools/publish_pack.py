#!/usr/bin/env python3
"""Publie les ressources du pack Atelier des Saisons sur GitHub Releases.

Prérequis :
  - python tools/build_pack.py      (télécharge pack_stage/mods, shaderpacks, packs)
  - python tools/build_overrides.py (génère configs, datapack Paxi, corrections FR)

Usage :
  python tools/publish_pack.py [--release pack-v1] [--workers 5] [--skip-upload]
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
import re
import subprocess
import threading
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

import requests

DEFAULT_REPO = "eladiouf/atelier-des-saisons-launcher"
DEFAULT_RELEASE = "pack-v1"
UPSTREAM_MODS = {"bossesrise", "inventory-profiles-next", "libipn", "just-hammers", "malisisdoorsreborn", "dirigo", "parcool", "storagedrawers", "solcarrot", "smart-feeding-troughs", "untitled-duck-mod", "ffbandage"}
PACK_NAME = "Atelier des Saisons"
PACK_VERSION = "1.10.0"
PACK_MC = "1.21.1"
PACK_NEOFORGE = "21.1.268"
MANIFEST_URL_TEMPLATE = "https://github.com/{repo}/releases/download/{tag}/{asset}"
OVERRIDES_DIRS = ["config", "defaultconfigs", "defaultoptions", "essential", "kubejs", "resourcepacks", "shaderpacks"]


def log(*a):
    print(*a, flush=True)


def find_token() -> str:
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if tok:
        return tok.strip()
    try:
        p = subprocess.run(
            [r"C:\Program Files\Git\bin\bash.exe", "-lc", "printf 'protocol=https\\nhost=github.com\\n\\n' | git credential fill"],
            capture_output=True, text=True, timeout=30,
        )
        cred = dict(line.split("=", 1) for line in p.stdout.splitlines() if "=" in line)
        if cred.get("password"):
            return cred["password"].strip()
    except Exception as e:  # noqa: BLE001
        log("Impossible de lire le credential Git:", e)
    raise SystemExit("Token GitHub introuvable. Définis GITHUB_TOKEN.")


def sha256_file(path: str | os.PathLike, bufsize: int = 1024 * 1024) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(bufsize)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def safe_asset_name(index: int, filename: str) -> str:
    safe = re.sub(r"[^A-Za-z0-9._-]+", "_", filename).strip("._-")
    stem, ext = os.path.splitext(safe)
    if len(safe) > 80:
        stem = stem[: max(1, 80 - len(ext))]
        safe = stem + ext
    return f"ads_{index:04d}_{safe}"


class GitHub:
    def __init__(self, token: str, repo: str):
        self.repo = repo
        self.s = requests.Session()
        self.s.headers.update({
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "atelier-des-saisons-publisher",
        })

    def request(self, method: str, url: str, *, retries: int = 5, **kw):
        last = None
        timeout = kw.pop("timeout", (20, 180))
        for attempt in range(retries):
            try:
                r = self.s.request(method, url, timeout=timeout, **kw)
                if r.status_code in (403, 429) and attempt < retries - 1:
                    wait = int(r.headers.get("Retry-After") or (5 * (attempt + 1)))
                    log(f"  rate-limit {r.status_code}, attente {wait}s...")
                    time.sleep(min(wait, 60))
                    continue
                if r.status_code >= 500 and attempt < retries - 1:
                    time.sleep(2 * (attempt + 1))
                    continue
                return r
            except requests.RequestException as e:
                last = e
                time.sleep(2 * (attempt + 1))
        if last:
            raise last
        return r

    def api(self, method: str, path: str, **kw):
        return self.request(method, f"https://api.github.com{path}", **kw)

    def ensure_release(self, tag: str, name: str, body: str) -> dict:
        r = self.api("GET", f"/repos/{self.repo}/releases/tags/{quote(tag)}")
        if r.status_code == 200:
            return r.json()
        if r.status_code != 404:
            raise RuntimeError(f"GET release {tag}: {r.status_code} {r.text[:300]}")
        r = self.api("POST", f"/repos/{self.repo}/releases", json={
            "tag_name": tag,
            "target_commitish": "main",
            "name": name,
            "body": body,
            "draft": False,
            "prerelease": False,
        })
        if r.status_code not in (200, 201):
            raise RuntimeError(f"POST release {tag}: {r.status_code} {r.text[:500]}")
        return r.json()

    def list_assets(self, release_id: int) -> dict[str, dict]:
        assets: dict[str, dict] = {}
        page = 1
        while True:
            r = self.api("GET", f"/repos/{self.repo}/releases/{release_id}/assets?per_page=100&page={page}")
            if r.status_code != 200:
                raise RuntimeError(f"list assets: {r.status_code} {r.text[:300]}")
            batch = r.json()
            if not batch:
                break
            for a in batch:
                assets[a["name"]] = a
            if len(batch) < 100:
                break
            page += 1
        return assets

    def delete_asset(self, asset_id: int):
        r = self.api("DELETE", f"/repos/{self.repo}/releases/assets/{asset_id}")
        if r.status_code not in (204, 404):
            raise RuntimeError(f"delete asset {asset_id}: {r.status_code} {r.text[:200]}")

    def upload_asset(self, release_id: int, asset_name: str, file_path: str, label: str | None = None) -> dict:
        q = f"name={quote(asset_name)}"
        if label:
            q += f"&label={quote(label)}"
        url = f"https://uploads.github.com/repos/{self.repo}/releases/{release_id}/assets?{q}"
        last = None
        for attempt in range(5):
            try:
                with open(file_path, "rb") as fh:
                    r = self.s.post(url, data=fh, headers={"Content-Type": "application/octet-stream"}, timeout=(30, 900))
                if r.status_code in (200, 201):
                    return r.json()
                if r.status_code == 422 and "already_exists" in r.text:
                    raise FileExistsError(asset_name)
                last = f"HTTP {r.status_code}: {r.text[:300]}"
                if r.status_code in (403, 429):
                    time.sleep(int(r.headers.get("Retry-After") or 10 * (attempt + 1)))
                elif r.status_code >= 500:
                    time.sleep(3 * (attempt + 1))
                else:
                    break
            except requests.RequestException as e:
                last = repr(e)
                time.sleep(3 * (attempt + 1))
        raise RuntimeError(f"upload {asset_name} échoué: {last}")


def build_overrides_zip(overrides_dir: Path, out_zip: Path) -> tuple[str, int, int]:
    count = 0
    t0 = time.time()
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for top in OVERRIDES_DIRS:
            base = overrides_dir / top
            if not base.exists():
                continue
            for root, dirs, files in os.walk(base):
                dirs.sort()
                files.sort()
                for fn in files:
                    full = Path(root) / fn
                    arc = full.relative_to(overrides_dir).as_posix()
                    zf.write(full, arc)
                    count += 1
    size = out_zip.stat().st_size
    sha = sha256_file(out_zip)
    log(f"overrides.zip: {count} fichiers, {size/1048576:.2f} MB, sha256={sha[:12]} ({time.time()-t0:.1f}s)")
    return sha, size, count


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=DEFAULT_REPO)
    ap.add_argument("--release", default=f"v{PACK_VERSION}")
    ap.add_argument("--project-dir", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--skip-upload", action="store_true")
    ap.add_argument("--no-manifest", action="store_true", help="Ne réécrit pas pack/manifest.json (test)")
    args = ap.parse_args()

    project = Path(args.project_dir)
    build_dir = project / "build"
    overrides_dir = project / "pack_overrides"
    meta = json.loads((build_dir / "pack_meta.json").read_text(encoding="utf-8"))
    mods = meta["mods"]
    tag = args.release
    repo = args.repo
    log(f"Dépôt: {repo} | Release: {tag} | {len(mods)} mods")

    gh = GitHub(find_token(), repo)
    state_path = build_dir / "publish_state.json"

    # Réutilise les noms d'assets existants (manifeste précédent) pour ne pas réuploader
    # les mods inchangés quand l'ordre alphabétique change.
    prev_assets: dict[str, str] = {}
    prev_entries: dict[str, dict] = {}
    prev_idx = 0
    prev_manifest_path = project / "pack" / "manifest.json"
    if prev_manifest_path.is_file():
        try:
            prev = json.loads(prev_manifest_path.read_text(encoding="utf-8"))
            for e in prev.get("files") or []:
                if e.get("path") and e.get("asset"):
                    prev_entries[e["path"]] = e
                    prev_assets[e["path"]] = e["asset"]
                    m = re.match(r"ads_(\d+)_", e["asset"])
                    if m:
                        prev_idx = max(prev_idx, int(m.group(1)))
        except Exception:  # noqa: BLE001
            pass
    used_names = set(prev_assets.values())
    next_idx = prev_idx + 1

    def asset_for(rel_path: str, filename: str) -> str:
        nonlocal next_idx
        old = prev_assets.get(rel_path)
        if old:
            return old
        while True:
            cand = safe_asset_name(next_idx, filename)
            next_idx += 1
            if cand not in used_names:
                used_names.add(cand)
                return cand

    # 1) Bundle overrides
    ov_tmp = build_dir / "overrides_build.zip"
    ov_sha, ov_size, ov_count = build_overrides_zip(overrides_dir, ov_tmp)
    ov_asset = f"ads_overrides_{ov_sha[:12]}.zip"
    ov_zip_path = build_dir / ov_asset
    if ov_zip_path.exists():
        ov_zip_path.unlink()
    ov_tmp.replace(ov_zip_path)

    # 2) Release + upload
    release_id = 0
    if not args.skip_upload:
        rel_obj = gh.ensure_release(
            tag,
            f"{PACK_NAME} — Pack v{PACK_VERSION} (ressources)",
            f"Ressources du modpack **{PACK_NAME}** (Minecraft {PACK_MC} / NeoForge {PACK_NEOFORGE}) utilisées par "
            f"l'installateur et l'updater.\n\n"
            f"- {meta['mod_count']} mods ({meta['content_count']} contenus + {meta['library_count']} bibliothèques)\n"
            f"- Shaders, resource packs, configurations, datapacks `atelier_compat` et `atelier_minerais` (minerais ×3) et corrections françaises\n"
            "- Le pack serveur sera mis à jour séparément.\n\n"
            "Chaque fichier est vérifié par SHA-256 via `pack/manifest.json`.",
        )
        release_id = rel_obj["id"]
        existing = gh.list_assets(release_id)

        entries_for_upload = []
        for m in sorted(mods, key=lambda x: x["filename"].lower()):
            src = project / "pack_stage" / "mods" / m["filename"]
            if not src.is_file():
                raise SystemExit(f"Fichier manquant: {src}")
            rel_path = f"mods/{m['filename']}"
            if m["slug"] in UPSTREAM_MODS:
                entries_for_upload.append({
                    "path": rel_path, "size": src.stat().st_size,
                    "sha256": sha256_file(src), "url": m["url"],
                })
                continue
            if m.get("source") == "ftb-maven":
                artifact = m["slug"] + "-neoforge"
                entries_for_upload.append({
                    "path": rel_path, "size": src.stat().st_size,
                    "sha256": sha256_file(src), "source": str(src),
                    "url": f"https://maven.ftb.dev/releases/dev/ftb/mods/{artifact}/{m['version']}/{m['filename']}",
                })
                continue
            previous = prev_entries.get(rel_path)
            digest = sha256_file(src)
            if previous and previous.get("sha256") == digest and previous.get("size") == src.stat().st_size and previous.get("url"):
                entries_for_upload.append({"path": rel_path, "size": src.stat().st_size,
                                           "sha256": digest, "source": str(src),
                                           "asset": previous["asset"], "url": previous["url"], "reuse": True})
                continue
            asset = asset_for(rel_path, m["filename"])
            entries_for_upload.append({
                "path": rel_path,
                "size": src.stat().st_size,
                "sha256": sha256_file(src),
                "source": str(src),
                "asset": asset,
                "url": MANIFEST_URL_TEMPLATE.format(repo=repo, tag=tag, asset=quote(asset)),
            })
        upload_tasks = [(ov_asset, str(ov_zip_path), "configs, shaders, packs et datapack")]
        upload_tasks += [(e["asset"], e["source"], e["path"]) for e in entries_for_upload if "asset" in e and not e.get("reuse")]
        total = len(upload_tasks)
        total_bytes = sum(os.path.getsize(p) for _, p, _ in upload_tasks)
        lock = threading.Lock()
        done = {"n": 0, "bytes": 0, "uploaded": 0, "skipped": 0, "errors": []}
        t0 = time.time()

        def upload_one(task):
            asset_name, path, label = task
            try:
                sha = sha256_file(path)
                ex = existing.get(asset_name)
                if ex is not None:
                    digest = ex.get("digest") or ""
                    if ex.get("size") == os.path.getsize(path) and (digest == f"sha256:{sha}" or digest == ""):
                        with lock:
                            done["n"] += 1
                            done["bytes"] += os.path.getsize(path)
                            done["skipped"] += 1
                        return
                    raise RuntimeError(f"Asset existant différent : {asset_name}; aucun fichier supprimé")
                gh.upload_asset(release_id, asset_name, path, label=label)
                with lock:
                    done["n"] += 1
                    done["bytes"] += os.path.getsize(path)
                    done["uploaded"] += 1
            except Exception as e:  # noqa: BLE001
                with lock:
                    done["n"] += 1
                    done["errors"].append((asset_name, repr(e)))
                log(f"ERREUR {asset_name}: {e}")

        log(f"Upload de {total} assets ({total_bytes/1048576:.1f} MB) avec {args.workers} workers...")
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
            futs = [pool.submit(upload_one, task) for task in upload_tasks]
            last_print = 0.0
            for f in concurrent.futures.as_completed(futs):
                f.result()
                now = time.time()
                if now - last_print >= 5 or done["n"] == total:
                    last_print = now
                    el = max(now - t0, 0.1)
                    mb = done["bytes"] / 1048576
                    log(f"  [{done['n']:3d}/{total}] {mb:7.1f} MB | {mb/el:5.1f} MB/s | up={done['uploaded']} skip={done['skipped']} err={len(done['errors'])}")
        if done["errors"]:
            log("ERREURS:", done["errors"][:10])
            raise SystemExit(1)
        log(f"Upload terminé en {time.time()-t0:.0f}s.")
    else:
        entries_for_upload = []
        for m in sorted(mods, key=lambda x: x["filename"].lower()):
            src = project / "pack_stage" / "mods" / m["filename"]
            rel_path = f"mods/{m['filename']}"
            if m["slug"] in UPSTREAM_MODS:
                entries_for_upload.append({
                    "path": rel_path, "size": src.stat().st_size,
                    "sha256": sha256_file(src), "url": m["url"],
                })
                continue
            if m.get("source") == "ftb-maven":
                artifact = m["slug"] + "-neoforge"
                entries_for_upload.append({
                    "path": rel_path, "size": src.stat().st_size,
                    "sha256": sha256_file(src), "source": str(src),
                    "url": f"https://maven.ftb.dev/releases/dev/ftb/mods/{artifact}/{m['version']}/{m['filename']}",
                })
                continue
            previous = prev_entries.get(rel_path)
            digest = sha256_file(src)
            if previous and previous.get("sha256") == digest and previous.get("size") == src.stat().st_size and previous.get("url"):
                entries_for_upload.append({"path": rel_path, "size": src.stat().st_size,
                                           "sha256": digest, "source": str(src),
                                           "asset": previous["asset"], "url": previous["url"], "reuse": True})
                continue
            asset = asset_for(rel_path, m["filename"])
            entries_for_upload.append({
                "path": rel_path,
                "size": src.stat().st_size,
                "sha256": sha256_file(src),
                "source": str(src),
                "asset": asset,
                "url": MANIFEST_URL_TEMPLATE.format(repo=repo, tag=tag, asset=quote(asset)),
            })

    manifest = {
        "schema": 1,
        "name": PACK_NAME,
        "pack_version": PACK_VERSION,
        "minecraft": PACK_MC,
        "loader": f"neoforge-{PACK_NEOFORGE}",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "repo": repo,
        "release": tag,
        "bundle": {
            "path": "overrides",
            "asset": ov_asset,
            "size": ov_size,
            "sha256": ov_sha,
            "files": ov_count,
            "url": MANIFEST_URL_TEMPLATE.format(repo=repo, tag=tag, asset=quote(ov_asset)),
        },
        "files": [{k: v for k, v in e.items() if k not in ("source", "reuse")} for e in entries_for_upload],
    }
    if not args.no_manifest:
        out = project / "pack" / "manifest.json"
        out.parent.mkdir(exist_ok=True)
        out.write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        log(f"Manifeste écrit: {out} ({out.stat().st_size/1024:.1f} Ko, {len(entries_for_upload)} fichiers)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
