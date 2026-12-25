"""Constantes de distribution (dépôt GitHub, Java 21, Freesm, NeoForge)."""

APP_NAME = "Atelier des Saisons"
APP_VERSION = "1.2.0"
PACK_VERSION = "1.2.0"
PACK_MC = "1.21.1"
PACK_NEOFORGE = "21.1.268"
LOADER_LABEL = f"NeoForge {PACK_NEOFORGE}"

GITHUB_OWNER = "eladiouf"
GITHUB_REPO = "atelier-des-saisons-launcher"
GITHUB_SLUG = f"{GITHUB_OWNER}/{GITHUB_REPO}"
GITHUB_BRANCH = "main"

MANIFEST_URL = f"https://raw.githubusercontent.com/{GITHUB_SLUG}/{GITHUB_BRANCH}/pack/manifest.json"
# API GitHub : pas de cache CDN de 5 min comme raw.githubusercontent.com, donc un mod ajouté
# est visible immédiatement par l'updater des joueurs.
MANIFEST_API_URL = f"https://api.github.com/repos/{GITHUB_SLUG}/contents/pack/manifest.json?ref={GITHUB_BRANCH}"
RELEASES_URL = f"https://github.com/{GITHUB_SLUG}/releases"
SETUP_DOWNLOAD_URL = f"{RELEASES_URL}/latest/download/AtelierDesSaisons-Setup.exe"

# Freesm Launcher 3.0.0 — build Windows MSVC portable (archive officielle GitHub)
FREESM_VERSION = "3.0.0"
FREESM_ZIP_URL = (
    "https://github.com/FreesmTeam/FreesmLauncher/releases/download/3.0.0/"
    "FreesmLauncher-Windows-MSVC-Portable-3.0.0.zip"
)
FREESM_ZIP_SHA256 = "e60d341ed2aa93e7dbd35c4f7735628a1a80892248509261fe7e82647850917b"
FREESM_ZIP_SIZE = 25965425

# Eclipse Temurin JRE 21 LTS (Windows x64, portable, sans droits admin)
JAVA_MAJOR = 21
JAVA_ZIP_URL = (
    "https://github.com/adoptium/temurin21-binaries/releases/download/"
    "jdk-21.0.9%2B10/OpenJDK21U-jre_x64_windows_hotspot_21.0.9_10.zip"
)
JAVA_ZIP_SHA256 = "39c5e23f3ce4d420663afba8ffde28034b72e2b3e240943dc2321bc1f912eef9"
JAVA_ZIP_SIZE = 48957446
JAVA_ZIP_NAME = "OpenJDK21U-jre_x64_windows_hotspot_21.0.9_10.zip"
ADOPTIUM_API_URL = (
    "https://api.adoptium.net/v3/assets/latest/21/hotspot"
    "?architecture=x64&image_type=jre&os=windows&vendor=eclipse"
)

INSTANCE_ID = "Atelier-des-Saisons"
INSTANCE_NAME = "Atelier des Saisons"
MIN_MEM_MB = 1024
MAX_MEM_MB = 6144  # 6 Go par défaut (7 Go conseillés sur un PC 16 Go)
TARGET_MOD_COUNT = 165

# Serveurs préchargés dans servers.dat (visibles directement dans Multiplayer).
# Aucun serveur 1.21.1 n'est encore défini : ajouter ici {"ip": "...", "name": "..."}
# quand le nouveau serveur NeoForge sera prêt.
DEFAULT_SERVERS: list[dict] = []
