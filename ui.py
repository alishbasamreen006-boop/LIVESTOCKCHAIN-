import streamlit as st
import photos

GREEN, DARK, CREAM, GOLD = "#1D6FB8", "#155A96", "#F6FAFF", "#E3A72F"

CSS = f"""
<style>
.block-container {{ padding-top: 1.4rem; padding-bottom: 3rem; max-width: 1250px; }}
h1, h2, h3 {{ color: {DARK}; letter-spacing: -0.2px; }}
[data-testid="stSidebar"] {{ background: #E3EFFC; border-right: 1px solid #C3DAF3; }}
.brand {{ display:flex; align-items:center; gap:12px; background: {DARK}; color:#fff; border-radius: 14px; padding: 14px 16px; margin-bottom: 10px; }}
.brand img {{ width:34px; height:34px; }}
.brand b {{ font-size: 1.2rem; letter-spacing:.2px; }} .brand span {{ opacity:.8; font-size:.78rem; }}
.userchip {{ background:#fff; border:1px solid #C3DAF3; border-radius:12px; padding:10px 14px; margin-bottom:8px; }}
.userchip small {{ color:#4F6B70; }}
.hero {{ position:relative; display:flex; align-items:center; min-height:230px; border-radius:18px; overflow:hidden; margin-bottom:18px;
        box-shadow: 0 8px 24px rgba(21,90,150,.22); background-size:cover; background-position:center; }}
.hero .txt {{ position:relative; padding: 34px 42px; max-width:64%; color:#fff; }}
.hero h1 {{ color:#fff; margin:0; font-size: 2.3rem; }}
.hero .rule {{ width:58px; height:3px; background:{GOLD}; margin:12px 0 14px; }}
.hero p {{ margin:0; opacity:.95; font-size: 1.04rem; line-height:1.5; }}
.pagehead {{ border-left:5px solid {GOLD}; background:#E9F3FE; border-radius:6px 14px 14px 6px; padding: 14px 22px; margin-bottom: 18px; }}
.pagehead h2 {{ margin:0; font-size:1.55rem; }} .pagehead p {{ margin:2px 0 0; color:#4F6B70; font-size:.93rem; }}
.kpi {{ background:#fff; border-radius:14px; padding:16px 18px; border:1px solid #CDE0F5; box-shadow: 0 2px 10px rgba(0,0,0,.05); border-left: 5px solid {GREEN}; }}
.kpi .l {{ color:#4F6B70; font-size:.78rem; text-transform:uppercase; letter-spacing:.8px; }}
.kpi .v {{ font-size:1.85rem; font-weight:700; color:{DARK}; line-height:1.25; }}
.kpi .s {{ font-size:.82rem; color:#4F6B70; }}
.kpi.gold {{ border-left-color:{GOLD}; }} .kpi.red {{ border-left-color:#C0392B; }} .kpi.blue {{ border-left-color:#3B82C4; }}
.acard {{ background:#fff; border:1px solid #CDE0F5; border-radius:14px; padding:8px 8px 12px; box-shadow:0 2px 10px rgba(0,0,0,.05); margin-bottom:14px; }}
.acard img, .stile img, .star img {{ width:100%; aspect-ratio:4/3; object-fit:cover; display:block; border-radius:10px; background:#E5F0FB; }}
.acard .nm {{ font-weight:700; font-size:1.05rem; color:{DARK}; margin:8px 6px 0; }}
.acard .meta {{ color:#4F6B70; font-size:.82rem; margin:0 6px; }}
.acard .chip {{ margin-left:6px; }}
.chip {{ display:inline-block; padding:2px 10px; border-radius:20px; font-size:.75rem; font-weight:600; margin-top:6px; }}
.chip.ok {{ background:#DDF3E3; color:#1d7a3e; }} .chip.soon {{ background:#FFF1CC; color:#9a6b00; }} .chip.bad {{ background:#FBD9D7; color:#b02a25; }} .chip.none {{ background:#EEE; color:#666; }}
.alert {{ border-radius:10px; padding:12px 18px; margin-bottom:14px; font-size:.95rem; }}
.alert.bad {{ background:#FBE9E7; border-left:5px solid #C0392B; color:#8d241f; }} .alert.ok {{ background:#E8F4EA; border-left:5px solid {GREEN}; color:#1d6b38; }}
.stile {{ background:#fff; border:1px solid #CDE0F5; border-radius:14px; padding:8px 8px 12px; text-align:center; box-shadow:0 2px 10px rgba(0,0,0,.05); }}
.stile .n {{ font-size:1.9rem; font-weight:700; color:{DARK}; line-height:1.1; margin-top:8px; }} .stile .t {{ font-weight:600; color:{DARK}; }} .stile .s {{ color:#4F6B70; font-size:.8rem; }}
.star {{ display:flex; gap:18px; align-items:center; background:#FBF6E6; border:1px solid #ecdca8; border-radius:14px; padding:12px 16px; }}
.star .pic {{ width:42%; }}
.star h4 {{ margin:0; color:{DARK}; }} .star .big {{ font-size:2rem; font-weight:700; color:#8a5f00; }}
.loginbox {{ background:#fff; border:1px solid #CDE0F5; border-radius:16px; padding: 10px 18px 6px; box-shadow:0 6px 22px rgba(0,0,0,.07); }}
.demo {{ background:#FFF8E1; border:1px dashed {GOLD}; border-radius:10px; padding:10px 14px; font-size:.86rem; color:#6b5200; }}
div.stButton > button, div.stFormSubmitButton > button {{ border-radius: 10px; font-weight:600; }}
div.stFormSubmitButton > button[kind="primary"], div.stButton > button[kind="primary"] {{ background: {GREEN}; border-color: {GREEN}; }}
.collage {{ display:grid; grid-template-columns:1fr 1fr; gap:10px; }}
.collage .c {{ position:relative; border-radius:14px; overflow:hidden; box-shadow:0 4px 14px rgba(0,0,0,.12); }}
.collage .c img {{ width:100%; aspect-ratio:4/3; object-fit:cover; display:block; }}
.collage .c span {{ position:absolute; left:0; right:0; bottom:0; padding:22px 12px 8px; color:#fff;  font-size:1.02rem; letter-spacing:.5px;
                   background:linear-gradient(180deg, transparent, rgba(12,52,104,.85)); }}
.points {{ display:flex; gap:10px; margin-top:12px; }}
.points div {{ flex:1; background:#E9F3FE; border-top:3px solid {GOLD}; border-radius:8px; padding:8px 10px; font-size:.82rem; color:{DARK}; text-align:center; }}
/* block style */
.kpi {{ border-radius:6px; border-left:1px solid #CDE0F5; border-top:5px solid {GREEN}; }}
.kpi.gold {{ border-top-color:{GOLD}; }} .kpi.red {{ border-top-color:#C0392B; }} .kpi.blue {{ border-top-color:#3B8EDB; }}
.brand {{ border-radius:6px; }} .acard, .stile, .userchip {{ border-radius:6px; }}
.chain {{ display:flex; align-items:stretch; overflow-x:auto; padding:4px 0 12px; margin-bottom:8px; }}
.blk {{ flex:0 0 172px; background:linear-gradient(150deg,#155A96,#1D6FB8); color:#fff; border-radius:8px; padding:10px 12px; box-shadow:4px 4px 0 #AFCFF0; }}
.blk b {{ display:block; font-size:.95rem; }} .blk span {{ display:block; font-size:.74rem; opacity:.9; font-family:monospace; }}
.link {{ flex:0 0 34px; align-self:center; height:4px; margin:0 4px 0 6px; background:repeating-linear-gradient(90deg,#1D6FB8 0 8px,transparent 8px 12px); }}
footer {{ visibility: hidden; }}
</style>
"""

