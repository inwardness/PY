# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['/mnt/work/PY/log_parser_windows/src/scan_logs.py'],
    pathex=[],
    binaries=[],
    datas=[('/mnt/work/PY/log_parser_windows/config_loader.py', '.'), ('/mnt/work/PY/log_parser_windows/settings.ini', '.')],
    hiddenimports=[],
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
    a.binaries,
    a.datas,
    [],
    name='scan_logs',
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
