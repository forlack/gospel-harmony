#!/usr/bin/env python3
"""Generate a single self-contained index.html from data/harmony.json."""
import json, html, os, re, base64

H = json.load(open('data/harmony.json'))
DATA = json.dumps(H, ensure_ascii=False, separators=(',', ':'))

# Inline the favicon as a data URI so index.html stays a single self-contained file.
# Base64 rather than percent-encoding: the SVG contains double quotes (xmlns="...")
# which would otherwise terminate the surrounding HTML attribute.
_svg = re.sub(r'<!--.*?-->', '', open('favicon.svg').read(), flags=re.S)
FAVICON = base64.b64encode(re.sub(r'\n\s*', ' ', _svg).strip().encode()).decode()

TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>A Harmony of the Gospels</title>
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml;base64,__FAVICON__">
<style>
:root{
  --serif:"Iowan Old Style","Palatino Linotype",Palatino,"Book Antiqua",Georgia,serif;
  --sans:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
  --lh:1.5; --vgap:.36em;      /* line height, and gap between verse blocks */
  --sideW:min(30rem,42vw);     /* parallel panel width (desktop) */
  --sheetH:54vh;               /* parallel panel height (mobile sheet) */
}
/* ---- line spacing ---- */
:root[data-space="tight"]  {--lh:1.32; --vgap:.22em}
:root[data-space="snug"]   {--lh:1.5;  --vgap:.36em}
:root[data-space="normal"] {--lh:1.72; --vgap:.55em}
:root[data-space="relaxed"]{--lh:1.95; --vgap:.72em}
/* ---- dark themes ---- */
:root,:root[data-theme="candlelight"]{      /* warm amber on near-black */
  --bg:#14120f; --panel:#1b1815; --ink:#e8e2d8; --dim:#9c9287; --faint:#6b6258;
  --rule:#332e28; --accent:#d8a35f; --wj:#e08585; --sel:#2c2419;
}
:root[data-theme="slate"]{                  /* cool neutral grey-blue */
  --bg:#101418; --panel:#171c22; --ink:#dde3ea; --dim:#8d98a5; --faint:#5f6a76;
  --rule:#262d36; --accent:#7fb0d9; --wj:#e58f8f; --sel:#1d2733;
}
:root[data-theme="midnight"]{               /* deep indigo, higher contrast */
  --bg:#0a0a0f; --panel:#12121a; --ink:#e6e6f0; --dim:#9a9ab0; --faint:#66667e;
  --rule:#232333; --accent:#a98fe0; --wj:#ef8fa8; --sel:#1e1b2e;
}
/* ---- light themes ---- */
:root[data-theme="parchment"]{              /* warm cream, sepia ink */
  --bg:#faf8f4; --panel:#fffdf9; --ink:#201c17; --dim:#6d6459; --faint:#a99e90;
  --rule:#e2dacd; --accent:#8a5a2b; --wj:#a33; --sel:#f3e6d2;
}
:root[data-theme="paper"]{                  /* crisp white, neutral */
  --bg:#ffffff; --panel:#fafafa; --ink:#1a1a1a; --dim:#5c5c5c; --faint:#9a9a9a;
  --rule:#e6e6e6; --accent:#1a56b0; --wj:#c0392b; --sel:#eaf0fb;
}
*{box-sizing:border-box}
html,body{margin:0;height:100%}
body{background:var(--bg);color:var(--ink);font-family:var(--serif);
  -webkit-font-smoothing:antialiased;display:flex;flex-direction:column;overflow:hidden}

/* ---------- top bar ---------- */
header{display:flex;align-items:center;gap:12px;padding:11px 18px;border-bottom:1px solid var(--rule);
  background:var(--panel);font-family:var(--sans);font-size:15px;flex:0 0 auto;z-index:5}
header h1{font-family:var(--serif);font-size:20px;margin:0;font-weight:600;letter-spacing:.2px;white-space:nowrap}
/* the main toolbar reads larger than the settings bar below it */
header select,header button{font-size:15px;padding:7px 13px}
#tSet{font-size:19px;line-height:1;padding:6px 13px}
header .sp{flex:1}
button,select{font-family:var(--sans);font-size:12.5px;color:var(--ink);background:transparent;
  border:1px solid var(--rule);border-radius:6px;padding:5px 10px;cursor:pointer;
  white-space:nowrap;flex:0 0 auto}
button:hover,select:hover{border-color:var(--accent);color:var(--accent)}
button.on{background:var(--sel);border-color:var(--accent);color:var(--accent)}
/* the event selector is the only control allowed to shrink when space is short */
#jump{flex:1 1 auto;min-width:130px;max-width:400px}

/* ---------- layout ---------- */
main{flex:1;display:flex;min-height:0}
#reader{flex:1;overflow-y:auto;padding:34px 0 55vh;scroll-behavior:smooth;min-width:0}
.wrap{max-width:34rem;margin:0 auto;padding:0 24px}

/* ---------- event ---------- */
.event{margin:0 0 60px}
.ev-head{margin-bottom:20px;padding-bottom:12px;border-bottom:1px solid var(--rule)}
.ev-num{font-family:var(--sans);font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--faint)}
.ev-title{font-size:25px;line-height:1.25;margin:5px 0 10px;font-weight:600}
.ev-meta{font-family:var(--sans);font-size:12px;color:var(--dim);display:flex;flex-wrap:wrap;gap:7px;align-items:center}
.lead-tag{color:var(--accent);font-weight:600}
.par-tag{border:1px solid var(--rule);border-radius:20px;padding:2px 9px;cursor:pointer;background:transparent;
  font-size:11.5px;color:var(--dim);font-family:var(--sans)}
.par-tag:hover{border-color:var(--accent);color:var(--accent)}
.solo{color:var(--faint);font-style:italic}

/* ---------- text ---------- */
.text{font-size:19px;line-height:var(--lh);letter-spacing:.005em}
.v{cursor:pointer;border-radius:3px;padding:1px 0;transition:background .12s}
.v:hover{background:var(--sel)}
.v.active{background:var(--sel);box-shadow:inset 3px 0 0 var(--accent);padding-left:7px;margin-left:-10px}
.vn{font-family:var(--sans);font-size:10.5px;color:var(--faint);vertical-align:.42em;
  margin-right:3px;user-select:none;font-weight:600}
body.no-vn .vn{display:none}
.wj{color:var(--wj)}
.gap .nov{color:var(--faint);font-style:italic;font-family:var(--sans);font-size:12.5px}
.trblk{margin-bottom:22px}
.trblk+.trblk{padding-top:16px;border-top:1px dashed var(--rule)}
.trlabel{font-family:var(--sans);font-size:10.5px;letter-spacing:.13em;text-transform:uppercase;
  color:var(--faint);font-weight:600;margin-bottom:7px}
