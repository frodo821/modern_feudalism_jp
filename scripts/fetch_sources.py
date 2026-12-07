#!/usr/bin/env python3
"""geography/sources/*.json に記録した外部データを geography/raw/<id>/ に取得する。

- status が "import" の典拠だけを取得する（"reference_only" は取得しない）。
- 取得済みのファイルは再取得しない（--force で再取得）。
- 取得したファイルの大きさと SHA-256 を geography/raw/<id>/MANIFEST.json に記録する。
- geography/raw/ は Git の管理対象外。

使い方: python3 scripts/fetch_sources.py [id ...] [--force]
"""
import hashlib
import json
import pathlib
import sys
import time
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCES = ROOT / "geography" / "sources"
RAW = ROOT / "geography" / "raw"
UA = "modern-feudalism-geography-fetcher/0.1"


def quote_url(url: str) -> str:
    p = urllib.parse.urlsplit(url)
    return urllib.parse.urlunsplit(p._replace(path=urllib.parse.quote(urllib.parse.unquote(p.path))))


def sha256(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(url: str, dest: pathlib.Path) -> None:
    req = urllib.request.Request(quote_url(url), headers={"User-Agent": UA})
    tmp = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(req, timeout=120) as r, tmp.open("wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    tmp.rename(dest)


def main(argv: list[str]) -> int:
    force = "--force" in argv
    ids = [a for a in argv if not a.startswith("--")]
    failed = 0
    for spec in sorted(SOURCES.glob("*.json")):
        src = json.loads(spec.read_text())
        if ids and src["id"] not in ids:
            continue
        if src.get("status") != "import":
            print(f"skip {src['id']} ({src.get('status')})")
            continue
        outdir = RAW / src["id"]
        outdir.mkdir(parents=True, exist_ok=True)
        manifest = []
        for item in src["files"]:
            # 文字列は URL（ファイル名は URL の末尾）。{"url", "name"} なら保存名を指定する（Overpass の問い合わせなど）
            url, name = (item["url"], item["name"]) if isinstance(item, dict) else (item, urllib.parse.unquote(item.rsplit("/", 1)[1]))
            dest = outdir / name
            if force or not dest.exists():
                print(f"get  {src['id']}/{name}")
                try:
                    fetch(url, dest)
                except Exception as e:  # noqa: BLE001
                    print(f"FAIL {url}: {e}", file=sys.stderr)
                    failed += 1
                    continue
                time.sleep(0.5)
            manifest.append({"file": name, "url": url, "bytes": dest.stat().st_size, "sha256": sha256(dest)})
        (outdir / "MANIFEST.json").write_text(
            json.dumps({"id": src["id"], "version": src.get("version"), "files": manifest}, ensure_ascii=False, indent=2) + "\n"
        )
        print(f"ok   {src['id']}: {len(manifest)}/{len(src['files'])} files")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
