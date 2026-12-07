#!/usr/bin/env python3
"""MOD の .txt の BOM を点検する。バニラの同じフォルダに BOM 付きの .txt が一つもないのに
MOD 側に BOM があるファイル（ゲームが先頭の BOM を読めずに壊れる）を一覧し、--fix で外す。
使い方: python3 tools/check_bom.py [--fix]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, '..', 'mod')
GAME = '/Volumes/Transcend/SteamLibrary/steamapps/common/Hearts of Iron IV'

def hasbom(p):
    with open(p, 'rb') as f:
        return f.read(3) == b'\xef\xbb\xbf'

cache = {}
def vanilla_dir_has_bom(rel):
    if rel not in cache:
        d = os.path.join(GAME, rel)
        cache[rel] = any(hasbom(os.path.join(d, f)) for f in os.listdir(d) if f.endswith('.txt')) if os.path.isdir(d) else None
    return cache[rel]

fix = '--fix' in sys.argv
bad = 0
for root, _, files in os.walk(MOD):
    for f in files:
        if f.endswith('.txt'):
            p = os.path.join(root, f); rel = os.path.relpath(root, MOD)
            if hasbom(p) and not vanilla_dir_has_bom(rel):
                bad += 1
                print(('fixed ' if fix else 'BOM   ') + os.path.join(rel, f))
                if fix:
                    data = open(p, 'rb').read()[3:]
                    open(p, 'wb').write(data)
sys.exit(1 if bad and not fix else 0)