select:disabled{opacity:.45;cursor:not-allowed}
/* search box + results */
#q{flex:0 1 190px;min-width:110px;font-family:var(--sans);font-size:14px;
  padding:7px 12px;border:1px solid var(--rule);border-radius:6px;
  background:transparent;color:var(--ink)}
#q:focus{outline:none;border-color:var(--accent)}
#results{position:absolute;top:52px;left:0;right:0;max-height:62vh;overflow-y:auto;
  background:var(--panel);border-bottom:1px solid var(--rule);z-index:20;
  box-shadow:0 10px 30px rgba(0,0,0,.28);padding:8px 0}
#results[hidden]{display:none}
.res{display:block;width:100%;text-align:left;border:0;border-radius:0;background:none;
  padding:9px 18px;cursor:pointer;font-family:var(--sans);border-bottom:1px solid var(--rule)}
.res:last-child{border-bottom:0}
.res:hover,.res.sel{background:var(--sel)}
.res .r1{font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--accent);
  font-weight:700;margin-bottom:3px}
.res .r2{font-family:var(--serif);font-size:15px;color:var(--ink);line-height:1.45}
.res .r2 mark{background:transparent;color:var(--accent);font-weight:700}
.res .r3{font-size:11.5px;color:var(--faint);margin-top:3px}
.resnote{padding:10px 18px;font-family:var(--sans);font-size:12.5px;color:var(--faint)}

/* the event picker gets its own row on a phone, where the header has no room */
#navbar{display:none;padding:8px 12px;border-bottom:1px solid var(--rule);
  background:var(--panel);flex:0 0 auto;z-index:4}
#navbar #jump{width:100%;max-width:none;font-size:15px}
#prev,#next{font-size:19px;line-height:1;padding:4px 12px}

/* drag handle between the reading column and the parallel panel */
#grip{flex:0 0 7px;cursor:col-resize;background:transparent;position:relative;
  display:none;touch-action:none}
body.panel #grip{display:block}
#grip::before{content:"";position:absolute;inset:0 3px;background:var(--rule);
  transition:background .15s}
#grip:hover::before,#grip.drag::before{background:var(--accent)}
#grip:focus-visible{outline:2px solid var(--accent);outline-offset:-2px}
body.resizing{user-select:none;cursor:col-resize}
body.resizing.rows{cursor:row-resize}

/* sources & credits dialog */
#about{position:fixed;inset:0;z-index:40;background:rgba(0,0,0,.55);
  display:flex;align-items:center;justify-content:center;padding:22px}
#about[hidden]{display:none}
.sheetbox{background:var(--panel);border:1px solid var(--rule);border-radius:12px;
  max-width:41rem;width:100%;max-height:86vh;overflow-y:auto;padding:22px 26px 26px;
  box-shadow:0 20px 60px rgba(0,0,0,.4);font-family:var(--sans);font-size:13.5px;
  line-height:1.62;color:var(--dim)}
.ab-head{display:flex;align-items:center;gap:12px;margin-bottom:6px}
.ab-head h2{font-family:var(--serif);font-size:21px;color:var(--ink);margin:0;flex:1;font-weight:600}
.sheetbox h3{font-size:10.5px;letter-spacing:.15em;text-transform:uppercase;
  color:var(--accent);font-weight:700;margin:22px 0 7px}
.sheetbox p{margin:0 0 10px}
.sheetbox ul{margin:0 0 10px;padding-left:19px}
.sheetbox li{margin-bottom:4px}
.sheetbox b{color:var(--ink);font-weight:600}
.sheetbox a{color:var(--accent)}
.ab-cite{font-family:var(--serif);font-size:16px;color:var(--ink);line-height:1.5;
  border-left:3px solid var(--accent);padding-left:13px;margin-bottom:12px}
.ab-foot{margin-top:20px;padding-top:13px;border-top:1px solid var(--rule);
  font-size:12px;color:var(--faint)}

/* section divider in the reading stream */
.sect{margin:0 0 34px;padding-bottom:9px;border-bottom:2px solid var(--accent)}
.sect .s1{font-family:var(--sans);font-size:10.5px;letter-spacing:.18em;
  text-transform:uppercase;color:var(--faint);font-weight:600}
.sect .s2{font-family:var(--serif);font-size:27px;font-weight:600;margin-top:4px;color:var(--accent)}

/* Collapsible settings bar. The 1fr -> 0fr grid row animates to the bar's natural
   height, which display:none or a guessed max-height cannot do. */
#settings{display:grid;grid-template-rows:1fr;background:var(--panel);
  flex:0 0 auto;z-index:4;
  transition:grid-template-rows .3s cubic-bezier(.4,0,.2,1),opacity .22s ease}
#settings.hide{grid-template-rows:0fr;opacity:0}
/* The clipping element must carry no padding or border of its own: those would keep
   it 23px tall even at a 0fr row. min-height:0 defeats grid's default min-height:auto.
   All spacing therefore lives on .setrow, one level further in. */
#settings>.setinner{overflow:hidden;min-height:0}
#settings .setrow{display:flex;flex-wrap:wrap;align-items:center;justify-content:flex-end;
  gap:8px 20px;padding:11px 18px;border-bottom:1px solid var(--rule);font-family:var(--sans)}
@media (prefers-reduced-motion:reduce){#settings{transition:none}}

/* ---------- narrow screens ---------- */
@media (max-width:620px){
  /* the title goes first, then the picker and search move out of the header entirely */
  header h1{display:none}
  #navbar{display:block}
  #settings #q{flex:1 1 100%;min-width:0;font-size:15px}
  header{gap:7px;padding:9px 12px}
  header select,header button{font-size:14px;padding:6px 9px}
  #jump{flex:1 1 auto;min-width:0;max-width:none}
  #q{flex:1 1 80px;min-width:0}
  #tSet{padding:6px 10px}
  /* left-aligned reads better once the row wraps onto several lines */
  #settings .setrow{justify-content:flex-start;gap:8px 14px;padding:10px 12px}
  .wrap{padding:0 18px}
  .text{font-size:18px}
  .ev-title{font-size:22px}
  .sect .s2{font-size:23px}
  #reader{padding-top:24px}
  #results{top:51px}
}
.grp{display:inline-flex;align-items:center;gap:6px}
/* About sits hard left; everything else stays right-aligned */
.abgrp{margin-right:auto}
.grp label{font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;
  color:var(--faint);font-weight:600;margin-right:1px}
#cmpSet{display:none;gap:5px;align-items:center}
.chip{font-family:var(--sans);font-size:11.5px;padding:4px 9px;border-radius:20px;
  border:1px solid var(--rule);color:var(--faint);background:transparent;cursor:pointer}
.chip.on{border-color:var(--accent);color:var(--accent);background:var(--sel)}
body.no-wj .wj{color:inherit}
.poet{display:block;margin-left:1.8em;text-indent:-.9em}
/* one verse per line, each starting a new block */
body.vbreak .text .v{display:block;margin:0 0 var(--vgap)}
body.vbreak .text .v.active{margin-left:-10px;padding-left:7px}
body.vbreak .text .v.poet{margin-left:1.8em}

/* ---------- sidebar ---------- */
#side{width:var(--sideW);flex:0 0 auto;border-left:1px solid var(--rule);background:var(--panel);
  overflow-y:auto;padding:22px 24px 40vh;display:none}