def _svg(x):
    from urllib.parse import quote
    return "url('data:image/svg+xml," + quote(x) + "')"

def _cube(x, y, s, o):
    return (f'<g transform="translate({x},{y}) scale({s})" opacity="{o}" stroke="#2A74B8" stroke-width="1.5" stroke-linejoin="round">'
            '<path d="M24 0 48 12 24 24 0 12Z" fill="#CFE6FA"/><path d="M0 12 24 24V52L0 40Z" fill="#93C5F0"/><path d="M48 12 24 24V52L48 40Z" fill="#5A9EDB"/></g>')

# a few small linked blocks that sit in the page corners
_BLOCKS = ('<svg xmlns="http://www.w3.org/2000/svg" width="170" height="330">'
           '<path d="M112 46 52 122 122 196 66 276" fill="none" stroke="#2A74B8" stroke-opacity=".35" stroke-width="1.5" stroke-dasharray="5 5"/>'
           + _cube(92, 14, .9, .85) + _cube(30, 100, .7, .7) + _cube(102, 176, .8, .75) + _cube(48, 260, .6, .55) + '</svg>')
_WAVE = ('<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="150" viewBox="0 0 1440 150" preserveAspectRatio="none">'
         '<path d="M0 95C260 30 470 150 760 100S1230 40 1440 80V150H0Z" fill="#3B8EDB" fill-opacity=".16"/>'
         '<path d="M0 125C320 80 560 160 880 125S1260 85 1440 115V150H0Z" fill="#1D6FB8" fill-opacity=".16"/></svg>')

