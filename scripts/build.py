# -*- coding: utf-8 -*-
"""
総合型選抜ナビ 静的サイトジェネレータ
data/*.csv → site/ にHTMLを生成する。
実行: python3 scripts/build.py
"""
import csv, json, html, os, re, sys, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8"))
OUT = os.path.join(ROOT, "site")
TODAY = datetime.date.today().isoformat()

SLUGS = {
 "早稲田大学": "waseda", "慶應義塾大学": "keio", "上智大学": "sophia", "東京理科大学": "tus",
 "学習院大学": "gakushuin", "明治大学": "meiji", "青山学院大学": "aoyama", "立教大学": "rikkyo",
 "中央大学": "chuo", "法政大学": "hosei", "関西大学": "kansai-u", "関西学院大学": "kwansei",
 "同志社大学": "doshisha", "立命館大学": "ritsumeikan", "成城大学": "seijo", "成蹊大学": "seikei",
 "明治学院大学": "meijigakuin", "獨協大学": "dokkyo", "國學院大學": "kokugakuin", "武蔵大学": "musashi",
 "日本大学": "nihon-u", "東洋大学": "toyo", "駒澤大学": "komazawa", "専修大学": "senshu",
 "京都産業大学": "kyoto-sangyo", "近畿大学": "kindai", "甲南大学": "konan", "龍谷大学": "ryukoku",
 "横浜国立大学": "ynu", "東北大学": "tohoku", "九州大学": "kyushu-u", "筑波大学": "tsukuba",
 "千葉大学": "chiba-u", "東京都立大学": "tmu", "大阪公立大学": "omu", "公立鳥取環境大学": "kankyo-u",
 "芝浦工業大学": "shibaura", "東京電機大学": "dendai", "東京都市大学": "tcu", "千葉工業大学": "chibakoudai",
 "多摩美術大学": "tamabi", "武蔵野美術大学": "musabi", "日本大学（芸術学部）": "nichigei",
 "大阪芸術大学": "osaka-geidai", "京都芸術大学": "kyoto-geijutsu", "立命館アジア太平洋大学": "apu",
 "国際基督教大学": "icu", "武蔵野大学": "musashino-u",
}
GRADE_BADGE = {
 "A": '<span class="badge badge-a" title="2027年度要項で確認済">確認済 2027</span>',
 "B": '<span class="badge badge-b" title="2026年度要項・公式資料で確認済">確認済 2026</span>',
 "C": '<span class="badge badge-c" title="公式要項での再確認作業中の情報です">未検証</span>',
}

def esc(s): return html.escape((s or "").strip())

def load_rows(fn):
    return list(csv.DictReader(open(os.path.join(ROOT, "data", fn), encoding="utf-8-sig")))

def page(title, body, desc="", path_depth=0):
    prefix = "../" * path_depth
    canonical = CFG["site_origin"] + "/"
    line_cta = ""
    if CFG.get("line_cta_url"):
        line_cta = f'''<div class="cta"><p class="cta-lead">出願戦略の無料相談・最新情報の配信はこちら</p>
<a class="cta-btn" href="{esc(CFG["line_cta_url"])}" rel="noopener">公式LINEで受け取る</a></div>'''
    return f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(title)}｜{esc(CFG["site_name"])}</title>
