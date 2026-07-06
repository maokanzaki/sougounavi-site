# -*- coding: utf-8 -*-
"""Googleシート(データ管理v4)からCSVを取得してdata/を更新する。
   共有設定が「リンクを知っている全員(閲覧者)」であること。
   失敗時は既存のdata/を温存して終了コード1(ビルドはローカルデータで可能)。"""
import json, os, sys, urllib.request, ssl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8"))
try:
    import certifi; CTX = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    CTX = ssl.create_default_context()

FILES = {"exam": "exam_data.csv", "master": "university_master.csv", "changelog": "changelog.csv"}

def fetch(tab):
    url = (f"https://docs.google.com/spreadsheets/d/{CFG['sheet_id']}/gviz/tq?tqx=out:csv"
           f"&sheet={urllib.request.quote(CFG['sheet_tabs'][tab])}")
    req = urllib.request.Request(url, headers={"User-Agent": "sougounavi-build/1.0"})
    with urllib.request.urlopen(req, timeout=30, context=CTX) as r:
        body = r.read()
    if b"<!DOCTYPE html" in body[:200]:
        raise RuntimeError("HTMLが返却(共有設定が非公開の可能性)")
    return body

def main():
    ok = True
    for tab, fn in FILES.items():
        try:
            body = fetch(tab)
            if len(body) < 100: raise RuntimeError(f"応答が小さすぎる({len(body)}B)")
            open(os.path.join(ROOT, "data", fn), "wb").write(b"\xef\xbb\xbf" + body if not body.startswith(b"\xef\xbb\xbf") else body)
            print(f"[ok] {tab} -> data/{fn} ({len(body)}B)")
        except Exception as e:
            print(f"[fail] {tab}: {e} (既存data/{fn}を使用)")
            ok = False
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