#side.open{display:block}
@media(max-width:900px){
  #side{position:fixed;inset:auto 0 0 0;width:100%;height:var(--sheetH);border-left:0;
    border-top:1px solid var(--rule);z-index:10;box-shadow:0 -8px 30px rgba(0,0,0,.16);
    padding:18px 18px 24px}
  #grip{position:fixed;left:0;right:0;bottom:var(--sheetH);height:22px;flex:none;
    cursor:row-resize;z-index:11;background:var(--panel);
    border-top:1px solid var(--rule)}
  #grip::before{inset:auto 0 0 0;height:100%;background:transparent}
  /* a visible pill, so it reads as a handle on touch */
  #grip::after{content:"";position:absolute;left:50%;top:9px;width:42px;height:4px;
    margin-left:-21px;border-radius:3px;background:var(--faint)}
  #grip:hover::before,#grip.drag::before{background:transparent}
  #grip.drag::after{background:var(--accent)}
  /* keep the last lines of text clear of the sheet */
  body.sheet #reader{padding-bottom:calc(var(--sheetH) + 6vh)}
}
.side-head{display:flex;align-items:baseline;gap:10px;margin-bottom:4px;position:sticky;top:-22px;
  background:var(--panel);padding:22px 0 8px;margin-top:-22px}
.side-head h2{font-family:var(--sans);font-size:11px;letter-spacing:.14em;text-transform:uppercase;
  color:var(--faint);margin:0;font-weight:600}
.side-head .sp{flex:1}
.side-sub{font-family:var(--sans);font-size:12px;color:var(--dim);margin:0 0 18px;line-height:1.5}
.acct{margin-bottom:26px;padding-bottom:22px;border-bottom:1px solid var(--rule)}
.acct:last-child{border-bottom:0}
.acct h3{font-family:var(--sans);font-size:12px;letter-spacing:.09em;text-transform:uppercase;
  color:var(--accent);margin:0 0 9px;font-weight:700}
.acct h3 span{color:var(--faint);font-weight:500;letter-spacing:0;text-transform:none;margin-left:6px}
.acct .text{font-size:16.5px;line-height:var(--lh)}
/* row-level parallel block: what lines up with the clicked verse */
.rowpar{border:1px solid var(--accent);border-radius:9px;padding:13px 15px 4px;
  margin-bottom:24px;background:var(--sel)}
.rowhead{font-family:var(--sans);font-size:10.5px;letter-spacing:.13em;
  text-transform:uppercase;color:var(--accent);font-weight:700;margin-bottom:10px}
.rowacct{margin-bottom:12px}
.rowacct h4{font-family:var(--sans);font-size:11.5px;letter-spacing:.06em;
  text-transform:uppercase;color:var(--dim);margin:0 0 5px;font-weight:700}
.rowacct h4 span{color:var(--faint);font-weight:500;text-transform:none;letter-spacing:0}
.rowacct .text{font-size:16px;line-height:var(--lh)}
.rowpar .empty{margin:0 0 12px}
.acct .v{cursor:default}
.acct .v:hover{background:transparent}
.empty{color:var(--faint);font-style:italic;font-family:var(--sans);font-size:13px;line-height:1.6}
#reader::-webkit-scrollbar,#side::-webkit-scrollbar{width:9px}
#reader::-webkit-scrollbar-thumb,#side::-webkit-scrollbar-thumb{background:var(--rule);border-radius:5px}
footer{font-family:var(--sans);font-size:11.5px;color:var(--faint);line-height:1.7;
  border-top:1px solid var(--rule);padding-top:16px;margin-top:10px}
footer a{color:var(--dim)}
</style>
</head>
<body>
<header>
  <h1>Harmony of the Gospels</h1>
  <button id="prev" title="Previous event (k)" aria-label="Previous event">&#8249;</button>
  <button id="next" title="Next event (j)" aria-label="Next event">&#8250;</button>
  <select id="jump" title="Jump to event"></select>
  <input id="q" type="search" placeholder="Search  /" autocomplete="off"
         title="Search text or a reference like John 3:16">
  <span class="sp"></span>
  <button id="tSet" title="Show or hide settings" aria-label="Settings">&#9776;</button>
</header>
<div id="navbar"></div>
<div id="results" hidden></div>
<div id="settings"><div class="setinner"><div class="setrow">
  <span class="grp abgrp">
    <button id="tAbout" title="Sources and credits">About</button></span>
  <span class="grp"><label for="tr">Translation</label>
    <select id="tr" title="Translation"></select></span>
  <span class="grp"><label>Compare</label>
    <button id="tBoth" title="Show translations side by side">Compare</button>
    <span id="cmpSet" title="Which translations to include"></span></span>
  <span class="grp"><label for="space">Spacing</label>
    <select id="space" title="Line spacing"></select></span>
  <span class="grp"><label for="theme">Theme</label>
    <select id="theme" title="Theme"></select></span>
  <span class="grp"><label>Text</label>
    <button id="tPara" title="Start each verse on its own line">&para;</button>
    <button id="tVn"  class="on" title="Show verse numbers">123</button>
    <button id="tWj"  class="on" title="Words of Jesus in red">Red letter</button></span>
