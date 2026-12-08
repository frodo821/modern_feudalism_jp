#!/usr/bin/env python3
"""観戦試験の結果を照合する。

セーブ（バイナリでもテキストでもよい）を Rakaly でテキストに変換し、
1. 本 MOD の世界フラグ（JMF_*）と主要なバニラのフラグを、立った日付つきで一覧
2. MOD のイベント（events/jmf_*.txt）のうち、一度も発火していないものを一覧
3. game.log の宣戦の記録を一覧
する。

使い方:
  python3 hoi4mod/tools/check_run.py [セーブのパス]   # 省略時は autosave.hoi4
環境変数 RAKALY に rakaly の実行ファイルを指定できる（無ければ PATH の rakaly）。
Rakaly: https://github.com/rakaly/cli/releases （melt --format hoi4）
"""
import os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.normpath(os.path.join(HERE, '..', 'mod'))
USER = os.path.expanduser('~/Documents/Paradox Interactive/Hearts of Iron IV')
VANILLA_FLAGS = ['rhineland_remilitarized', 'fall_of_paris_ger', 'FRA_already_surrendered',
                 'SPR_franco_won']


def melt(path):
    with open(path, 'rb') as f:
        if f.read(7) == b'HOI4txt':
            return path
    rakaly = os.environ.get('RAKALY', 'rakaly')
    out = os.path.join(tempfile.mkdtemp(prefix='jmf_melt_'), 'melted.txt')
    subprocess.run([rakaly, 'melt', '--format', 'hoi4', '-u', 'stringify', '-o', out, path], check=True)
    return out


def top_block(lines, key):
    """トップレベルの key={ ... } の行を返す。"""
    start = None
    for i, l in enumerate(lines):
        if start is None and l.startswith(key + '={'):
            start = i
        elif start is not None and l.startswith('}'):
            return lines[start:i + 1]
    return []


def main():
    save = sys.argv[1] if len(sys.argv) > 1 else os.path.join(USER, 'save games', 'autosave.hoi4')
    text = open(melt(save), encoding='utf-8', errors='replace').read()
    lines = text.split('\n')
    date = re.search(r'^date=(\S+)', text, re.M).group(1)
    print(f'# セーブの日付: {date}\n')

    print('## 世界フラグ（立った日付）')
    flags = top_block(lines, 'flags')
    cur = None
    for l in flags:
        m = re.match(r'\t(\w+)=\{', l)
        if m:
            cur = m.group(1)
        m = re.match(r'\t\tdate=(\S+)', l)
        if m and cur and (cur.startswith('JMF_') or cur in VANILLA_FLAGS):
            print(f'  {m.group(1):<16} {cur}')
            cur = None

    # セーブの fired_event_names には fire_only_once = yes のイベントしか記録されない（2026-12-07 に確認）。
    # そのため fire_only_once の無いイベントは「判定不能」として分けて出す。
    fired = set(re.findall(r'(jmf_[a-z_]+\.\d+)', '\n'.join(top_block(lines, 'fired_event_names'))))
    evdir = os.path.join(MOD, 'events')
    not_fired, unknown = [], []
    for fn in sorted(os.listdir(evdir)):
        if not fn.startswith('jmf_'):
            continue
        src = open(os.path.join(evdir, fn), encoding='utf-8-sig').read()
        for m in re.finditer(r'^(#[^\n]*\n)?(?:\w+_event|country_event|news_event|state_event|unit_leader_event|operative_leader_event)\s*=\s*\{(.*?)^\}', src, re.M | re.S):
            body = m.group(2)
            idm = re.search(r'\bid\s*=\s*(jmf_[a-z_]+\.\d+)', body)
            if not idm:
                continue
            eid = idm.group(1)
            comment = (m.group(1) or '').strip()[:100]
            head = body.split('option')[0]
            if re.search(r'fire_only_once\s*=\s*yes', head):
                if eid not in fired:
                    not_fired.append((eid, comment))
            else:
                unknown.append((eid, comment))
    print('\n## 発火していない MOD のイベント（fire_only_once のもの）')
    for eid, c in not_fired:
        print(f'  {eid:<24} {c}')
    print(f'\n## 判定不能（fire_only_once が無く、セーブに記録されない）: {len(unknown)} 件')
    print('  ' + ' '.join(e for e, _ in unknown))

    log = os.path.join(USER, 'logs', 'game.log')
    if os.path.exists(log):
        print('\n## 宣戦（game.log）')
        # 1回の宣戦は相手陣営の国ごとに1行ずつ出るので、日付と宣戦国でまとめる
        wars = {}
        for l in open(log, encoding='utf-8', errors='replace'):
            m = re.search(r'\]\[([\d.]+)\]: (.+) is declaring war on (.+)', l)
            if m:
                targets = wars.setdefault((m.group(1)[:10], m.group(2)), [])
                t = m.group(3).strip()
                if t not in targets:
                    targets.append(t)
        for (d, attacker), targets in wars.items():
            print(f'  {d}  {attacker} → {"、".join(targets)}')


if __name__ == '__main__':
    main()
