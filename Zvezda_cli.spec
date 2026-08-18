# -*- mode: python ; coding: utf-8 -*-
# Diagnostic / CLI console build of Zvezda (console=True -> captures stdout)
# Based on Zvezda.spec; only name and console differ.

a = Analysis(
    ['C:\\Users\\Lenovo\\Desktop\\Zvezda\\Zvezda.py'],
    pathex=[],
    binaries=[],
    datas=[('C:\\Users\\Lenovo\\Desktop\\Zvezda\\opal_gn93_x70.npz', '.'), ('C:\\Users\\Lenovo\\Desktop\\Zvezda\\opal_gn93_x35.npz', '.'), ('C:\\Users\\Lenovo\\AppData\\Local\\Programs\\Python\\Python314\\Lib\\site-packages\\sv_ttk', 'sv_ttk')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=['C:\\Users\\Lenovo\\Desktop\\Zvezda\\zvezda_pyi_hook.py'],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='Zvezda_cli',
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
    entitlements_file=None,
)
