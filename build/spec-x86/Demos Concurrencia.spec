# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all

datas = [('/Users/ibonzalbide/Library/CloudStorage/OneDrive-Personal/Documentos/Tecnun/PROFESOR/Arquitectura de computadores/Demos/concurrencia_ipc/examples', 'examples'), ('/Users/ibonzalbide/Library/CloudStorage/OneDrive-Personal/Documentos/Tecnun/PROFESOR/Arquitectura de computadores/Demos/concurrencia_ipc/bin', 'bin')]
binaries = []
hiddenimports = []
tmp_ret = collect_all('customtkinter')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]


a = Analysis(
    ['../../app/main.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='Demos Concurrencia',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='Demos Concurrencia',
)
app = BUNDLE(
    coll,
    name='Demos Concurrencia.app',
    icon=None,
    bundle_identifier=None,
)
