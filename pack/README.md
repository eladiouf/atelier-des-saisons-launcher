# pack/manifest.json — Atelier des Saisons

Ce manifeste est généré par `python tools/publish_pack.py` et lu par l'updater (`app/net.py` + `app/sync.py`).

Il décrit :

- `pack_version` / `minecraft` / `loader` : version du pack (1.7.0), Minecraft 1.21.1, NeoForge 21.1.268 ;
- `bundle` : archive des overrides (configs dont profil PC modestes / shaders désactivés, `config/sable-common.toml`, `config/thirst/{common,item_settings}.toml` et `config/questlog/` — Parcours de l'Atelier : 16 chapitres, 163 quêtes en français —, datapacks Paxi `atelier_compat` et `atelier_minerais` (minerais ×3 en Overworld et Nether), corrections FR `AtelierFrancais`, shaderpacks, Fresh Animations, options/raccourcis par défaut optimisés) vérifiée SHA-256 ;
- `files` : les 203 mods (`mods/<fichier>.jar`) avec taille, SHA-256 et URL de téléchargement sur la release GitHub `pack-v1`.

L'updater vérifie chaque fichier local (taille + SHA-256), télécharge uniquement les fichiers manquants ou modifiés, extrait le bundle d'overrides, applique les options par défaut si `options.txt` est absent (et migre une seule fois les anciennes valeurs par défaut v1.0.0 vers le profil optimisé sans écraser les réglages personnalisés) et retire les mods qui ne font plus partie du pack.

Les mods réservés au serveur (`server_only` : ServerCore et Chunky) ne figurent pas dans `files` ; ils sont ajoutés par `tools/build_server_pack.py` dans `dist/AtelierDesSaisons-Server-v1.5.0.zip`.

Pour ajouter ou retirer un mod manuellement : `python tools/add_mod.py --add <fichier.jar>` / `--remove mods/<fichier>.jar`.
