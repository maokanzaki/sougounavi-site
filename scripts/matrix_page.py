# -*- coding: utf-8 -*-
"""マトリクス型トップページ＋出願カレンダーの生成（元Manusサイト同等UI＋検証バッジ）"""
import json, re, html

FIELDS = ["法学・政治系","経済・経営・商学系","文学・人文・歴史系","外国語・国際系",
          "社会・メディア・観光系","心理・教育・福祉系","理学・工学・建築系","農学・環境・生物系",
          "医療・保健・スポーツ系","芸術・デザイン・表現系","文理融合・総合系"]
FIELD_SHORT = ["法学\n政治","経済\n経営商","文学\n人文歴史","外国語\n国際","社会\nメディア観光",
               "心理\n教育福祉","理学\n工学建築","農学\n環境生物","医療\n保健スポーツ","芸術\nデザイン","文理融合\n総合"]

def esc(s): return html.escape((s or "").strip())

def month_of(datestr):
    m = re.match(r"\d{4}/(\d{1,2})/", datestr or "")
    return int(m.group(1)) if m else None

def build_dataset(exam, master, slugs):
    anaba = {}
    for m in master:
        for mm in re.finditer(r"([^、,\s]+?)\(([\d.]+)倍\)", m.get("穴場学部（倍率2倍以下）") or ""):
            anaba[(m["大学名"], mm.group(1))] = mm.group(2)
    unis, order = {}, []
    for m in master:
        n = m["大学名"]
        if n not in slugs: continue
        order.append(n)
        unis[n] = {"name": n, "slug": slugs[n], "group": m["大学群"], "sched": (m.get("スケジュール概要") or "")[:60],
                   "cells": {f: {} for f in FIELDS}, "details": {}, "months": set()}
    for r in exam:
        n = r.get("大学名")
        if n not in unis: continue
        u = unis[n]
        fac = (r.get("学部名") or "").strip()
        field = (r.get("学問系統") or "").strip()
        typ = r.get("入試種別") or ""
        is_s = "総合型" in typ; is_k = "推薦" in typ
        if field in u["cells"] and fac and fac not in ("実施なし",):
            c = u["cells"][field].setdefault(fac, {"s": False, "k": False, "anaba": anaba.get((n, fac), "")})
            c["s"] |= is_s; c["k"] |= is_k
        mo = month_of(r.get("出願開始日"))
        if mo: u["months"].add(mo)
        u["details"].setdefault(fac, []).append({
            "hs": r.get("入試方式名称"), "typ": typ, "bs": r.get("募集人数"), "br": r.get("倍率"),
            "by": r.get("倍率年度"), "pd": (f'{r.get("出願開始日","")}〜{r.get("出願締切日","")}').strip("〜"),
            "yk": r.get("出願要件"), "sk": r.get("選考方法"), "gr": (r.get("信頼度") or "C").strip() or "C",
            "src": (r.get("情報ソースURL") or "").split(",")[0].strip(), "ck": r.get("最終確認日") or "", "field": field})
    out = []
    for n in order:
        u = unis[n]; u["months"] = sorted(u["months"])
        u["cells"] = {f: [dict(fac=k, **v) for k, v in u["cells"][f].items()] for f in FIELDS if u["cells"][f]}
        out.append(u)
    return out

def render_index(dataset, cfg, n_exam):
    groups, seen = [], set()
    for u in dataset:
        if u["group"] not in seen: seen.add(u["group"]); groups.append(u["group"])
    n_s = sum(1 for u in dataset for f in u["cells"].values() for c in f if c["s"])
    n_k = sum(1 for u in dataset for f in u["cells"].values() for c in f if c["k"])
    n_a = sum(1 for u in dataset for f in u["cells"].values() for c in f if c["anaba"])
    data_json = json.dumps({"unis": dataset, "fields": FIELDS, "groups": groups},
                           ensure_ascii=False, separators=(",", ":"))
    heads = "".join(f'<th class="fld">{esc(fs).replace(chr(10), "<br>")}</th>' for fs in FIELD_SHORT)
    return f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(cfg["site_name"])}｜総合型選抜・学校推薦型選抜の大学別データベース</title>
