# pack/manifest.json — Atelier des Saisons

Ce manifeste est généré par `python tools/publish_pack.py` et lu par l'updater (`app/net.py` + `app/sync.py`).

Il décrit :

- `pack_version` / `minecraft` / `loader` : version du pack (1.0.0), Minecraft 1.21.1, NeoForge 21.1.268 ;
- `bundle` : archive des overrides (configs, datapack Paxi `atelier_compat`, corrections FR, shaderpacks, Fresh Animations, options par défaut) vérifiée SHA-256 ;
- `files` : les 139 mods (`mods/<fichier>.jar`) avec taille, SHA-256 et URL de téléchargement sur la release GitHub `pack-v1`.

L'updater vérifie chaque fichier local (taille + SHA-256), télécharge uniquement les fichiers manquants ou modifiés, extrait le bundle d'overrides, applique les options par défaut si `options.txt` est absent et retire les mods qui ne font plus partie du pack.

Pour ajouter ou retirer un mod manuellement : `python tools/add_mod.py --add <fichier.jar>` / `--remove mods/<fichier>.jar`.
