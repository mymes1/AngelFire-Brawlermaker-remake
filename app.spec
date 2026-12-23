# -*- mode: python ; coding: utf-8 -*-
import os
import sys

block_cipher = None

# Collect datas safely without using glob wildcards in tuple paths
datas = [
    ('uber-apk-signer.jar', '.'),
]

if os.path.exists('files'):
    for f in os.listdir('files'):
        fp = os.path.join('files', f)
        if os.path.isfile(fp):
            datas.append((fp, 'files'))
            datas.append((fp, '.'))

icon_file = 'brawlmaker.ico'
if not os.path.exists(icon_file) and os.path.exists(os.path.join('files', 'brawlmaker.ico')):
    icon_file = os.path.join('files', 'brawlmaker.ico')

a = Analysis(
    ['app.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=[
        'brawler_maker',
        'brawler_maker.config',
        'brawler_maker.model',
        'brawler_maker.apk_manager',
        'brawler_maker.asset_manager',
        'brawler_maker.csv_logic_manager',
        'brawler_maker.webhook',
        'PIL',
        'PIL._tkinter_finder',
        'pandas',
        'requests',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="AngelFire's Brawler Maker",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    icon=icon_file,
    entitlements_file=None,
)