<meta name="description" content="{esc(desc)[:150]}">
<link rel="stylesheet" href="{prefix}assets/style.css">
</head>
<body>
<header class="site-header">
<a class="brand" href="{prefix}index.html">{esc(CFG["site_name"])}</a>
<nav><a href="{prefix}index.html">大学一覧</a><a href="{prefix}about.html">データについて</a><a href="{prefix}changelog.html">更新履歴</a></nav>
</header>
<main>
{body}
{line_cta}
</main>
<footer class="site-footer">
<p>運営: {esc(CFG["operator"])}</p>
<p>本サイトの情報は各大学の公式募集要項に基づき作成していますが、出願の際は必ず大学公式サイトの最新の要項をご確認ください。</p>
<p><a href="{prefix}about.html">データポリシー・免責事項</a>｜最終ビルド: {TODAY}</p>
</footer>
</body>
</html>'''

CSS = '''
:root { --navy:#17365D; --navy2:#366091; --line:#c9d3e0; --bg:#fdfdfc; --muted:#6b7684; }
* { box-sizing:border-box; margin:0; padding:0; }
body { font-family:"Hiragino Sans","Noto Sans JP",sans-serif; color:#1c2733; background:var(--bg); line-height:1.75; font-size:15px; }
h1,h2,h3 { font-family:"YuMincho","Yu Mincho","Hiragino Mincho ProN",serif; color:var(--navy); font-weight:600; }
h1 { font-size:26px; border-left:5px solid var(--navy); padding-left:14px; margin:28px 0 8px; }
h2 { font-size:20px; border-left:4px solid var(--navy2); padding-left:12px; margin:32px 0 12px; }
main { max-width:1080px; margin:0 auto; padding:0 16px 48px; }
.site-header { border-bottom:1px solid var(--line); background:#fff; display:flex; gap:24px; align-items:baseline; padding:14px 20px; flex-wrap:wrap; }
.brand { font-family:"YuMincho","Yu Mincho",serif; font-size:20px; color:var(--navy); text-decoration:none; font-weight:700; }
.site-header nav a { color:var(--navy2); text-decoration:none; margin-right:18px; font-size:14px; }
.lede { color:#3a4654; margin:6px 0 18px; }
table { border-collapse:collapse; width:100%; background:#fff; font-size:13.5px; }
th { background:var(--navy); color:#fff; font-weight:600; padding:8px 10px; text-align:left; white-space:nowrap; }
td { border-bottom:1px solid var(--line); padding:8px 10px; vertical-align:top; }
tr.unverified td { color:var(--muted); background:#fafafa; }
.badge { display:inline-block; font-size:11px; padding:1px 8px; border-radius:2px; white-space:nowrap; }
.badge-a { background:var(--navy); color:#fff; }
.badge-b { background:#e8eef6; color:var(--navy); border:1px solid var(--navy2); }
.badge-c { background:#eee; color:var(--muted); border:1px solid #ccc; }
.meta { font-size:12px; color:var(--muted); }
.note { border:1px solid var(--line); border-left:4px solid var(--navy2); background:#fff; padding:12px 16px; margin:16px 0; font-size:13.5px; }
.filters { display:flex; gap:10px; margin:16px 0; flex-wrap:wrap; }
.filters input,.filters select { padding:8px 10px; border:1px solid var(--line); font-size:14px; background:#fff; min-width:180px; }
a { color:var(--navy2); }
.univ-link { text-decoration:none; font-weight:600; }
.cta { border:1px solid var(--navy); background:#fff; text-align:center; padding:24px; margin:40px 0 8px; }
.cta-lead { font-family:"YuMincho","Yu Mincho",serif; color:var(--navy); font-size:17px; margin-bottom:12px; }
.cta-btn { display:inline-block; background:var(--navy); color:#fff; text-decoration:none; padding:12px 36px; font-size:15px; }
.site-footer { border-top:1px solid var(--line); margin-top:24px; padding:20px; font-size:12px; color:var(--muted); text-align:center; }
.src a { font-size:12px; }
@media (max-width:720px){ .tablewrap{ overflow-x:auto; } table{ min-width:860px; } h1{font-size:21px;} }
'''

INDEX_JS = '''
document.addEventListener("DOMContentLoaded",function(){
  const q=document.getElementById("q"),g=document.getElementById("g"),rows=[...document.querySelectorAll("tbody tr")];
  function apply(){const s=(q.value||"").trim(),gv=g.value;
    rows.forEach(r=>{const hit=(!s||r.dataset.name.includes(s))&&(!gv||r.dataset.group===gv);r.style.display=hit?"":"none";});}
  q.addEventListener("input",apply);g.addEventListener("change",apply);
});
'''

def build():
    exam = load_rows("exam_data.csv")
    master = load_rows("university_master.csv")
    os.makedirs(os.path.join(OUT, "univ"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
    open(os.path.join(OUT, "assets", "style.css"), "w", encoding="utf-8").write(CSS)
    open(os.path.join(OUT, "assets", "filter.js"), "w", encoding="utf-8").write(INDEX_JS)

    by_univ = {}
    for r in exam:
        if r.get("大学名"): by_univ.setdefault(r["大学名"], []).append(r)
    master_by = {m["大学名"]: m for m in master}

    # ---- 大学別ページ
    for name, rows in by_univ.items():
        slug = SLUGS.get(name)
        if not slug:
            print(f"[warn] slugなし: {name}"); continue
        m = master_by.get(name, {})
        trs = []
        for r in rows:
            grade = (r.get("信頼度") or "C").strip() or "C"
            src = (r.get("情報ソースURL") or "").split(",")[0].strip()
            checked = r.get("最終確認日") or ""
            period = f'{r.get("出願開始日","")}〜{r.get("出願締切日","")}'.strip("〜")
            srccell = f'<a href="{esc(src)}" rel="noopener nofollow">出典</a>' if src.startswith("http") else ""
            if checked: srccell += f'<div class="meta">確認 {esc(checked)}</div>'
            cls = ' class="unverified"' if grade == "C" else ""
            trs.append(f'''<tr{cls}><td>{esc(r.get("学部名"))}</td><td>{esc(r.get("入試方式名称"))}<div class="meta">{esc(r.get("入試種別"))}</div></td>
<td>{esc(r.get("募集人数"))}</td><td>{esc(r.get("倍率"))}<div class="meta">{esc(r.get("倍率年度"))}</div></td>
<td>{esc(period)}</td><td>{esc(r.get("出願要件"))}</td><td>{esc(r.get("選考方法"))}</td>
<td>{GRADE_BADGE.get(grade, GRADE_BADGE["C"])}</td><td class="src">{srccell}</td></tr>''')
        official = m.get("公式入試ページURL", "")
        sched = m.get("スケジュール概要", "")
        n_a = sum(1 for r in rows if (r.get("信頼度") or "").strip() == "A")
        n_b = sum(1 for r in rows if (r.get("信頼度") or "").strip() == "B")
        body = f'''<h1>{esc(name)}の総合型選抜・学校推薦型選抜</h1>
<p class="lede">{esc(m.get("大学群",""))}｜掲載 {len(rows)}方式（うち公式要項で確認済 {n_a + n_b}件）
{'｜<a href="' + esc(official) + '" rel="noopener">大学公式 入試情報</a>' if official.startswith("http") else ''}</p>
{f'<div class="note"><strong>出願スケジュール概要</strong>：{esc(sched)}</div>' if sched else ''}
<div class="tablewrap"><table>
<thead><tr><th>学部</th><th>入試方式</th><th>募集人数</th><th>倍率</th><th>出願期間</th><th>出願要件</th><th>選考方法</th><th>検証状況</th><th>出典</th></tr></thead>
<tbody>{"".join(trs)}</tbody></table></div>
<div class="note">「未検証」の行は公式要項での再確認作業中の参考情報です。出願判断には使わず、必ず<a href="{esc(official)}" rel="noopener">大学公式の募集要項</a>をご確認ください。倍率は年度表記のある公表実績のみ掲載しています。</div>'''
        desc = f"{name}の総合型選抜・学校推薦型選抜の募集人数・倍率・出願期間・評定要件の一覧。公式募集要項に基づき検証状況を明示。"
        open(os.path.join(OUT, "univ", f"{slug}.html"), "w", encoding="utf-8").write(
            page(f"{name}の総合型選抜・推薦入試一覧", body, desc, path_depth=1))

    # ---- トップ（大学一覧）
    groups, seen = [], set()
    for mrow in master:
        if mrow["大学群"] not in seen: seen.add(mrow["大学群"]); groups.append(mrow["大学群"])
    trs = []
    for mrow in master:
        name = mrow["大学名"]
        rows = by_univ.get(name, [])
        if not rows or name not in SLUGS: continue
        n_sogo = sum(1 for r in rows if "総合型" in (r.get("入試種別") or ""))
        n_sui = sum(1 for r in rows if "推薦" in (r.get("入試種別") or ""))
        n_ok = sum(1 for r in rows if (r.get("信頼度") or "").strip() in ("A", "B"))
        trs.append(f'''<tr data-name="{esc(name)}" data-group="{esc(mrow["大学群"])}">
<td><a class="univ-link" href="univ/{SLUGS[name]}.html">{esc(name)}</a></td><td>{esc(mrow["大学群"])}</td>
<td>{n_sogo}</td><td>{n_sui}</td><td>{n_ok}/{len(rows)}</td>
<td class="meta">{esc((mrow.get("スケジュール概要") or "")[:48])}</td></tr>''')
    options = "".join(f'<option value="{esc(g)}">{esc(g)}</option>' for g in groups)
    body = f'''<h1>総合型選抜・学校推薦型選抜 実施大学一覧</h1>
<p class="lede">全国{len(by_univ)}大学・{len(exam)}方式の募集人数・倍率・出願期間を、公式募集要項と照合したうえで掲載しています。大学名をクリックすると学部・方式別の詳細が確認できます。</p>
<div class="note">本データは各大学の公式募集要項・公表資料に基づき、行ごとに検証状況（確認済/未検証）を明示しています。指定校推薦は掲載対象外です。詳しくは<a href="about.html">データについて</a>。</div>
<div class="filters"><input id="q" type="search" placeholder="大学名で検索"><select id="g"><option value="">すべての大学群</option>{options}</select></div>
<div class="tablewrap"><table>
<thead><tr><th>大学</th><th>大学群</th><th>総合型</th><th>推薦</th><th>検証済み</th><th>出願時期の目安</th></tr></thead>
<tbody>{"".join(trs)}</tbody></table></div>
<script src="assets/filter.js"></script>'''
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(
        page("総合型選抜・学校推薦型選抜の大学別データベース", body,
             "総合型選抜（旧AO入試）・学校推薦型選抜を実施する全国48大学の募集人数・倍率・出願期間・評定要件を公式要項ベースで掲載。"))

    # ---- about
    body = f'''<h1>データについて（ポリシー・免責）</h1>
<h2>データの出所と検証</h2>
<p>本サイトの入試データは、各大学が公表する募集要項・入学者選抜要項・入試結果資料を一次情報として収集し、行単位で照合しています。各行には検証状況を表示しています：</p>
<div class="note">
<p><span class="badge badge-a">確認済 2027</span> … 2027年度（令和9年度）の公式要項で確認済み</p>
<p><span class="badge badge-b">確認済 2026</span> … 2026年度の公式要項・公式資料で確認済み（2027年度要項の公開後に順次更新）</p>
<p><span class="badge badge-c">未検証</span> … 公式要項での再確認作業中。参考情報としてのみ掲載</p>
</div>
<h2>掲載範囲</h2>
<p>総合型選抜（旧AO入試）と学校推薦型選抜（公募制）を対象としています。指定校推薦・内部進学・帰国生入試・留学生入試は原則として掲載していません。</p>
<h2>倍率について</h2>
<p>倍率は各大学が公表する入試結果（志願者数・合格者数）に基づき、算出年度を必ず併記しています。大学が公表していない場合は「非公開」、当方で未確認の場合は「公式未確認」と表記し、推計値は掲載しません。</p>
<h2>免責事項</h2>
<p>掲載情報の正確性には万全を期していますが、入試制度・日程は変更されることがあります。出願にあたっては必ず各大学の公式サイト・最新の募集要項をご確認ください。本サイトの情報に基づく判断の結果について、運営者は責任を負いかねます。</p>
<h2>運営者</h2>
<p>{esc(CFG["operator"])}。総合型選抜専門の指導実績に基づき、データの収集・検証を行っています。</p>'''
    open(os.path.join(OUT, "about.html"), "w", encoding="utf-8").write(page("データについて", body, "総合型選抜ナビのデータポリシー・検証方法・免責事項。"))

    # ---- changelog
    try:
        logs = load_rows("changelog.csv")
    except FileNotFoundError:
        logs = []
    lis = "".join(f'<tr><td>{esc(l.get("日付"))}</td><td>{esc(l.get("更新対象"))}</td><td>{esc(l.get("更新内容"))}</td></tr>'
                  for l in logs if l.get("日付"))
    body = f'''<h1>更新履歴</h1>
<div class="tablewrap"><table><thead><tr><th>日付</th><th>対象</th><th>内容</th></tr></thead><tbody>{lis}</tbody></table></div>'''
    open(os.path.join(OUT, "changelog.html"), "w", encoding="utf-8").write(page("更新履歴", body, "総合型選抜ナビのデータ更新履歴。"))

    # ---- sitemap / robots
    urls = [f'{CFG["site_origin"]}/'] + [f'{CFG["site_origin"]}/univ/{s}.html' for n, s in SLUGS.items() if n in by_univ] \
         + [f'{CFG["site_origin"]}/about.html', f'{CFG["site_origin"]}/changelog.html']
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
         "".join(f"<url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls) + "</urlset>"
    open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write(sm)
    open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\nSitemap: {CFG['site_origin']}/sitemap.xml\n")
    print(f"build OK: {len(by_univ)}大学 / {len(exam)}行 -> site/")

if __name__ == "__main__":
    build()
