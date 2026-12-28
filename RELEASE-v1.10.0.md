## Atelier des Saisons v1.10.0 — Les Colosses de Bosses’Rise

> **Brouillon local — non publié.** Aucun commit, push, upload ni release GitHub effectué ; les assets existants (`pack-v1`, releases v1.5.0 à v1.9.0) restent inchangés. Le Setup v1.10.0 reste à reconstruire avant publication (le SHA-256 affiché dans le README et `docs/index.html` est encore celui du Setup v1.9.0).

Minecraft 1.21.1 · NeoForge 21.1.268 · 217 mods (174 contenus + 43 bibliothèques)

- **Bosses’Rise 2.1.2** (`Hostilité`, fichier `block_factorys_bosses-2.1.2-neo-1.21.1.jar`, 23 943 105 octets, SHA-256 `9e230bd509e7aeb3af4c08125db0340734c0179d83483649a16e45c0ea085e8c`, servi depuis le CDN Modrinth) : cinq boss finaux — Ashlord le Dragon infernal, Nerakyss le Kraken, Sirok le Ver des sables, Skor le Yéti et Helvar le Chevalier des enfers. Traduction française complète (308 clés) fournie par `AtelierFrancais` ; GeckoLib 4.9.6 était déjà présent.
- **5 chapitres dédiés aux Colosses** (groupe Épreuves, après « Boss » : **Ashlord**, **Nerakyss**, **Sirok**, **Skor**, **Helvar**) : chaque chapitre couvre **préparation → localisation de la structure → victoire** (`co01_ashlord` à `co05_helvar`, avec étape équipage pirate pour Nerakyss et clé d’Arène pour Helvar), débloqué en parallèle par le Warden (`bo15_legende`), puis **« Unbound »** (`co06_unbound`, checkmark dans `helvar`) qui exige les cinq boss. La Chronique IV « Le Cœur » (`h04_hiver`) dépend désormais aussi d’« Unbound ». Total : **22 chapitres et 192 quêtes** (18 nouvelles), identifiants de victoire conservés.
- **Ajustements** : les descriptions de `bo15_legende`, `bo16_ender_dragon` et `h04_hiver` mentionnent les cinq Colosses comme ultime défi.
- **Pack local** : `pack/manifest.json` en 1.10.0 (217 fichiers) et bundle `ads_overrides_efa6cb4d3cd1.zip` (861 fichiers, 2 065 369 octets, SHA-256 `efa6cb4d3cd154fab2d5621ef4c8d3f33843f54bac6c9369bd5fe7d33e0f47cc`). Aucun nouvel asset GitHub n’est nécessaire pour Bosses’Rise. `build_pack.py --reuse-existing` réutilise les jars locaux vérifiés de v1.9.0 (Incendium 5.4.4 n’est plus listé par l’API Modrinth en 1.21.1) et ne résout que Bosses’Rise.
- **Serveur** : le pack serveur et le serveur VeryCloud restent en v1.5.0 ; une mise à jour séparée reste requise avant de jouer en multijoueur avec ce client.

Vérification : suite `unittest` complète au vert (31 tests : quêtes, traduction, intégrations, recettes, butins, pack, manifeste, documentation). Aucun test en jeu ni lancement client/serveur n’a été effectué pour ce brouillon.
