# -*- mode: python ; coding: utf-8 -*-

import os
from PyInstaller.utils.hooks import collect_data_files

block_cipher = None

# 번들로 포함시킬 추가 파일 목록 (소스_경로, 대상_폴더명)
added_files = [
    ('help.md', '.'),  # help.md 파일 포함
    # 아이콘 파일이 실제 프로젝트에 존재한다면 주석 해제하세요.
     ('folder_structure_creator.ico', '.'),
]

a = Analysis(
    ['folder_structure_creator.py'],
    pathex=[],
    binaries=[],
    datas=added_files,
    hiddenimports=[],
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
    [],
    exclude_binaries=True,  # onedir 빌드를 위해 디렉토리 배치 분리
    name='FolderStructureCreator',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # 콘솔 창 안 띄우기 (GUI 앱)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='folder_structure_creator.ico',  # executable 아이콘 지정 시 주석 해제
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='FolderStructureCreator',  # dist 폴더 내 생성될 실행 폴더 이름
)