<meta name="description" content="総合型選抜（旧AO入試）・学校推薦型選抜を実施する全国48大学を学問系統×大学のマトリクスで一覧。募集人数・倍率・出願期間を公式募集要項と照合して掲載。">
<link href="https://fonts.googleapis.com/css2?family=BIZ+UDPGothic:wght@400;700&family=Noto+Sans+JP:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/matrix.css">
</head>
<body>
<div class="hero">
<div class="hero-in">
<h1>総合型選抜ナビ</h1>
<p>総合型選抜・学校推薦型選抜を実施している大学・学部を一覧で確認。各セルをクリックすると、募集人数・出願要件・倍率・出願期間の詳細（公式要項との照合状況つき）が表示されます。</p>
<div class="stats">
<span class="stat"><b>{len(dataset)}</b> 大学収録</span>
<span class="stat"><b>{n_s}</b> 総合型選抜</span>
<span class="stat"><b>{n_k}</b> 学校推薦型選抜</span>
<span class="stat star">★ <b>{n_a}</b> 穴場学部</span>
<a class="stat btn" href="calendar.html">出願カレンダー</a>
<a class="stat btn2" href="about.html">データについて</a>
</div>
</div>
</div>
<div class="toolbar">
<input id="q" type="search" placeholder="大学名・学部名で検索...">
<div class="seg" id="typeseg"><button data-v="" class="on">すべて</button><button data-v="s">総合型選抜</button><button data-v="k">学校推薦型</button></div>
<div class="seg" id="season"><button data-v="" class="on">全期間</button><button data-v="8,9">夏（8〜9月）</button><button data-v="10,11">秋（10〜11月）</button><button data-v="12,1">冬（12〜1月）</button></div>
<button id="anabaonly" class="tgl">★ 穴場学部のみ</button>
<button id="expand" class="tgl2">全展開</button><button id="collapse" class="tgl2">全折畳</button>
</div>
<div class="legend"><span><i class="dot ds"></i>総合型選抜</span><span><i class="dot dk"></i>学校推薦型</span><span><i class="chip-mini both"></i>両方あり</span><span><i class="chip-mini an">★</i>穴場（倍率2倍以下・大学公表の前年度倍率ベース）</span><span class="right">セルをクリックで詳細表示</span></div>
<div class="matrix-wrap"><table class="matrix" id="mx">
<thead><tr><th class="uni-h">大学名</th>{heads}<th class="fld">出願時期</th></tr></thead>
<tbody id="mxbody"></tbody>
</table></div>
<div id="modal" class="modal" hidden><div class="modal-bg"></div><div class="modal-card"><button class="modal-x">×</button><div id="modal-body"></div></div></div>
<div id="cmpbar" class="cmpbar" hidden><span id="cmpcount"></span><button id="cmpshow">比較表を表示</button><button id="cmpclear">全解除</button></div>
<footer class="foot">
<p>運営: {esc(cfg["operator"])}｜本サイトは各大学の公式募集要項に基づき作成し、行ごとに検証状況を明示しています。出願の際は必ず大学公式サイトをご確認ください。</p>
<p><a href="about.html">データポリシー・免責事項</a>｜<a href="changelog.html">更新履歴</a></p>
</footer>
<script id="DATA" type="application/json">{data_json}</script>
<script src="assets/matrix.js"></script>
</body></html>'''

MATRIX_CSS = '''
:root{--navy:#1b2a4a;--navy2:#31538f;--ink:#22304a;--line:#dbe3ee;--s:#22a06b;--k:#3b82d6;--anaba:#b7791f;}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:"BIZ UDPGothic","Noto Sans JP",sans-serif;color:var(--ink);background:#f6f8fb;font-size:14px;line-height:1.6}
.hero{background:linear-gradient(120deg,#101d38 0%,#1b2a4a 55%,#2a3f6b 100%);color:#fff;padding:46px 24px 38px}
.hero-in{max-width:1200px;margin:0 auto}
.hero h1{font-size:34px;letter-spacing:.04em;margin-bottom:10px}
.hero p{max-width:640px;color:#d6e0f0;font-size:14px}
.stats{display:flex;gap:10px;margin-top:18px;flex-wrap:wrap}
.stat{background:rgba(255,255,255,.09);border:1px solid rgba(255,255,255,.25);padding:8px 14px;border-radius:8px;font-size:13px;color:#e8eef8}
.stat b{font-size:16px;margin-right:4px}
.stat.star{border-color:#e3b34c;color:#ffe9b8}
.stat.btn{background:#fff;color:var(--navy);text-decoration:none;font-weight:700}
.stat.btn2{color:#fff;text-decoration:none}
.toolbar{position:sticky;top:0;z-index:30;display:flex;gap:10px;align-items:center;background:#fff;border-bottom:1px solid var(--line);padding:10px 16px;flex-wrap:wrap}
.toolbar input{padding:9px 12px;border:1px solid var(--line);border-radius:8px;min-width:230px;font-size:13px}
.seg{display:flex;border:1px solid var(--line);border-radius:8px;overflow:hidden}
.seg button{border:0;background:#fff;padding:8px 12px;font-size:12.5px;cursor:pointer;color:var(--ink)}
.seg button.on{background:var(--navy);color:#fff}
.tgl,.tgl2{border:1px solid var(--line);background:#fff;border-radius:8px;padding:8px 12px;font-size:12.5px;cursor:pointer}
.tgl.on{background:#fff7e3;border-color:var(--anaba);color:var(--anaba);font-weight:700}
.legend{max-width:1400px;margin:8px auto 0;padding:0 16px;display:flex;gap:16px;font-size:12px;color:#5a6a85;align-items:center;flex-wrap:wrap}
.legend .right{margin-left:auto}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:4px}
.ds{background:var(--s)}.dk{background:var(--k)}
.chip-mini{display:inline-block;padding:0 6px;border-radius:6px;font-size:10px;margin-right:4px;border:1px solid var(--line)}
.chip-mini.both{background:#efe9fb;width:14px;height:10px}
.chip-mini.an{background:#fff7e3;border-color:#e3b34c;color:var(--anaba)}
.matrix-wrap{max-width:1400px;margin:10px auto 40px;padding:0 16px;overflow-x:auto}
table.matrix{border-collapse:separate;border-spacing:0;width:100%;background:#fff;border:1px solid var(--line);border-radius:12px;overflow:hidden;min-width:1150px}
.matrix th{background:#fff;border-bottom:2px solid var(--line);padding:10px 6px;font-size:11.5px;color:var(--navy2);text-align:center;position:sticky;top:57px}
.matrix th.uni-h{text-align:left;padding-left:14px;min-width:130px}
.matrix td{border-bottom:1px solid #edf1f7;padding:6px 4px;text-align:center;vertical-align:middle;font-size:12px}
.matrix td.uni{font-weight:700;text-align:left;padding-left:14px;white-space:nowrap}
.matrix td.uni a{color:var(--ink);text-decoration:none}
.matrix td.uni a:hover{color:var(--navy2)}
.matrix td.uni .anaba-star{color:#e3a93c;margin-left:3px}
.matrix td.sched{font-size:11px;color:#7a8aa5;text-align:left;min-width:150px;max-width:170px;line-height:1.5}
tr.grp td{background:#f2f5fa;border-bottom:1px solid var(--line);text-align:left;padding:8px 14px;font-weight:700;color:var(--navy);cursor:pointer;font-size:13px}
tr.grp td .cnt{color:#8a99b5;font-weight:400;font-size:11.5px;margin-left:6px}
tr.grp td .tri{display:inline-block;transition:transform .15s;margin-right:6px}
tr.grp.closed td .tri{transform:rotate(-90deg)}
.cell{display:inline-block;background:#eaf7f0;border:1px solid #bfe5d2;border-radius:8px;padding:3px 8px;margin:2px;cursor:pointer;line-height:1.35;min-width:56px}
.cell:hover{filter:brightness(.96)}
.cell.k{background:#eaf1fb;border-color:#bfd4f0}
.cell.both{background:#f0eafb;border-color:#d3c4ef}
.cell.an{background:#fff7e3;border-color:#e3b34c;position:relative}
.cell.an .ar{color:var(--anaba);font-weight:700;font-size:10.5px;display:block}
.cell .dots{display:block;line-height:1}
.cell .dots i{display:inline-block;width:6px;height:6px;border-radius:50%;margin:0 1px}
.empty{color:#c3cddd}
.modal[hidden]{display:none}
.modal{position:fixed;inset:0;z-index:60}
.modal-bg{position:absolute;inset:0;background:rgba(12,20,38,.55)}
.modal-card{position:relative;max-width:880px;margin:5vh auto;background:#fff;border-radius:14px;max-height:88vh;overflow:auto;padding:26px 28px;box-shadow:0 18px 60px rgba(0,0,0,.3)}
.modal-x{position:absolute;top:12px;right:14px;border:0;background:#eef2f8;border-radius:50%;width:32px;height:32px;font-size:17px;cursor:pointer}
.modal h2{color:var(--navy);font-size:19px;margin-bottom:2px}
.modal .sub{color:#7a8aa5;font-size:12px;margin-bottom:12px}
.hoshiki{border:1px solid var(--line);border-radius:10px;padding:12px 14px;margin:10px 0}
.hoshiki h3{font-size:14px;color:var(--navy);margin-bottom:6px}
.hoshiki .kv{display:grid;grid-template-columns:86px 1fr;gap:3px 10px;font-size:12.5px}
.hoshiki .kv dt{color:#7a8aa5}
.hoshiki .kv dd{margin:0}
.badge{display:inline-block;font-size:10.5px;padding:1px 8px;border-radius:4px;margin-left:8px;vertical-align:1px}
.badge.A{background:var(--navy);color:#fff}
.badge.B{background:#e8eef6;color:var(--navy);border:1px solid var(--navy2)}
.badge.C{background:#eee;color:#8a8f98;border:1px solid #ccc}
.hoshiki.c{opacity:.72;background:#fafbfc}
.srcline{font-size:11px;color:#7a8aa5;margin-top:6px}
.modal .actions{display:flex;gap:10px;margin-top:14px}
.modal .actions a,.modal .actions button{border:1px solid var(--navy2);color:var(--navy2);background:#fff;border-radius:8px;padding:8px 14px;font-size:12.5px;text-decoration:none;cursor:pointer}
.modal .actions .primary{background:var(--navy);color:#fff;border-color:var(--navy)}
.cmpbar[hidden]{display:none}
.cmpbar{position:fixed;bottom:16px;left:50%;transform:translateX(-50%);background:var(--navy);color:#fff;border-radius:12px;padding:10px 18px;display:flex;gap:14px;align-items:center;z-index:50;box-shadow:0 10px 30px rgba(0,0,0,.3)}
.cmpbar button{border:1px solid rgba(255,255,255,.5);background:transparent;color:#fff;border-radius:8px;padding:6px 12px;cursor:pointer;font-size:12.5px}
.cmp-table{width:100%;border-collapse:collapse;font-size:12px;margin-top:10px}
.cmp-table th{background:var(--navy);color:#fff;padding:6px 8px;font-size:11.5px}
.cmp-table td{border:1px solid var(--line);padding:6px 8px;vertical-align:top}
.foot{max-width:1200px;margin:30px auto;padding:0 16px 40px;color:#7a8aa5;font-size:12px;text-align:center}
.foot a{color:var(--navy2)}
@media(max-width:760px){.hero h1{font-size:24px}.toolbar{gap:6px}.matrix th{top:104px}}
'''

MATRIX_JS = r'''
const DATA=JSON.parse(document.getElementById("DATA").textContent);
const GB=["A","B"];const state={q:"",typ:"",season:[],anaba:false};
const grades={A:"確認済 2027",B:"確認済 2026",C:"未検証"};
let cmp=[];
function cellHTML(u,f,c){
  const cls=c.anaba?"an":(c.s&&c.k?"both":(c.k&&!c.s?"k":""));
  const dots=`<span class="dots">${c.s?'<i style="background:var(--s)"></i>':""}${c.k?'<i style="background:var(--k)"></i>':""}</span>`;
  const ar=c.anaba?`<span class="ar">★ ${c.anaba}倍</span>`:"";
  return `<span class="cell ${cls}" data-u="${u.name}" data-f="${f}" data-fac="${c.fac}">${c.fac}${ar}${dots}</span>`;
}
function uniMatch(u){
  const q=state.q;
  let facHit=!q||u.name.includes(q);
  if(q&&!facHit){for(const f in u.cells){if(u.cells[f].some(c=>c.fac.includes(q))){facHit=true;break}}}
  if(!facHit)return false;
  if(state.typ){let ok=false;for(const f in u.cells){if(u.cells[f].some(c=>c[state.typ])){ok=true;break}}if(!ok)return false}
  if(state.season.length&&!u.months.some(m=>state.season.includes(m)))return false;
  if(state.anaba){let ok=false;for(const f in u.cells){if(u.cells[f].some(c=>c.anaba)){ok=true;break}}if(!ok)return false}
  return true;
}
function render(){
  const tb=document.getElementById("mxbody");let out="";
  DATA.groups.forEach(g=>{
    const us=DATA.unis.filter(u=>u.group===g&&uniMatch(u));
    if(!us.length)return;
    out+=`<tr class="grp" data-g="${g}"><td colspan="${DATA.fields.length+2}"><span class="tri">▼</span>${g}<span class="cnt">（${us.length}校）</span></td></tr>`;
    us.forEach(u=>{
      const hasAn=Object.values(u.cells).some(a=>a.some(c=>c.anaba));
      out+=`<tr class="uni-row" data-g="${g}"><td class="uni"><a href="univ/${u.slug}.html">${u.name}</a>${hasAn?'<span class="anaba-star">★</span>':""}</td>`;
      DATA.fields.forEach(f=>{
        const cs=(u.cells[f]||[]).filter(c=>{
          if(state.typ&&!c[state.typ])return false;
          if(state.anaba&&!c.anaba)return false;
          if(state.q&&!u.name.includes(state.q)&&!c.fac.includes(state.q))return false;
          return true});
        out+=`<td>${cs.length?cs.map(c=>cellHTML(u,f,c)).join(""):'<span class="empty">—</span>'}</td>`;
      });
      out+=`<td class="sched">${u.sched||""}</td></tr>`;
    });
  });
  tb.innerHTML=out||`<tr><td colspan="${DATA.fields.length+2}" style="padding:30px;color:#8a99b5">条件に該当する大学がありません</td></tr>`;
}
function openModal(uname,fac){
  const u=DATA.unis.find(x=>x.name===uname);
  const items=(u.details[fac]||[]);
  let h=`<h2>${u.name}｜${fac}</h2><div class="sub">${u.group}｜クリックした学部の入試方式一覧（検証状況・出典つき）</div>`;
  items.forEach(it=>{
    h+=`<div class="hoshiki ${it.gr==="C"?"c":""}"><h3>${it.hs||""}<span class="badge ${it.gr}">${grades[it.gr]}</span></h3>
    <dl class="kv"><dt>入試種別</dt><dd>${it.typ||""}</dd>
    <dt>募集人数</dt><dd>${it.bs||"—"}</dd>
    <dt>倍率</dt><dd>${it.br||"—"}${it.by?`（${it.by}）`:""}</dd>
    <dt>出願期間</dt><dd>${it.pd||"—"}</dd>
    <dt>出願要件</dt><dd>${it.yk||"—"}</dd>
    <dt>選考方法</dt><dd>${it.sk||"—"}</dd></dl>
    <div class="srcline">${it.src&&it.src.startsWith("http")?`<a href="${it.src}" rel="noopener nofollow" target="_blank">出典（公式）</a>`:""}${it.ck?`　最終確認: ${it.ck}`:""}${it.gr==="C"?"　※公式要項での再確認作業中の参考情報です":""}</div></div>`;
  });
  h+=`<div class="actions"><a class="primary" href="univ/${u.slug}.html">${u.name}の全方式を見る</a><button id="addcmp">比較リストに追加</button></div>`;
  document.getElementById("modal-body").innerHTML=h;
  document.getElementById("modal").hidden=false;
  document.getElementById("addcmp").onclick=()=>{addCmp(uname,fac)};
}
function addCmp(uname,fac){
  if(cmp.length>=6){alert("比較は最大6件までです");return}
  if(!cmp.some(c=>c[0]===uname&&c[1]===fac))cmp.push([uname,fac]);
  document.getElementById("modal").hidden=true;updateCmpbar();
}
function updateCmpbar(){
  const bar=document.getElementById("cmpbar");
  bar.hidden=cmp.length===0;
  document.getElementById("cmpcount").textContent=`${cmp.length}件選択中（最大6件）`;
}
function showCmp(){
  let h=`<h2>比較表</h2><div class="sub">選択した学部の主要項目を並べて比較</div><div style="overflow-x:auto"><table class="cmp-table"><tr><th>大学/学部</th><th>方式</th><th>募集</th><th>倍率</th><th>出願期間</th><th>検証</th></tr>`;
  cmp.forEach(([un,fac])=>{
    const u=DATA.unis.find(x=>x.name===un);
    (u.details[fac]||[]).forEach(it=>{
      h+=`<tr><td><b>${un}</b><br>${fac}</td><td>${it.hs||""}</td><td>${it.bs||"—"}</td><td>${it.br||"—"}${it.by?`<br><span style="color:#7a8aa5">${it.by}</span>`:""}</td><td>${it.pd||"—"}</td><td><span class="badge ${it.gr}">${grades[it.gr]}</span></td></tr>`;
    });
  });
  h+=`</table></div><div class="actions"><button id="cmpclear2">比較リストを全解除</button></div>`;
  document.getElementById("modal-body").innerHTML=h;
  document.getElementById("modal").hidden=false;
  document.getElementById("cmpclear2").onclick=()=>{cmp=[];updateCmpbar();document.getElementById("modal").hidden=true};
}
document.addEventListener("click",e=>{
  const cell=e.target.closest(".cell");
  if(cell){openModal(cell.dataset.u,cell.dataset.fac);return}
  const grp=e.target.closest("tr.grp");
  if(grp){grp.classList.toggle("closed");
    document.querySelectorAll(`tr.uni-row[data-g="${grp.dataset.g}"]`).forEach(r=>r.style.display=grp.classList.contains("closed")?"none":"");return}
  if(e.target.classList.contains("modal-bg")||e.target.classList.contains("modal-x")){document.getElementById("modal").hidden=true}
});
document.getElementById("q").addEventListener("input",e=>{state.q=e.target.value.trim();render()});
document.querySelectorAll("#typeseg button").forEach(b=>b.onclick=()=>{
  document.querySelectorAll("#typeseg button").forEach(x=>x.classList.remove("on"));b.classList.add("on");
  state.typ=b.dataset.v==="s"?"s":b.dataset.v==="k"?"k":"";render()});
document.querySelectorAll("#season button").forEach(b=>b.onclick=()=>{
  document.querySelectorAll("#season button").forEach(x=>x.classList.remove("on"));b.classList.add("on");
  state.season=b.dataset.v?b.dataset.v.split(",").map(Number):[];render()});
document.getElementById("anabaonly").onclick=e=>{e.target.classList.toggle("on");state.anaba=e.target.classList.contains("on");render()};
document.getElementById("expand").onclick=()=>{document.querySelectorAll("tr.grp").forEach(g=>{g.classList.remove("closed")});document.querySelectorAll("tr.uni-row").forEach(r=>r.style.display="")};
document.getElementById("collapse").onclick=()=>{document.querySelectorAll("tr.grp").forEach(g=>{g.classList.add("closed")});document.querySelectorAll("tr.uni-row").forEach(r=>r.style.display="none")};
document.getElementById("cmpshow").onclick=showCmp;
document.getElementById("cmpclear").onclick=()=>{cmp=[];updateCmpbar()};
render();
'''

def render_calendar(exam, cfg, slugs):
    months = [8, 9, 10, 11, 12, 1, 2, 3]
    ev = {m: [] for m in months}
    for r in exam:
        mo = month_of(r.get("出願開始日"))
        if mo in ev and r.get("大学名") in slugs:
            ev[mo].append(r)
    secs = ""
    for m in months:
        rows = ev[m]
        if not rows:
            secs += f'<section class="mon"><h2>{m}月</h2><p class="none">この月に出願が始まる方式はありません</p></section>'
            continue
        lis = ""
        for r in sorted(rows, key=lambda x: (x.get("出願開始日") or "")):
            grade = (r.get("信頼度") or "C").strip() or "C"
            pd = f'{r.get("出願開始日","")}〜{r.get("出願締切日","")}'.strip("〜")
            lis += f'''<div class="ev {'c' if grade=='C' else ''}"><span class="date">{esc(pd)}</span>
<a href="univ/{slugs[r["大学名"]]}.html"><b>{esc(r["大学名"])}</b></a> {esc(r.get("学部名"))}｜{esc((r.get("入試方式名称") or "")[:28])}
<span class="badge {grade}">{ {'A':'確認済 2027','B':'確認済 2026','C':'未検証'}[grade] }</span></div>'''
        secs += f'<section class="mon"><h2>{m}月 <span class="cnt">{len(rows)}件の出願開始</span></h2>{lis}</section>'
    return f'''<!DOCTYPE html>
<html lang="ja"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>出願カレンダー｜{esc(cfg["site_name"])}</title>
<meta name="description" content="総合型選抜・学校推薦型選抜の出願開始月別カレンダー。48大学の出願期間を月別に一覧。">
<link href="https://fonts.googleapis.com/css2?family=BIZ+UDPGothic:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/matrix.css">
<style>
.calwrap{{max-width:960px;margin:20px auto 60px;padding:0 16px}}
.mon{{background:#fff;border:1px solid var(--line);border-radius:12px;padding:18px 20px;margin-bottom:16px}}
.mon h2{{color:var(--navy);font-size:18px;margin-bottom:10px}}
.mon .cnt{{font-size:12px;color:#8a99b5;font-weight:400}}
.ev{{border-left:3px solid var(--s);padding:6px 12px;margin:6px 0;font-size:13px;background:#fafcfe}}
.ev.c{{opacity:.65;border-left-color:#ccc}}
.ev .date{{display:inline-block;min-width:170px;color:var(--navy2);font-weight:700}}
.ev a{{color:var(--ink);text-decoration:none}}
.none{{color:#8a99b5;font-size:13px}}
</style></head>
<body>
<div class="hero" style="padding:30px 24px"><div class="hero-in"><h1>出願カレンダー</h1>
<p>出願が始まる月ごとの一覧です。日程は年度により変わるため、必ず各大学の最新の募集要項でご確認ください。</p>
<div class="stats"><a class="stat btn" href="index.html">マトリクス一覧に戻る</a></div></div></div>
<div class="calwrap">{secs}</div>
<footer class="foot"><p>運営: {esc(cfg["operator"])}｜<a href="about.html">データポリシー</a></p></footer>
</body></html>'''