</div></div></div>
<div id="about" hidden><div class="sheetbox">
  <div class="ab-head">
    <h2>Sources &amp; Credits</h2>
    <button id="abClose" aria-label="Close">&#10005;</button>
  </div>

  <h3>The harmony</h3>
  <p class="ab-cite"><b>Robert M. Sutherland</b>, <i>A Four-column Parallel and
  Chronological Harmony of the Gospels of Matthew, Mark, Luke and John</i> (2020).</p>
  <p>This application is a reading interface built on Sutherland's scholarship. The
  division of the gospels into <b>136 events</b>, their chronological ordering, their
  titles, the parallel references for each event, and the <b>verse-by-verse alignment</b>
  between the gospels are all his work, taken from that book's four-column tables. The
  ordering follows his stated argument for the priority of Matthew over Mark.</p>
  <p>The author permits reproduction of his work in any form provided his authorship is
  acknowledged. This page is published on that basis, with thanks.</p>
  <p><a id="abPdf" href="https://ebible.org/eng-web/helps/ParallelGospels.pdf"
        target="_blank" rel="noopener">Read the original PDF (ebible.org)</a></p>

  <h3>The biblical text</h3>
  <p>Scripture here is <b>not</b> taken from Sutherland's book, which uses the World
  English Bible. It is drawn independently from the USFM releases at
  <a href="https://ebible.org" target="_blank" rel="noopener">eBible.org</a>:</p>
  <ul>
    <li><b>King James Version</b> (1769 standardised text) — public domain.</li>
    <li><b>Berean Standard Bible</b> — released to the public domain by BSB Publishing.</li>
  </ul>

  <h3>Icon</h3>
  <p>Head of Christ by <i>parkjisun</i> (the Noun Project), <b>CC0 / public domain</b>,
  via Wikimedia Commons. Recoloured and framed.</p>

  <p class="ab-foot">Greek text, textual apparatus and the author's commentary from the
  original work are not reproduced here.</p>
</div></div>
<main>
  <div id="reader"><div class="wrap" id="stream"></div></div>
  <div id="grip" role="separator" aria-label="Resize parallel panel" tabindex="0"></div>
  <aside id="side"></aside>
</main>

<script>
const BUNDLE = __DATA__;
const EVENTS = BUNDLE.events;
const TRANSLATIONS = BUNDLE.meta.translations;
const NAMES = {MAT:"Matthew",MRK:"Mark",LUK:"Luke",JHN:"John"};
const SECTIONS = BUNDLE.meta.sections || [];
let active = null;
let pinned = false;   // true once you click a verse, so scrolling won't steal the panel

const THEMES = [
  {id:"candlelight", name:"Candlelight", group:"Dark"},
  {id:"slate",       name:"Slate",       group:"Dark"},
  {id:"midnight",    name:"Midnight",    group:"Dark"},
  {id:"parchment",   name:"Parchment",   group:"Light"},
  {id:"paper",       name:"Paper",       group:"Light"},
];

const SPACINGS = [
  {id:"tight",   name:"Tight"},
  {id:"snug",    name:"Snug"},
  {id:"normal",  name:"Normal"},
  {id:"relaxed", name:"Relaxed"},
];

/* ---------- persisted settings + reading position ---------- */
const PKEY = "harmony.prefs";
const DEFAULTS = {theme:"slate", space:"snug", tr:BUNDLE.meta.base,
                  both:true,                         // compare mode on...
                  cmp:[BUNDLE.meta.base],            // ...but with the base text alone
                  settings:true,                     // settings bar visible?
                  vbreak:true,                       // one verse per line
                  noVn:false, noWj:false,            // verse numbers and red letter on
                  scrollTop:0, activeRef:null, activeEvent:null};
let prefs = Object.assign({}, DEFAULTS);
try{ Object.assign(prefs, JSON.parse(localStorage.getItem(PKEY)||"{}")); }catch(e){}

let saveTimer = null;
function savePrefs(){
  clearTimeout(saveTimer);
  saveTimer = setTimeout(()=>{
    try{ localStorage.setItem(PKEY, JSON.stringify(prefs)); }catch(e){}
  },200);
}
function applyTheme(id){
  prefs.theme = id;
  document.documentElement.setAttribute("data-theme", id);
  savePrefs();
}
function applySettingsBar(open){
  prefs.settings = open;
  document.getElementById("settings").classList.toggle("hide", !open);
  const b = document.getElementById("tSet");
  b.classList.toggle("on", open);
  b.innerHTML = open ? "✕" : "☰";   // ✕ when open, ☰ when closed
  b.title = open ? "Hide settings" : "Show settings";
  savePrefs();
}
function applySpace(id){
  prefs.space = id;
  document.documentElement.setAttribute("data-space", id);
  savePrefs();
}
let tr = TRANSLATIONS.some(t=>t.code===prefs.tr) ? prefs.tr : BUNDLE.meta.base;
let both = !!prefs.both;     // show every passage in all translations

const el = (t,c,h)=>{const n=document.createElement(t); if(c)n.className=c; if(h!=null)n.innerHTML=h; return n;};
const refLabel = a => a.display.join(", ");
/* "LUK 3:4" is the internal key; readers should see "Luke 3:4" */
const prettyRef = r => {
  const p = String(r).split(" ");
  return (NAMES[p[0]] || p[0]) + " " + p.slice(1).join(" ");
};
const trName = c => (TRANSLATIONS.find(t=>t.code===c)||{}).short || c;

/* Render an account's verses as flowing text, in one translation. */
function renderText(acct, code){
  code = code || tr;
  const box = el("div","text");
  acct.verses.forEach(v=>{
    const s = el("span","v"+(v.poetry?" poet":""));
    s.dataset.ref = acct.code+" "+v.ref;
    if(v.row!=null) s.dataset.row = v.row;
    const txt = v.t[code];
    if(txt===undefined){
      // this translation treats the verse as a footnoted variant and omits it
      s.classList.add("gap");
      s.innerHTML = '<span class="vn">'+v.v+'</span><span class="nov">not in '+
                    trName(code)+'</span> ';
    } else {
      s.innerHTML = '<span class="vn">'+v.v+'</span>'+markWj(escapeHtml(txt))+' ';
    }
    box.appendChild(s);
  });
  return box;
}

/* Which translations Compare stacks. Never let it end up empty. */
function compareSet(){
  const set = TRANSLATIONS.filter(t=>(prefs.cmp||[]).indexOf(t.code)>=0);
  return set.length ? set : [TRANSLATIONS.find(t=>t.code===tr) || TRANSLATIONS[0]];
}

/* One passage: the current translation, or every translation you've opted into. */
function renderPassage(acct){
  const set = compareSet();
  if(!both || set.length<2) return renderText(acct, both ? set[0].code : tr);
  const wrap = el("div");
  set.forEach(t=>{
    const blk = el("div","trblk");
    blk.appendChild(el("div","trlabel",t.short+" · "+t.name));
    blk.appendChild(renderText(acct,t.code));
    wrap.appendChild(blk);
  });
  return wrap;
}
function escapeHtml(s){return s.replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));}
/* \u0001 / \u0002 delimit the words of Jesus inside a verse (see parse_usfm.py) */
const WJ_OPEN = "\u0001", WJ_CLOSE = "\u0002";
function markWj(html){
  return html.split(WJ_OPEN).join('<span class="wj">').split(WJ_CLOSE).join('</span>');
}
const plain = t => String(t).split(WJ_OPEN).join("").split(WJ_CLOSE).join("");

