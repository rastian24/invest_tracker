# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file para Investment Tracker.
Ejecutar con: pyinstaller InvestmentTracker.spec
"""
from PyInstaller.utils.hooks import collect_all

datas = [
    ('database', 'database'),
    ('api', 'api'),
    ('gui', 'gui'),
]
binaries = []
hiddenimports = [
    'customtkinter',
    'yfinance',
    'matplotlib',
    'matplotlib.backends.backend_tkagg',
    'pandas',
    'tkinter',
    'tkinter.ttk',
    'tkinter.messagebox',
    'tkinter.filedialog',
    'sqlite3',
    'csv',
    'json',
    'requests',
]

# Recoger todos los assets de customtkinter (temas, iconos, etc.)
tmp_ret = collect_all('customtkinter')
datas += tmp_ret[0]
binaries += tmp_ret[1]
hiddenimports += tmp_ret[2]

a = Analysis(
    ['main.py'],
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
    a.binaries,
    a.datas,
    [],
    name='InvestmentTracker',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
)
