# -*- mode: python ; coding: utf-8 -*-
# Zvezda GUI build (windowed). Paths are resolved relative to this spec file,
# so the repository can be built from any directory / any Python install.
# 构建: pyinstaller Zvezda.spec

import os

from PyInstaller.utils.hooks import collect_data_files

HERE = SPECPATH  # 本 spec 所在目录 / directory containing this spec

# sv_ttk 主题资源 (可选依赖; 未安装时 collect_data_files 返回空列表)
# sv_ttk theme assets (optional dependency; empty list when not installed)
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
    name='Zvezda',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
