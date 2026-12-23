"""Configuration constants for AngelFire Brawler Maker."""
import os

# APK Profiles
APK_NBS_OFFLINE = 'nbsoffline'
APK_V29 = 'BrawlStarsOfflinev29'

APK_CONFIGS = {
    APK_NBS_OFFLINE: {
        'name': 'nbsoffline',
        'display_name': "NBS Offline (dl.natesworks.com)",
        'download_url': 'https://dl.natesworks.com/nbsoffline.apk',
        'download_type': 'direct',
        'apk_filename': 'nbsoffline.apk',
        'zip_filename': 'nbsoffline.zip',
        'output_apk_name': "nbsoffline-AngelFire's BrawlerMaker.apk",
        'description': 'Modern Brawl Stars Offline client (NBS Offline by Natesworks)',
    },
    APK_V29: {
        'name': 'BrawlStarsOfflinev29',
        'display_name': "Brawl Stars Offline v29 (reBrawl/S.B.)",
        'download_url': 'https://mega.nz/file/cANAhBya#8wFHevhnng_a09IMWPet9BihJaJd3nLDHaEhGqgmIM4',
        'download_type': 'mega',
        'apk_filename': 'BrawlStarsOfflinev29.apk',
        'zip_filename': 'BrawlStarsOfflinev29.zip',
        'output_apk_name': "BrawlStarsOfflinev29-AngelFire's BrawlerMaker.apk",
        'description': 'Classic v29 Brawl Stars Offline server client',
    }
}

# Supported file dialog filters
MODEL_FILETYPES = [
    ('3D Model files', '*.scw *.glb *.dae *.obj'),
    ('SCW Model files (*.scw)', '*.scw'),
    ('GLB Model files (*.glb)', '*.glb'),
    ('Collada DAE files (*.dae)', '*.dae'),
    ('Wavefront OBJ files (*.obj)', '*.obj'),
    ('All files', '*.*'),
]

TEXTURE_FILETYPES = [
    ('Texture files', '*.png *.ktx *.pvr'),
    ('PNG Images (*.png)', '*.png'),
    ('KTX Textures (*.ktx)', '*.ktx'),
    ('PVR Textures (*.pvr)', '*.pvr'),
    ('All files', '*.*'),
]

APK_FILETYPES = [
    ('APK and ZIP files', '*.apk *.zip'),
    ('APK files (*.apk)', '*.apk'),
    ('ZIP files (*.zip)', '*.zip'),
    ('All files', '*.*'),
]

# Projectiles dictionary
DEFAULT_PROJECTILES = {
    "shelly main attack": "ShotgunGirlProjectile",
    "colt main attack": "GunslingerProjectile",
    "bull main attack": "BullDudeProjectile",
    "brock main attack": "RocketGirlProjectile",
    "rico main attack": "TrickshotDudeProjectile",
    "spike main attack": "CactusProjectile",
    "barley main attack": "BarkeepProjectile",
    "jessie main attack": "MechanicProjectile1",
    "nita main attack": "ShamanProjectile",
    "dynamike main attack": "TntDudeProjectile",
    "el_primo main attack": "PrimoDefProjectile",
    "crow main attack": "CrowProjectile",
    "poco main attack": "DeadMariachiProjectile",
    "bo main attack": "BowDudeProjectile",
    "piper main attack": "SniperProjectile",
    "pam main attack": "MinigunDudeProjectile",
    "tara main attack": "BlackHoleProjectile",
    "darryl main attack": "BarrelBotProjectile",
    "penny main attack": "ArtilleryDudeProjectile",
    "frank main attack": "HammerDudeProjectile",
    "gene main attack": "HookProjectile",
    "tick main attack": "ClusterBombProjectile",
    "leon main attack": "LeonDefProjectile",
    "rosa main attack": "RosaProjectile",
    "carl main attack": "WhirlwindProjectile",
    "eight_bit main attack": "ArcadeProjectile",
    "sandy main attack": "SandstormProjectile",
    "bea main attack": "BeeSniperProjectile",
    "emz main attack": "MummyProjectile",
    "mister_p main attack": "SpawnerDudeProjectile",
    "max main attack": "SpeedyProjectile",
    "gale main attack": "BlowerProjectile",
    "nani main attack": "ControllerProjectile",
    "sprout main attack": "WallyProjectile",
    "surge main attack": "PowerLevelerProjectile",
    "colette main attack": "PercenterProjectile",
    "shelly super": "ShotgunGirlUltiProjectile",
    "colt super": "GunslingerUltiProjectile",
    "brock super": "RocketGirlUltiProjectile",
    "rico super": "TrickshotDudeUltiProjectile",
    "spike super": "CactusUltiProjectile",
    "barley super": "BarkeepUltiProjectile",
    "dynamike super": "TntDudeUltiProjectile",
    "mortis super": "UndertakerUltiProjectile",
    "poco super": "DeadMariachiUltiProjectile",
    "tara super": "BlackHoleUltiProjectile",
    "frank super": "HammerDudeUltiProjectile",
    "gene super": "HookDudeProjectile",
    "bibi super": "BaseballUltiProjectile",
    "sandy super": "SandstormUltiProjectile",
    "bea super": "BeeSniperUltiProjectile",
    "gale super": "BlowerUltiProjectile",
    "nani super": "ControllerUltiProjectile",
    "sprout super": "WallyUltiProjectile",
}

# Brawler names and icon IDs
BRAWLER_NAMES_LIST = {
    'shelly': 'shelly', 'colt': 'colt', 'bull': 'bull', 'brock': 'brock', 'rico': 'rick',
    'spike': 'spike', 'barley': 'barley', 'jessie': 'jess', 'nita': 'nita', 'dynamike': 'mike',
    'el_primo': 'primo', 'mortis': 'mortis', 'crow': 'crow', 'poco': 'poco', 'bo': 'bo',
    'piper': 'piper', 'pam': 'mj', 'tara': 'taro', 'darryl': 'barrel_bot', 'penny': 'penny',
    'frank': 'frank', 'gene': 'gene', 'tick': 'tick', 'leon': 'leon', 'rosa': 'rosa', 'carl': 'carl',
    'bibi': 'bibi', 'eight_bit': '8bit', 'sandy': 'sandy', 'bea': 'bea', 'emz': 'emz',
    'mister_p': 'mrp', 'max': 'max', 'jacky': 'jacky', 'gale': 'gale', 'nani': 'nani',
    'sprout': 'sprout', 'surge': 'surge', 'colette': 'colette'
}

CUSTOM_TEXTURE_LABEL = "Custom texture (select file after continuing)"
CUSTOM_MODEL_LABEL = "Custom 3D model (select file after continuing)"