/* ---------- main reading stream ---------- */
function renderStream(){
  const stream = document.getElementById("stream");
  stream.innerHTML = "";

  EVENTS.forEach(ev=>{
    if(ev.sectionStart){
      const d = el("div","sect");
      d.appendChild(el("div","s1","Part "+(SECTIONS.findIndex(s=>s.name===ev.section)+1)));
      d.appendChild(el("div","s2",escapeHtml(ev.section)));
      stream.appendChild(d);
    }
    const sec = el("section","event"); sec.id = "ev"+ev.id;
    const head = el("div","ev-head");
    head.appendChild(el("div","ev-num","Event "+ev.id));
    head.appendChild(el("h2","ev-title",escapeHtml(ev.title)));

    const meta = el("div","ev-meta");
    const lead = ev.accounts[ev.lead];
    if(lead){
      meta.appendChild(el("span","lead-tag",NAMES[ev.lead]+" "+refLabel(lead)));
      const others = ev.order.slice(1);
      if(others.length){
        meta.appendChild(el("span","","· also in"));
        others.forEach(c=>{
          const b = el("button","par-tag",NAMES[c]+" "+refLabel(ev.accounts[c]));
          b.onclick = e=>{e.stopPropagation(); openSide(ev, c);};
          meta.appendChild(b);
        });
      } else {
        meta.appendChild(el("span","solo","· only account"));
      }
    }
    head.appendChild(meta);
    sec.appendChild(head);

    if(lead){
      const t = renderPassage(lead);
      t.querySelectorAll(".v").forEach(v=>v.onclick=()=>{
        selectVerse(v); pinned = true;
        prefs.activeRef = v.dataset.ref; prefs.activeEvent = ev.id; savePrefs();
        openSide(ev,null,v.dataset.ref);
      });
      sec.appendChild(t);
    } else {
      sec.appendChild(el("p","empty","No gospel text — "+escapeHtml(ev.rawRefs)));
    }
    stream.appendChild(sec);
  });

  const f = el("footer","",
    'The 136 events — their selection, chronological order, titles, parallel references '+
    'and verse-by-verse alignment — are the work of <b>Robert M. Sutherland</b>, '+
    '<i>A Four-column Parallel and Chronological Harmony of the Gospels of Matthew, '+
    'Mark, Luke and John</i> (2020), reproduced with acknowledgment of his authorship. '+
    'Scripture is drawn separately from the public-domain <b>King James Version</b> and '+
    '<b>Berean Standard Bible</b>. ');
  const more = el("button","par-tag","Sources &amp; credits");
  more.onclick = ()=>showAbout(true);
  f.appendChild(more);
  stream.appendChild(f);
}

/* ---------- search ---------- */
const BOOKNAMES = {matthew:"MAT",matt:"MAT",mat:"MAT",mt:"MAT",mark:"MRK",mrk:"MRK",
  mk:"MRK",luke:"LUK",luk:"LUK",lk:"LUK",john:"JHN",jhn:"JHN",jn:"JHN"};

/* Flat index built once: every verse of every account, plus event titles. */
const INDEX = (()=>{
  const out = [];
  EVENTS.forEach(ev=>{
    Object.keys(ev.accounts).forEach(code=>{
      ev.accounts[code].verses.forEach(v=>{
        out.push({ev:ev.id,title:ev.title,code:code,ref:v.ref,
                  full:code+" "+v.ref,t:v.t,lead:code===ev.lead});
      });
    });
  });
  return out;
})();

function parseRef(q){
  const m = /^\s*([1-3]?\s*[a-z]+)\.?\s*(\d{1,3})(?:\s*[:.]\s*(\d{1,3}))?\s*$/i.exec(q);
  if(!m) return null;
  const code = BOOKNAMES[m[1].replace(/\s+/g,"").toLowerCase()];
  if(!code) return null;
  return {code:code, ref:m[3]?m[2]+":"+m[3]:null, ch:+m[2]};
}

function search(q){
  q = q.trim();
  if(q.length<2) return [];
  const asRef = parseRef(q);
  if(asRef){
    return INDEX.filter(r=> r.code===asRef.code &&
        (asRef.ref ? r.ref===asRef.ref : r.ref.split(":")[0]==asRef.ch))
      .slice(0,60).map(r=>({...r,why:"ref"}));
  }
  const needle = q.toLowerCase();
  const hits = [];
  for(const r of INDEX){
    const text = plain(r.t[tr] || r.t[Object.keys(r.t)[0]] || "");
    const at = text.toLowerCase().indexOf(needle);
    if(at>=0){ hits.push({...r,why:"text",text:text,at:at}); if(hits.length>=60) break; }
  }
  return hits;
}

function snippet(text, at, len){
  const s = Math.max(0, at-46), e = Math.min(text.length, at+len+54);
  return (s>0?"…":"")+escapeHtml(text.slice(s,at))+
    "<mark>"+escapeHtml(text.slice(at,at+len))+"</mark>"+
    escapeHtml(text.slice(at+len,e))+(e<text.length?"…":"");
}

let resSel = -1;
function renderResults(q){
  const box = document.getElementById("results");
  const hits = search(q);
  box.innerHTML = ""; resSel = -1;
  if(q.trim().length<2){ box.hidden = true; return; }
  if(!hits.length){
    box.appendChild(el("div","resnote","Nothing found for “"+escapeHtml(q)+"”."));
    box.hidden = false; return;
  }
  hits.forEach((h,i)=>{
    const b = el("button","res");
    b.appendChild(el("div","r1",NAMES[h.code]+" "+h.ref+(h.lead?"":" · parallel")));
    const body = el("div","r2");
    body.innerHTML = h.why==="text" ? snippet(h.text,h.at,q.trim().length)
                                    : escapeHtml(plain(h.t[tr]||"").slice(0,150));
    b.appendChild(body);
    b.appendChild(el("div","r3","Event "+h.ev+" — "+escapeHtml(h.title)));
    b.onclick = ()=>{ closeResults(); goToRef(h.ev, h.full); };
    box.appendChild(b);
  });
  box.hidden = false;
}
function closeResults(){
  const box=document.getElementById("results");
  box.hidden = true; box.innerHTML=""; resSel=-1;
}
function moveSel(d){
  const items=[...document.querySelectorAll(".res")];
  if(!items.length) return;
  if(resSel>=0) items[resSel].classList.remove("sel");
  resSel=(resSel+d+items.length)%items.length;
  items[resSel].classList.add("sel");
  items[resSel].scrollIntoView({block:"nearest"});
}