THEME = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Tinos:wght@400;700&display=swap');
html, body, .stApp, .stMarkdown, p, label, input, textarea, button, li, td, th, h1, h2, h3, h4, [data-baseweb="select"], .stMarkdown div, .stMarkdown span, .stMarkdown b { font-family: 'Times New Roman', Tinos, 'Liberation Serif', serif !important; }
p, label, input { font-size: 1.07rem; }
.stApp { background:#DCEAF9; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-right: 6rem; padding-left: 3rem; }
h1, h2, h3, h4 { color: #111111; }
[data-testid="stSidebar"] { background: linear-gradient(180deg, #EEF6FE, #DCEBFB); border-right: 1px solid #C3DAF3; }
.navbrand { display:flex; align-items:center; gap:12px; font-size:1.9rem; font-weight:700; color:#111111; } .navbrand img { width:46px; height:46px; }
.navbrand em, .hero h1 em { font-style:normal; color:#1D6FB8; } .hero h1 em { color:#A9D4FF; }
.hero { border-radius:14px; min-height:200px; }
.hero h1 { font-size:2.8rem; }
.hero .txt { border-left:4px solid #A9D4FF; margin-left:26px; padding:8px 22px; }
.hero .rule { display:none; }
.pagehead { background:#FFFFFF; border:1px solid #CDE0F5; border-left:6px solid #1D6FB8; box-shadow:0 4px 14px rgba(21,90,150,.08); }
[data-testid="stForm"] { background:#FFFFFF; border:1px solid #CDE0F5; border-radius:14px; box-shadow:0 10px 28px rgba(21,90,150,.12); padding:22px; }
[data-testid="stTextInputRootElement"] { border-radius:8px; }
.loginbox { display:none; }
.points div { background:#FFFFFF; border:1px solid #CDE0F5; border-radius:12px; display:flex; align-items:center; justify-content:center; gap:10px; font-size:1rem; font-weight:700; color:#111111; box-shadow:0 4px 12px rgba(21,90,150,.10); }
.points svg { flex:0 0 26px; }
.blk { background:linear-gradient(150deg,#155A96,#1D6FB8); box-shadow:4px 4px 0 #AFCFF0; border:0; } .blk span { font-family:'Courier New', monospace !important; }
.link { background:repeating-linear-gradient(90deg,#1D6FB8 0 8px,transparent 8px 12px); }
div.stButton > button, div.stFormSubmitButton > button, div.stDownloadButton > button, [data-testid="stPopover"] button, a[data-testid^="stBaseLinkButton"] {
  min-height:48px; border-radius:9px; border:1px solid #1D6FB8; background:#FFFFFF; color:#155A96; }
div.stButton > button p, div.stFormSubmitButton > button p, [data-testid="stPopover"] button p { font-size:1.12rem; font-weight:700; }
div.stFormSubmitButton > button[kind^="primary"], div.stButton > button[kind="primary"] { background:linear-gradient(90deg,#155A96,#1D6FB8); border:0; color:#FFFFFF; min-height:52px; }
div.stButton > button:hover, [data-testid="stPopover"] button:hover { border-color:#1D6FB8; color:#1D6FB8; }
div.stFormSubmitButton > button[kind^="primary"]:hover, div.stButton > button[kind="primary"]:hover { color:#FFFFFF; filter:brightness(1.1); }
[data-testid="stSidebar"] [data-testid="stRadio"], [data-testid="stSidebar"] [data-testid="stRadio"] > div, [data-testid="stSidebar"] [role="radiogroup"] { width:100% !important; }
[data-testid="stSidebar"] [role="radiogroup"] label { width:100%; background:#FFFFFF; border:1px solid #C3DAF3; border-radius:9px; padding:10px 12px; margin-bottom:6px; }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) { background:#155A96; border-color:#155A96; }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p { color:#FFFFFF; }
[data-testid="stSidebar"] [role="radiogroup"] p { font-size:1.12rem; }
button[data-baseweb="tab"] p, [data-testid="stTab"] p { font-size:1.18rem; font-weight:700; }
/* black writing on light surfaces */
h1, h2, h3, h4, p, label, li, td, th { color:#111111; }
.navbrand, .userchip, .userchip small, .kpi .l, .kpi .v, .kpi .s, .acard .nm, .acard .meta, .stile .n, .stile .t, .stile .s, .star, .star h4, .star .meta, .node h4, .node .s, .pagehead p, .points div, [data-testid="stCaptionContainer"] p { color:#111111 !important; opacity:1; } [data-testid="stCaptionContainer"] { opacity:1; color:#111111; }
.hero h1, .hero p, .blk, .blk b, .blk span, .brand, .brand b, .brand span, .collage .c span { color:#FFFFFF !important; }
.hero h1 em { color:#A9D4FF !important; }
div.stFormSubmitButton > button[kind^="primary"] p, div.stButton > button[kind="primary"] p, [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p { color:#FFFFFF !important; }
/* one connected panel */
.block-container { background:#FFFFFF; border:1px solid #B9D3F1; border-radius:14px; box-shadow:0 12px 34px rgba(21,90,150,.14); padding:0 1.6rem 1.6rem !important; margin:3.2rem auto 1.5rem; max-width:1220px; overflow:hidden; }
[data-testid="stVerticalBlock"] { gap:.7rem; }
.appbar { display:flex; flex-wrap:wrap; align-items:stretch; background:#0F3F73; margin:0 -1.6rem; padding:0 1.6rem; border-bottom:4px solid #4A9BE8; }
.appbar, .appbar * { color:#FFFFFF !important; text-decoration:none; }
.ab-brand { display:flex; align-items:center; gap:10px; font-size:1.55rem; font-weight:700; margin-right:auto; padding:12px 0; } .ab-brand img { width:36px; height:36px; }
.ab-stat { display:flex; flex-direction:column; justify-content:center; padding:8px 18px; border-left:1px solid rgba(255,255,255,.22); font-size:1.05rem; font-weight:700; }
.ab-stat small { font-size:.66rem; letter-spacing:1px; opacity:.75; font-weight:400; }
.ab-stat code, .ledger code { background:transparent; font-family:'Courier New',monospace; padding:0; }
.flow { display:flex; align-items:stretch; border:1px solid #B9D3F1; border-radius:10px; background:#EEF6FE; padding:10px; }
.flow div { flex:1; background:#FFFFFF; border:2px solid #1D6FB8; border-radius:6px; padding:8px 10px; text-align:center; }
.flow b, .flow span { display:block; color:#111111; } .flow span { font-size:.82rem; }
.flow i { flex:0 0 26px; align-self:center; height:3px; background:#1D6FB8; position:relative; }
.flow i::after { content:""; position:absolute; right:-1px; top:-4px; border-left:8px solid #1D6FB8; border-top:5px solid transparent; border-bottom:5px solid transparent; }
.chain { padding-bottom:6px; margin:0; } .blk { flex:1 0 150px; box-shadow:none; } .link { flex:0 0 26px; margin:0; background:#1D6FB8; }
.ledger { width:100%; border-collapse:collapse; border:1px solid #B9D3F1; font-size:.98rem; }
.ledger th { background:#155A96; color:#FFFFFF !important; text-align:left; padding:8px 10px; font-weight:700; }
.ledger td { padding:7px 10px; border-top:1px solid #D5E5F7; color:#111111; }
.proof { margin-top:8px; background:#0F3F73; color:#FFFFFF !important; border-radius:5px; padding:5px 8px; font-family:'Courier New',monospace !important; font-size:.76rem; }
.proof.none { background:#E5F0FB; color:#111111 !important; }
.hero { border-radius:10px; }
[data-testid="stMarkdownContainer"]:has(> .appbar, > .flow, > .hero, > .chain, > .ledger, > .pagehead, > .collage, > .points) { margin-bottom:0 !important; }
.appbar, .flow, .hero, .pagehead { margin-bottom:8px; }
@media (max-width: 900px) {  .block-container { padding-left:1rem; padding-right:1rem; } }
</style>
"""

# ---- Blockchain blue theme: wide layout, navy frame, cyan + amber blocks ----
_NET = ('<svg xmlns="http://www.w3.org/2000/svg" width="420" height="240" fill="none" stroke="#35E0FF">'
        '<path d="M30 180 110 80 210 140 300 50 390 120M110 80 300 50M210 140 390 120 330 200 210 140" stroke-opacity=".55"/>'
        '<g fill="#0A2A55" stroke-width="2"><rect x="18" y="168" width="24" height="24" rx="4"/><rect x="96" y="66" width="28" height="28" rx="4"/>'
        '<rect x="194" y="124" width="32" height="32" rx="4"/><rect x="286" y="36" width="28" height="28" rx="4"/>'
        '<rect x="376" y="106" width="28" height="28" rx="4"/><rect x="318" y="188" width="24" height="24" rx="4"/></g></svg>')

BLUE = """
<style>
.stApp { background-color:#06152D; background-image:linear-gradient(rgba(53,224,255,.08) 1px,transparent 1px),linear-gradient(90deg,rgba(53,224,255,.08) 1px,transparent 1px); background-size:44px 44px; }
header[data-testid="stHeader"] * { color:#FFFFFF; }
.block-container { width:calc(100% - 32px); max-width:1680px; margin:3rem auto 1rem; background:#F1F7FF; border:1px solid #35E0FF; border-radius:12px; box-shadow:0 0 34px rgba(53,224,255,.22); }
.appbar { background:linear-gradient(90deg,#06152D,#0B3B78); border-bottom:3px solid #35E0FF; }
.ab-stat small { color:#7FEBFF !important; opacity:1; }
.hero { position:relative; min-height:270px; border:1px solid #35E0FF; }
.hero::after { content:""; position:absolute; right:0; top:0; bottom:0; width:45%; background:__NET__ right center/contain no-repeat; pointer-events:none; }
.hero .txt { border-left-color:#FFB020; z-index:1; }
.hero h1 { font-size:3.3rem; } .hero h1 em { color:#35E0FF !important; }
.collage .c { border:2px solid #0B63CE; border-radius:8px; box-shadow:5px 5px 0 #9CCBFF; }
.collage .c img { aspect-ratio:16/10; }
.points div, .kpi, .acard, .stile, [data-testid="stForm"] { border:1px solid #A9CCF5; box-shadow:5px 5px 0 #CFE3FC; }
.kpi { border-top:5px solid #0B63CE; } .kpi.gold { border-top-color:#FFB020; } .kpi.red { border-top-color:#D64541; }
.pagehead { background:linear-gradient(90deg,#0A2A55,#0B63CE); border:0; border-left:8px solid #FFB020; }
.pagehead h2, .pagehead p { color:#FFFFFF !important; }
.blk, .proof { background:linear-gradient(145deg,#0A2A55,#0B63CE); border:1px solid #35E0FF; }
.link, .flow i { background:#FFB020; } .flow i::after { border-left-color:#FFB020; }
.ledger th { background:#0A2A55; }
div.stFormSubmitButton > button[kind^="primary"], div.stButton > button[kind="primary"] { background:#FFB020; border:0; box-shadow:4px 4px 0 #0A2A55; }
div.stFormSubmitButton > button[kind^="primary"] p, div.stButton > button[kind="primary"] p { color:#06152D !important; }
[data-testid="stSidebar"] { background:linear-gradient(180deg,#06152D,#0A2A55); border-right:2px solid #35E0FF; }
[data-testid="stSidebar"] .userchip { background:#0F3565; border-color:#35E0FF; }
[data-testid="stSidebar"] .userchip, [data-testid="stSidebar"] .userchip small, [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p { color:#FFFFFF !important; }
[data-testid="stSidebar"] [role="radiogroup"] label { background:#0F3565; border-color:#2C6DB5; }
[data-testid="stSidebar"] [role="radiogroup"] label p { color:#FFFFFF; }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) { background:#35E0FF; border-color:#35E0FF; }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p { color:#06152D !important; }
[data-testid="stElementContainer"]:has(style), .element-container:has(style) { display:none; }
.block-container { margin-top:2.9rem !important; }
.block-container { overflow:visible !important; height:auto !important; max-height:none !important; flex:0 0 auto !important; }
.appbar { border-radius:11px 11px 0 0; }
@media (max-width:900px) { .hero::after { display:none; } .hero .txt { max-width:100%; } .block-container { width:calc(100% - 12px); } }
</style>
"""

FIXES = """
<style>
/* solid top strip, so the Share icons never sit on top of the page */
header[data-testid="stHeader"] { background:#06152D !important; }
/* side menu buttons all the same width */
[data-testid="stSidebar"] [data-testid="stElementContainer"]:has([data-testid="stRadio"]), [data-testid="stSidebar"] [data-testid="stRadio"], [data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] { width:100% !important; align-items:stretch !important; }
[data-testid="stSidebar"] [role="radiogroup"] > * { width:100% !important; }
[data-testid="stSidebar"] [role="radiogroup"] label { width:100% !important; box-sizing:border-box; }
/* Tamper, Heal and Turn off in one straight row (two of them have a tooltip wrapper) */
[data-testid="stColumn"] [data-testid="stColumn"] div:has(button) { width:100% !important; }
[data-testid="stColumn"] [data-testid="stColumn"] button { width:100% !important; min-height:42px !important; height:42px; margin:0; padding:0 4px !important; white-space:nowrap;
  border:1px solid #1D6FB8 !important; border-radius:8px !important; background:#FFFFFF; }
[data-testid="stColumn"] [data-testid="stColumn"] button p { font-size:.95rem !important; font-weight:700; color:#155A96; }
/* darker labels on the network diagram */
.js-plotly-plot .textpoint text { fill:#111111 !important; font-size:13px !important; font-weight:700 !important; }
</style>
"""

MOBILE = """
<style>
@media (max-width: 700px) {
  .block-container { width:100% !important; max-width:100% !important; margin:2.9rem 0 0 !important; padding:0 .7rem 5rem !important; border:0; border-radius:0; }
  [data-testid="stToolbarActions"] { display:none !important; }
  .appbar { margin:0 -.7rem; padding:6px .7rem; border-radius:0; display:grid; grid-template-columns:1fr 1fr 1fr; }
  .ab-brand { grid-column:1 / -1; font-size:1.3rem; padding:4px 0; } .ab-brand img { width:28px; height:28px; }
  .ab-stat { padding:4px 6px; border-left:0; font-size:.9rem; min-width:0; }
  .ab-stat small { font-size:.56rem; letter-spacing:.3px; } .ab-stat code { font-size:.7rem; }
  a.ab-stat { grid-column:1 / -1; flex-direction:row; align-items:center; gap:8px; }
  /* About, Features, Help, Contact in a 2 x 2 grid */
  [data-testid="stHorizontalBlock"]:has([data-testid="stPopover"]) { flex-direction:row !important; flex-wrap:wrap !important; gap:.5rem !important; }
  [data-testid="stHorizontalBlock"]:has([data-testid="stPopover"]) > [data-testid="stColumn"] { flex:1 1 calc(50% - .5rem) !important; width:calc(50% - .5rem) !important; min-width:0 !important; }
  [data-testid="stPopover"] button { min-height:40px; } [data-testid="stPopover"] button p { font-size:.95rem !important; }
  .hero { min-height:170px; } .hero .txt { max-width:100%; margin-left:10px; padding:10px 12px; }
  .hero h1, .hero h1 em { font-size:2rem !important; line-height:1.2; white-space:nowrap; }
  .hero p { font-size:.92rem !important; line-height:1.4; }
  /* login form first, photos below it */
  [data-testid="stHorizontalBlock"]:has(.collage) { flex-direction:column-reverse !important; }
  [data-testid="InputInstructions"] { display:none !important; }
  .points { flex-direction:column; gap:6px; } .points div { justify-content:flex-start; padding:8px 12px; font-size:.92rem; }
  h2, .pagehead h2 { font-size:1.3rem !important; } h3 { font-size:1.15rem !important; } h4 { font-size:1.05rem !important; }
  .pagehead { padding:10px 12px; }
  .flow { flex-direction:column; gap:0; } .flow div { flex:none; }
  .flow i { flex:0 0 14px; width:3px; height:14px; align-self:center; } .flow i::after { display:none; }
  .chain { flex-direction:column; overflow:visible; } .blk { flex:none; } .link { flex:0 0 12px; width:4px; height:12px; align-self:center; margin:0; }
  .ledger { display:block; overflow-x:auto; white-space:nowrap; font-size:.82rem; }
  .kpi .v { font-size:1.4rem; }
  .star { flex-direction:column; } .star .pic { width:100%; }
}
</style>
"""

def inject():
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(THEME.replace("__BLOCKS__", _svg(_BLOCKS)).replace("__WAVE__", _svg(_WAVE)), unsafe_allow_html=True)
    st.markdown(BLUE.replace("__NET__", _svg(_NET)), unsafe_allow_html=True)
    st.markdown(FIXES, unsafe_allow_html=True)
    st.markdown(MOBILE, unsafe_allow_html=True)

def topbar():
    """Four working information buttons for the login page."""
    c = st.columns(4)
    with c[0].popover("About", icon=":material/info:", use_container_width=True):
        st.write("LivestockChain keeps digital records for every animal on a farm and uses blockchain to show whether a record has been changed. Final Year Project, Department of Business Studies, Namal University Mianwali.")
    with c[1].popover("Features", icon=":material/verified:", use_container_width=True):
        st.markdown("- Animal registry with QR code\n- Health, milk and expense records\n- Sale and transfer history\n- Five-validator blockchain with Sepolia anchor")
    with c[2].popover("Help", icon=":material/help:", use_container_width=True):
        st.write("Log in with your username and password. New users can open the New Account tab.")
    with c[3].popover("Contact Us", icon=":material/send:", use_container_width=True):
        st.write("Alishba Samreen and Imad Wasim, Namal University Mianwali. Supervisor: Dr. Shoaib Irshad.")

CONTRACT_URL = "https://sepolia.etherscan.io/address/0x87660d9ba141FC0b715e7638f63fa524b518E9AE"

def appbar(chain):
    """Top bar shared by every page, with the live state of our chain."""
    blocks = chain.consensus_chain() or []
    online = sum(1 for v in chain.online.values() if v)
    head = blocks[-1]["hash"][:12] if blocks else "-"
    st.markdown(f'<div class="appbar"><div class="ab-brand"><img src="{photos.mark_uri()}"/>LivestockChain</div>'
                f'<div class="ab-stat"><small>BLOCKS</small>{len(blocks)}</div>'
                f'<div class="ab-stat"><small>VALIDATORS ONLINE</small>{online} of {len(chain.online)}</div>'
                f'<div class="ab-stat"><small>LATEST HASH</small><code>{head}</code></div>'
                f'<a class="ab-stat" href="{CONTRACT_URL}" target="_blank"><small>PUBLIC ANCHOR</small>Sepolia contract &#8599;</a></div>',
                unsafe_allow_html=True)

def flow(chain):
    """How one farm entry becomes a block, using the latest real block."""
    blocks = chain.consensus_chain() or []
    last = blocks[-1] if blocks else None
    steps = [("1. Farm entry", "vaccination, milk, sale"), ("2. Signed", "Ed25519 role key"), ("3. Checked", "3 of 5 validators agree"),
             (f"4. Block {last['index']}" if last else "4. Block", f"hash {last['hash'][:10]}" if last else "linked by hash"), ("5. Anchor", "hash sent to Sepolia")]
    st.markdown('<div class="flow">' + '<i></i>'.join(f'<div><b>{t}</b><span>{d}</span></div>' for t, d in steps) + '</div>', unsafe_allow_html=True)

def block_map(chain):
    """Latest block of every animal: {tag: (block number, record hash)}."""
    out = {}
    for b in chain.consensus_chain() or []:
        for r in b["records"]:
            out[r["rec"]["tag"]] = (b["index"], r["rec"]["data_hash"])
    return out

def ledger(chain, limit=6):
    """The newest records written on the chain."""
    rows = []
    for b in reversed(chain.consensus_chain() or []):
        for r in b["records"]:
            rec = r["rec"]
            rows.append(f'<tr><td><b>#{b["index"]}</b></td><td>{rec["type"].replace("_", " ").title()}</td><td>{rec["tag"]}</td>'
                        f'<td>{rec["actor"]}</td><td><code>{b["hash"][:14]}</code></td><td><code>{b["prev"][:14]}</code></td></tr>')
        if len(rows) >= limit: break
    st.markdown('<table class="ledger"><tr><th>Block</th><th>Record</th><th>Animal</th><th>Signed by</th><th>Block hash</th><th>Previous hash</th></tr>'
                + "".join(rows[:limit]) + '</table>', unsafe_allow_html=True)

def brand():
    st.sidebar.markdown(f'<div class="brand"><img src="{photos.mark_uri()}"/><div><b>LivestockChain</b><br><span>Blockchain Livestock Management</span></div></div>', unsafe_allow_html=True)

def hero(title, subtitle):
    cover = photos.cover_uri()
    if cover:
        bg = (f"background-image: linear-gradient(90deg, rgba(12,52,104,.93) 0%, rgba(12,52,104,.80) 42%, rgba(12,52,104,.10) 100%), url('{cover}');")
    else:
        bg = (f"background-image: url('{photos.pattern_uri()}'), linear-gradient(120deg, {DARK} 0%, {GREEN} 100%); background-size: 120px 104px, cover;")
    st.markdown(f'<div class="hero" style="{bg}"><div class="txt"><h1>{title}</h1><div class="rule"></div><p>{subtitle}</p></div></div>', unsafe_allow_html=True)

def pagehead(title, sub=""):
    st.markdown(f'<div class="pagehead"><h2>{title}</h2><p>{sub}</p></div>', unsafe_allow_html=True)

def kpi(label, value, sub="", color=""):
    st.markdown(f'<div class="kpi {color}"><div class="l">{label}</div><div class="v">{value}</div><div class="s">{sub}</div></div>', unsafe_allow_html=True)

def species_tile(species, count, sub=""):
    uri = photos.animal_uri(species)
    st.markdown(f'''<div class="stile"><img src="{uri}"/><div class="n">{count}</div><div class="t">{species}</div><div class="s">{sub}</div></div>''', unsafe_allow_html=True)

def alert(msg, css="bad"):
    st.markdown(f'<div class="alert {css}">{msg}</div>', unsafe_allow_html=True)

def star_card(a, headline, value, sub):
    uri = photos.animal_uri(a["species"], a["tag"], a.get("breed"), a.get("photo"))
    st.markdown(f'''<div class="star"><div class="pic"><img src="{uri}"/></div><div><h4>{headline}</h4><div class="big">{value}</div>
        <div><b>{a["name"]}</b> &middot; {a["tag"]}</div><div class="meta">{sub}</div></div></div>''', unsafe_allow_html=True)

def _proof(p):
    if not p: return '<div class="proof none">Not yet on the chain</div>'
    return f'<div class="proof">&#9939; Block {p[0]} &middot; {p[1][:12]}</div>'

def animal_card(a, status, css, proof=None):
    uri = photos.animal_uri(a["species"], a["tag"], a.get("breed"), a.get("photo"))
    st.markdown(f'''<div class="acard"><img src="{uri}"/>
        <div class="nm">{a["name"]} <span class="meta">&middot; {a["tag"]}</span></div>
        <div class="meta">{a["species"]} &middot; {a["breed"]} &middot; {a["age_months"]} months &middot; {a["weight_kg"]:.0f} kg</div>
        <div class="meta">{a.get("shed") or "Main Shed"} &middot; Owner: {a["owner"]}</div><span class="chip {css}">{status}</span>{_proof(proof)}</div>''', unsafe_allow_html=True)

def collage(species=("Cow", "Buffalo", "Goat", "Sheep")):
    tiles = "".join(f'<div class="c"><img src="{photos.animal_uri(s)}"/><span>{s}</span></div>' for s in species)
    st.markdown(f'<div class="collage">{tiles}</div>'
                '<div class="points"><div><svg width="26" height="26" viewBox="0 0 24 24" fill="#155A96"><path d="M12 2 4 5v6c0 5 3.4 9.3 8 11 4.6-1.7 8-6 8-11V5z"/><path d="m8 12 3 3 5-6" stroke="#fff" stroke-width="2" fill="none"/></svg>Digital ID for every animal</div><div><svg width="26" height="26" viewBox="0 0 24 24" fill="#1D6FB8"><ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 8c0 4 16 4 16 0v4c0 4-16 4-16 0zM4 15c0 4 16 4 16 0v4c0 4-16 4-16 0z"/></svg>Health and milk records</div><div><svg width="26" height="26" viewBox="0 0 24 24" fill="#1D6FB8"><path d="m12 2 9 5-9 5-9-5zM3 9l8 4.5V22l-8-4.5zM21 9l-8 4.5V22l8-4.5z"/></svg>Blockchain-verified history</div></div>',
                unsafe_allow_html=True)

def blockstrip(blocks, count=4):
    """The newest blocks of the chain, drawn as linked boxes."""
    cards = []
    for b in list(blocks)[-count:]:
        cards.append(f'<div class="blk"><b>&#9939; Block {b["index"]}</b><span>hash {b["hash"][:10]}</span>'
                     f'<span>prev {b["prev"][:10]}</span><span>{len(b["records"])} record(s)</span></div>')
    st.markdown('<div class="chain">' + '<div class="link"></div>'.join(cards) + '</div>', unsafe_allow_html=True)
