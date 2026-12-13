# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for SteamBigPictureControl.exe (single-file Windows executable)."""

from PyInstaller.utils.hooks import collect_submodules

hidden_imports = [
    "aiohttp",
    "websockets",
    "pycaw",
    "pycaw.pycaw",
    "comtypes",
    "comtypes.stream",
    "winrt.windows.devices.radios",
    "winrt.windows.devices.enumeration",
    "winrt.windows.devices.bluetooth",
    "winrt.windows.foundation",
    "winrt.windows.foundation.collections",
] + collect_submodules("backend")

a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=[],
    datas=[
        ("frontend/injector.js", "frontend"),
        ("frontend/panel.css", "frontend"),
        ("frontend/preview.html", "frontend"),
    ],
    hiddenimports=hidden_imports,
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
    name="SteamBigPictureControl",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # Executa em segundo plano sem abrir janela preta do terminal
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