const sideOpen = ()=>document.getElementById("side").classList.contains("open");

function selectVerse(node){
  document.querySelectorAll(".v.active").forEach(n=>n.classList.remove("active"));
  if(node) node.classList.add("active");
}

/* Verses of one account restricted to a set of refs — used for a single parallel row. */
function renderRefs(acct, refs){
  return renderText({code:acct.code,
    verses:acct.verses.filter(v=>refs.indexOf(v.ref)>=0)});
}

/* The row-level parallel block: what lines up with the verse you clicked. */
function rowBlock(ev, ref){
  if(!ev.rows || !ref) return null;
  const span = document.querySelector('.text .v[data-ref="'+ref+'"]');
  if(!span || span.dataset.row==null) return null;
  const row = ev.rows[+span.dataset.row];
  if(!row) return null;
  const others = Object.keys(row).filter(c=>c!==ev.lead && ev.accounts[c]);
  const box = el("div","rowpar");
  box.appendChild(el("div","rowhead","Parallel to "+prettyRef(ref)));
  if(!others.length){
    box.appendChild(el("p","empty","No other gospel records this particular verse."));
    return box;
  }
  others.forEach(c=>{
    const a = ev.accounts[c];
    const b = el("div","rowacct");
    b.appendChild(el("h4","",NAMES[c]+' <span>'+row[c].join(", ")+"</span>"));
    b.appendChild(renderRefs(a,row[c]));
    box.appendChild(b);
  });
  return box;
}

/* ---------- parallel sidebar ---------- */
function openSide(ev, focus, ref){
  active = ev;
  const s = document.getElementById("side");
  s.innerHTML = "";
  const head = el("div","side-head");
  head.appendChild(el("h2","","Parallel accounts"));
  head.appendChild(el("span","sp"));
  const close = el("button","","Close"); close.onclick = closeSide;
  head.appendChild(close);
  s.appendChild(head);
  s.appendChild(el("p","side-sub","Event "+ev.id+" — "+escapeHtml(ev.title)));

  const rb = rowBlock(ev, ref);
  if(rb) s.appendChild(rb);

  /* Only the other gospels — the lead is already in the reading column. */
  const others = ev.order.filter(c=>c!==ev.lead);
  if(!others.length){
    s.appendChild(el("p","empty",
      NAMES[ev.lead]+" is the only gospel that records this event, so there is nothing to compare."));
  }
  others.forEach(code=>{
    const a = ev.accounts[code];
    const box = el("div","acct");
    box.id = "side-"+code;
    box.appendChild(el("h3","",NAMES[code]+' <span>'+refLabel(a)+" · "+a.nVerses+" v</span>"));
    box.appendChild(renderPassage(a));
    s.appendChild(box);
  });
  s.classList.add("open");
  document.body.classList.add("panel");
  prefs.side = "open";
  document.body.classList.toggle("sheet", narrow());
  const t = focus && document.getElementById("side-"+focus);
  if(t) t.scrollIntoView({block:"start",behavior:"smooth"});
  else s.scrollTop = 0;
}
const narrow = ()=>matchMedia("(max-width:900px)").matches;

function closeSide(){
  document.body.classList.remove("sheet","panel");
  document.getElementById("side").classList.remove("open");
  prefs.side = "closed";
  selectVerse(null); active = null; pinned = false;
  prefs.activeRef = null; savePrefs();
}

/* ---------- chrome ---------- */
function buildJump(){
  const j = document.getElementById("jump");
  j.innerHTML = "";
  (SECTIONS.length?SECTIONS:[{name:"",from:1,to:999}]).forEach(sc=>{
    const grp = SECTIONS.length ? document.createElement("optgroup") : j;
    if(SECTIONS.length) grp.label = sc.name;
    EVENTS.filter(e=>e.id>=sc.from&&e.id<=sc.to).forEach(ev=>{
      const o = document.createElement("option");
      o.value = ev.id; o.textContent = ev.id+". "+ev.title;
      grp.appendChild(o);
    });
    if(SECTIONS.length) j.appendChild(grp);
  });
  j.onchange = ()=>goToEvent(+j.value);
}

/* ---------- navigation ---------- */
/* Smooth scrolling drags other events through the viewport, so the scroll spy would
   otherwise clobber a verse-level target mid-flight. Hold it off while navigating. */
let navLock = 0;
const lockNav = ()=>{ navLock = Date.now() + 1000; };

function goToEvent(id, opts){
  const n = document.getElementById("ev"+id);
  if(!n) return;
  lockNav();
  n.scrollIntoView({block:"start",behavior:(opts&&opts.instant)?"auto":"smooth"});
  const ev = EVENTS.find(e=>e.id===id);
  if(ev){ pinned=false; openSide(ev,null); prefs.activeEvent=id; savePrefs(); }
  setHash(id);
}
function goToRef(id, ref){
  const n = document.getElementById("ev"+id);
  if(!n) return;
  const ev = EVENTS.find(e=>e.id===id);
  /* The reading column only holds the lead gospel; a hit in any other account lives
     in the parallel panel, so highlight it there instead. */
  lockNav();
  const v = n.querySelector('.text .v[data-ref="'+ref+'"]');
  (v||n).scrollIntoView({block:v?"center":"start",behavior:"smooth"});
  if(v){ selectVerse(v); pinned=true; prefs.activeRef=ref; }
  if(ev) openSide(ev, v?null:ref.split(" ")[0], v?ref:null);
  if(!v){
    const s = document.querySelector('#side .v[data-ref="'+ref+'"]');
    if(s){
      document.querySelectorAll("#side .v.active").forEach(x=>x.classList.remove("active"));
      s.classList.add("active");
      s.scrollIntoView({block:"center",behavior:"smooth"});
    }
  }
  prefs.activeEvent=id; savePrefs(); setHash(id, ref);
}
/* deep links: #ev42 or #ev42/MAT3:1 */
let hashLock = false;
function setHash(id, ref){
  const h = "#ev"+id+(ref?"/"+ref.replace(" ",""):"");
  if(location.hash!==h){ hashLock=true; history.replaceState(null,"",h); hashLock=false; }
}
function fromHash(){
  const m = /^#ev(\d+)(?:\/([A-Z]{3})(\d+:\d+))?$/.exec(location.hash||"");
  if(!m) return false;
  const id=+m[1];
  if(!EVENTS.some(e=>e.id===id)) return false;
  if(m[2]) goToRef(id, m[2]+" "+m[3]); else goToEvent(id,{instant:true});
  return true;
}
function buildTheme(){
  const s = document.getElementById("theme");
  s.innerHTML = "";
  ["Dark","Light"].forEach(g=>{
    const grp = document.createElement("optgroup"); grp.label = g;
    THEMES.filter(t=>t.group===g).forEach(t=>{
      const o = document.createElement("option");
      o.value = t.id; o.textContent = t.name;
      grp.appendChild(o);
    });
    s.appendChild(grp);
  });
  s.value = prefs.theme;
  s.onchange = ()=>applyTheme(s.value);
}

