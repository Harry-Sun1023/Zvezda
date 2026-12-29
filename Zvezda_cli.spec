# -*- mode: python ; coding: utf-8 -*-
# Diagnostic / CLI console build of Zvezda (console=True -> captures stdout).
# Based on Zvezda.spec; only name and console differ.
# 构建: pyinstaller Zvezda_cli.spec

import os

from PyInstaller.utils.hooks import collect_data_files

HERE = SPECPATH  # 本 spec 所在目录 / directory containing this spec

# sv_ttk 主题资源 (可选依赖; 未安装时 collect_data_files 返回空列表)
sv_ttk_datas = collect_data_files('sv_ttk')

a = Analysis(
    [os.path.join(HERE, 'Zvezda.py')],
    pathex=[HERE],
    binaries=[],
    datas=[
        (os.path.join(HERE, 'opal_gn93_x70.npz'), '.'),
        (os.path.join(HERE, 'opal_gn93_x35.npz'), '.'),
    ] + sv_ttk_datas,
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[os.path.join(HERE, 'zvezda_pyi_hook.py')],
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