function buildCmp(){
  const box = document.getElementById("cmpSet");
  box.innerHTML = "";
  box.style.display = both ? "inline-flex" : "none";
  TRANSLATIONS.forEach(t=>{
    const on = (prefs.cmp||[]).indexOf(t.code)>=0;
    const b = el("button","chip"+(on?" on":""),t.short);
    b.title = (on?"Exclude ":"Include ")+t.name+" in the comparison";
    b.onclick = ()=>{
      const cur = (prefs.cmp||[]).slice();
      const i = cur.indexOf(t.code);
      if(i>=0){ if(cur.length<2) return; cur.splice(i,1); } else cur.push(t.code);
      prefs.cmp = TRANSLATIONS.map(x=>x.code).filter(c=>cur.indexOf(c)>=0);
      savePrefs(); buildCmp(); rerender();
    };
    box.appendChild(b);
  });
}

function buildSpace(){
  const s = document.getElementById("space");
  s.innerHTML = "";
  SPACINGS.forEach(sp=>{
    const o = document.createElement("option");
    o.value = sp.id; o.textContent = sp.name;
    s.appendChild(o);
  });
  s.value = prefs.space;
  s.onchange = ()=>applySpace(s.value);
}

function buildTr(){
  const s = document.getElementById("tr");
  s.innerHTML = "";
  TRANSLATIONS.forEach(t=>{
    const o = document.createElement("option");
    o.value = t.code; o.textContent = t.short+" — "+t.name;
    s.appendChild(o);
  });
  s.value = tr;
  s.onchange = ()=>{
    tr = prefs.tr = s.value; savePrefs();
    rerender();
  };
}
document.getElementById("tBoth").onclick=function(){
  both = prefs.both = !both; savePrefs();
  this.classList.toggle("on");
  document.getElementById("tr").disabled = both;
  buildCmp(); rerender();
};

/* re-render the stream without losing where you are */
function rerender(){
  const r = document.getElementById("reader");
  const keep = active, top = r.scrollTop, ref = prefs.activeRef;
  renderStream();
  r.scrollTop = top;
  if(ref) selectVerse(document.querySelector('.text .v[data-ref="'+ref+'"]'));
  if(keep) openSide(keep,null);
}

/* body-class toggles that remember their state */
const tog=(id,cls,key)=>{
  const b=document.getElementById(id);
  const set=on=>{
    document.body.classList.toggle(cls,on);
    b.classList.toggle("on", cls==="no-vn"||cls==="no-wj" ? !on : on);
  };
  set(!!prefs[key]);
  b.onclick=()=>{ prefs[key]=!prefs[key]; savePrefs(); set(!!prefs[key]); };
};
tog("tVn","no-vn","noVn"); tog("tWj","no-wj","noWj"); tog("tPara","vbreak","vbreak");
/* ---------- responsive control placement ----------
   The header cannot hold the title, event picker and search on a phone. Rather than
   duplicate controls, the same elements are re-parented at the breakpoint: the picker
   drops into its own row, and search moves into the settings drawer. */
function layout(){
  const head = document.querySelector("header");
  const bar  = document.getElementById("navbar");
  const row  = document.querySelector(".setrow");
  const jump = document.getElementById("jump");
  const box  = document.getElementById("q");
  if(narrow()){
    if(jump.parentElement !== bar) bar.appendChild(jump);
    if(box.parentElement !== row)  row.insertBefore(box, row.firstChild);
  } else {
    if(jump.parentElement !== head) head.insertBefore(jump, document.getElementById("q"));
    if(box.parentElement !== head)  head.insertBefore(box, head.querySelector(".sp"));
  }
}
matchMedia("(max-width:620px)").addEventListener("change", layout);

document.getElementById("prev").onclick = ()=>step(-1);
document.getElementById("next").onclick = ()=>step(1);

/* ---------- resizable parallel panel ---------- */
/* One handle serves both layouts: it drags horizontally beside the panel on a wide
   screen, and vertically atop the bottom sheet on a narrow one. */
const grip = document.getElementById("grip");
const root = document.documentElement;

function applySize(){
  if(prefs.sideW)  root.style.setProperty("--sideW",  prefs.sideW + "px");
  if(prefs.sheetH) root.style.setProperty("--sheetH", prefs.sheetH + "px");
}
function setWidth(px){
  const w = Math.round(Math.min(Math.max(px, 260), innerWidth - 320));
  prefs.sideW = w; root.style.setProperty("--sideW", w + "px"); savePrefs();
}
function setHeight(px){
  const h = Math.round(Math.min(Math.max(px, innerHeight*0.2), innerHeight*0.85));
  prefs.sheetH = h; root.style.setProperty("--sheetH", h + "px"); savePrefs();
}

grip.addEventListener("pointerdown", e=>{
  e.preventDefault();
  grip.setPointerCapture(e.pointerId);
  grip.classList.add("drag");
  document.body.classList.add("resizing");
  document.body.classList.toggle("rows", narrow());
});
grip.addEventListener("pointermove", e=>{
  if(!grip.hasPointerCapture || !grip.classList.contains("drag")) return;
  if(narrow()) setHeight(innerHeight - e.clientY);
  else setWidth(innerWidth - e.clientX);
});
function endDrag(e){
  if(!grip.classList.contains("drag")) return;
  grip.classList.remove("drag");
  document.body.classList.remove("resizing","rows");
  try{ grip.releasePointerCapture(e.pointerId); }catch(_){}
}
grip.addEventListener("pointerup", endDrag);
grip.addEventListener("pointercancel", endDrag);

/* keyboard-accessible resizing */
grip.addEventListener("keydown", e=>{
  const step = e.shiftKey ? 60 : 20;
  if(narrow()){
    if(e.key==="ArrowUp")   { e.preventDefault(); setHeight(parseFloat(getComputedStyle(root).getPropertyValue("--sheetH")) + step); }
    if(e.key==="ArrowDown") { e.preventDefault(); setHeight(parseFloat(getComputedStyle(root).getPropertyValue("--sheetH")) - step); }
  } else {
    if(e.key==="ArrowLeft") { e.preventDefault(); setWidth(document.getElementById("side").offsetWidth + step); }
    if(e.key==="ArrowRight"){ e.preventDefault(); setWidth(document.getElementById("side").offsetWidth - step); }
  }
});
/* a double-click restores the default proportions */
grip.addEventListener("dblclick", ()=>{
  delete prefs.sideW; delete prefs.sheetH;
  root.style.removeProperty("--sideW"); root.style.removeProperty("--sheetH");
  savePrefs();
});

/* ---------- sources & credits ---------- */
const aboutBox = document.getElementById("about");
function showAbout(on){
  aboutBox.hidden = !on;
  if(on) document.getElementById("abClose").focus();
}
document.getElementById("tAbout").onclick = ()=>showAbout(true);
document.getElementById("abClose").onclick = ()=>showAbout(false);
aboutBox.onclick = e=>{ if(e.target===aboutBox) showAbout(false); };

/* ---------- search wiring ---------- */
const qbox = document.getElementById("q");
let qtimer=null;
qbox.addEventListener("input",()=>{
  clearTimeout(qtimer);
  qtimer=setTimeout(()=>renderResults(qbox.value),120);
});
qbox.addEventListener("keydown",e=>{
  if(e.key==="ArrowDown"){ e.preventDefault(); moveSel(1); }
  else if(e.key==="ArrowUp"){ e.preventDefault(); moveSel(-1); }
  else if(e.key==="Enter"){
    const items=[...document.querySelectorAll(".res")];
    if(items.length){ e.preventDefault(); (items[resSel>=0?resSel:0]).click(); }
  } else if(e.key==="Escape"){ qbox.value=""; closeResults(); qbox.blur(); }
});
document.addEventListener("click",e=>{
  if(!e.target.closest("#results") && e.target!==qbox) closeResults();
});

/* ---------- keyboard navigation ---------- */
function currentEventId(){
  return active ? active.id : (+document.getElementById("jump").value || 1);
}
function step(n){
  const i = EVENTS.findIndex(e=>e.id===currentEventId());
  const t = EVENTS[Math.min(EVENTS.length-1, Math.max(0, (i<0?0:i)+n))];
  if(t) goToEvent(t.id);
}
document.addEventListener("keydown",e=>{
  const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName);
  if(e.key==="Escape"){
    if(!aboutBox.hidden){ showAbout(false); return; }
    closeResults(); if(!typing) closeSide(); return;
  }
  if(e.key==="?"&&!typing){ e.preventDefault(); showAbout(true); return; }
  if(typing || e.metaKey || e.ctrlKey || e.altKey) return;
  if(e.key==="/"){ e.preventDefault(); qbox.focus(); qbox.select(); }
  else if(e.key==="j"||e.key==="ArrowDown"&&e.shiftKey){ e.preventDefault(); step(1); }
  else if(e.key==="k"||e.key==="ArrowUp"&&e.shiftKey){ e.preventDefault(); step(-1); }
  else if(e.key==="n"){ step(1); }
  else if(e.key==="p"){ step(-1); }
  else if(e.key==="g"){ goToEvent(EVENTS[0].id); }
  else if(e.key==="G"){ goToEvent(EVENTS[EVENTS.length-1].id); }
  else if(e.key==="s"){ document.getElementById("tSet").click(); }
});
window.addEventListener("hashchange",()=>{ if(!hashLock) fromHash(); });

/* keep the jump selector — and the parallel sidebar — in sync with what's on screen */
const spy = new IntersectionObserver(es=>{
  es.forEach(en=>{ if(en.isIntersecting){
    const id = en.target.id.replace("ev","");
    const j = document.getElementById("jump");
    if(j.value!==id) j.value=id;
    if(Date.now() < navLock) return;
    const ev = EVENTS.find(e=>String(e.id)===id);
    // Follow along while reading. A clicked verse pins the panel, but only within its
    // own event — once you read on into the next event, the panel follows again.
    if(ev && sideOpen() && (!active || active.id!==ev.id)){
      if(pinned){ pinned = false; selectVerse(null);
                  prefs.activeRef = null; }
      openSide(ev,null);
      prefs.activeEvent = ev.id; savePrefs(); setHash(ev.id);
    }
  }});
},{rootMargin:"-20% 0px -70% 0px"});

function observe(){ document.querySelectorAll(".event").forEach(n=>spy.observe(n)); }
const _rs = renderStream;
renderStream = function(){ _rs(); observe(); };

/* ---------- start up: settings first, then position ---------- */
/* apply the saved state without animating it on first paint */
document.getElementById("settings").style.transition = "none";
applySettingsBar(prefs.settings !== false);
requestAnimationFrame(()=>requestAnimationFrame(()=>{
  document.getElementById("settings").style.transition = "";
}));
document.getElementById("tSet").onclick = ()=>applySettingsBar(!prefs.settings);
applyTheme(THEMES.some(t=>t.id===prefs.theme) ? prefs.theme : DEFAULTS.theme);
applySpace(SPACINGS.some(s=>s.id===prefs.space) ? prefs.space : DEFAULTS.space);
document.getElementById("tBoth").classList.toggle("on", both);
document.getElementById("tr").disabled = both;

renderStream(); buildJump(); buildTr(); buildTheme(); buildSpace(); buildCmp();
applySize(); layout();

const reader = document.getElementById("reader");
/* the parallel panel is part of the reading experience, so it starts open */
/* On a phone the panel is a bottom sheet covering half the screen, so it starts closed
   unless the reader has previously chosen otherwise. */
const firstVisit = prefs.side === undefined;   // openSide() below will set it
const startEv = EVENTS.find(e=>e.id===prefs.activeEvent) || EVENTS[0];
if(startEv && !(narrow() && prefs.side==="closed")) openSide(startEv, null);
if(narrow() && firstVisit) closeSide();

/* A deep link wins over the saved position; otherwise restore where they left off. */
if(!fromHash()){
  if(prefs.scrollTop > 0) reader.scrollTop = prefs.scrollTop;
  if(prefs.activeRef){
    const v = document.querySelector('.text .v[data-ref="'+prefs.activeRef+'"]');
    if(v){ selectVerse(v); pinned = true; }
  }
}

reader.addEventListener("scroll", ()=>{
  prefs.scrollTop = reader.scrollTop;
  savePrefs();
}, {passive:true});
</script>
</body>
</html>
"""

out = TEMPLATE.replace('__FAVICON__', FAVICON).replace('__DATA__', DATA)
open('index.html', 'w', encoding='utf-8').write(out)
print(f"wrote index.html  {os.path.getsize('index.html')//1024} KB  "
      f"({len(H['events'])} events, {len(H['meta']['translations'])} translations)")
