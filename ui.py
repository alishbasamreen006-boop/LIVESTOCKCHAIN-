import streamlit as st
import photos

GREEN, DARK, CREAM, GOLD = "#2563EB", "#12306B", "#F6F9FF", "#E3A72F"

CSS = f"""
<style>
.block-container {{ padding-top: 1.4rem; padding-bottom: 3rem; max-width: 1250px; }}
h1, h2, h3 {{ color: {DARK}; letter-spacing: -0.2px; font-family: Georgia, 'Times New Roman', serif; }}
[data-testid="stSidebar"] {{ background: #EAF1FD; border-right: 1px solid #C9D8F2; }}
.brand {{ display:flex; align-items:center; gap:12px; background: {DARK}; color:#fff; border-radius: 14px; padding: 14px 16px; margin-bottom: 10px; }}
.brand img {{ width:34px; height:34px; }}
.brand b {{ font-size: 1.2rem; font-family: Georgia, serif; letter-spacing:.2px; }} .brand span {{ opacity:.8; font-size:.78rem; }}
.userchip {{ background:#fff; border:1px solid #C9D8F2; border-radius:12px; padding:10px 14px; margin-bottom:8px; }}
.userchip small {{ color:#5B6B8C; }}
.hero {{ position:relative; display:flex; align-items:center; min-height:230px; border-radius:18px; overflow:hidden; margin-bottom:18px;
        box-shadow: 0 8px 24px rgba(18,48,107,.22); background-size:cover; background-position:center; }}
.hero .txt {{ position:relative; padding: 34px 42px; max-width:64%; color:#fff; }}
.hero h1 {{ color:#fff; margin:0; font-size: 2.3rem; font-family: Georgia, serif; }}
.hero .rule {{ width:58px; height:3px; background:{GOLD}; margin:12px 0 14px; }}
.hero p {{ margin:0; opacity:.95; font-size: 1.04rem; line-height:1.5; }}
.pagehead {{ border-left:5px solid {GOLD}; background:#EEF4FF; border-radius:6px 14px 14px 6px; padding: 14px 22px; margin-bottom: 18px; }}
.pagehead h2 {{ margin:0; font-size:1.55rem; }} .pagehead p {{ margin:2px 0 0; color:#5B6B8C; font-size:.93rem; }}
.kpi {{ background:#fff; border-radius:14px; padding:16px 18px; border:1px solid #D3DEF3; box-shadow: 0 2px 10px rgba(0,0,0,.05); border-left: 5px solid {GREEN}; }}
.kpi .l {{ color:#5B6B8C; font-size:.78rem; text-transform:uppercase; letter-spacing:.8px; }}
.kpi .v {{ font-size:1.85rem; font-weight:700; color:{DARK}; line-height:1.25; }}
.kpi .s {{ font-size:.82rem; color:#5B6B8C; }}
.kpi.gold {{ border-left-color:{GOLD}; }} .kpi.red {{ border-left-color:#C0392B; }} .kpi.blue {{ border-left-color:#3B82C4; }}
.acard {{ background:#fff; border:1px solid #D3DEF3; border-radius:14px; padding:8px 8px 12px; box-shadow:0 2px 10px rgba(0,0,0,.05); margin-bottom:14px; }}
.acard img, .stile img, .star img {{ width:100%; aspect-ratio:4/3; object-fit:cover; display:block; border-radius:10px; background:#E8EEF9; }}
.acard .nm {{ font-weight:700; font-size:1.05rem; color:{DARK}; margin:8px 6px 0; }}
.acard .meta {{ color:#5B6B8C; font-size:.82rem; margin:0 6px; }}
.acard .chip {{ margin-left:6px; }}
.chip {{ display:inline-block; padding:2px 10px; border-radius:20px; font-size:.75rem; font-weight:600; margin-top:6px; }}
.chip.ok {{ background:#DDF3E3; color:#1d7a3e; }} .chip.soon {{ background:#FFF1CC; color:#9a6b00; }} .chip.bad {{ background:#FBD9D7; color:#b02a25; }} .chip.none {{ background:#EEE; color:#666; }}
.alert {{ border-radius:10px; padding:12px 18px; margin-bottom:14px; font-size:.95rem; }}
.alert.bad {{ background:#FBE9E7; border-left:5px solid #C0392B; color:#8d241f; }} .alert.ok {{ background:#E8F4EA; border-left:5px solid {GREEN}; color:#1d6b38; }}
.stile {{ background:#fff; border:1px solid #D3DEF3; border-radius:14px; padding:8px 8px 12px; text-align:center; box-shadow:0 2px 10px rgba(0,0,0,.05); }}
.stile .n {{ font-size:1.9rem; font-weight:700; color:{DARK}; line-height:1.1; margin-top:8px; }} .stile .t {{ font-weight:600; color:{DARK}; }} .stile .s {{ color:#5B6B8C; font-size:.8rem; }}
.star {{ display:flex; gap:18px; align-items:center; background:#FBF6E6; border:1px solid #ecdca8; border-radius:14px; padding:12px 16px; }}
.star .pic {{ width:42%; }}
.star h4 {{ margin:0; color:{DARK}; }} .star .big {{ font-size:2rem; font-weight:700; color:#8a5f00; }}
.loginbox {{ background:#fff; border:1px solid #D3DEF3; border-radius:16px; padding: 10px 18px 6px; box-shadow:0 6px 22px rgba(0,0,0,.07); }}
.demo {{ background:#FFF8E1; border:1px dashed {GOLD}; border-radius:10px; padding:10px 14px; font-size:.86rem; color:#6b5200; }}
div.stButton > button, div.stFormSubmitButton > button {{ border-radius: 10px; font-weight:600; }}
div.stFormSubmitButton > button[kind="primary"], div.stButton > button[kind="primary"] {{ background: {GREEN}; border-color: {GREEN}; }}
.collage {{ display:grid; grid-template-columns:1fr 1fr; gap:10px; }}
.collage .c {{ position:relative; border-radius:14px; overflow:hidden; box-shadow:0 4px 14px rgba(0,0,0,.12); }}
.collage .c img {{ width:100%; aspect-ratio:4/3; object-fit:cover; display:block; }}
.collage .c span {{ position:absolute; left:0; right:0; bottom:0; padding:22px 12px 8px; color:#fff; font-family:Georgia,serif; font-size:1.02rem; letter-spacing:.5px;
                   background:linear-gradient(180deg, transparent, rgba(11,37,89,.85)); }}
.points {{ display:flex; gap:10px; margin-top:12px; }}
.points div {{ flex:1; background:#EEF4FF; border-top:3px solid {GOLD}; border-radius:8px; padding:8px 10px; font-size:.82rem; color:{DARK}; text-align:center; }}
/* block style */
.kpi {{ border-radius:6px; border-left:1px solid #D3DEF3; border-top:5px solid {GREEN}; }}
.kpi.gold {{ border-top-color:{GOLD}; }} .kpi.red {{ border-top-color:#C0392B; }} .kpi.blue {{ border-top-color:#38BDF8; }}
.brand {{ border-radius:6px; }} .acard, .stile, .userchip {{ border-radius:6px; }}
.chain {{ display:flex; align-items:stretch; overflow-x:auto; padding:4px 0 12px; margin-bottom:8px; }}
.blk {{ flex:0 0 172px; background:linear-gradient(150deg,#12306B,#2563EB); color:#fff; border-radius:8px; padding:10px 12px; box-shadow:4px 4px 0 #BFD3F7; }}
.blk b {{ display:block; font-size:.95rem; }} .blk span {{ display:block; font-size:.74rem; opacity:.9; font-family:monospace; }}
.link {{ flex:0 0 34px; align-self:center; height:4px; margin:0 4px 0 6px; background:repeating-linear-gradient(90deg,#2563EB 0 8px,transparent 8px 12px); }}
footer {{ visibility: hidden; }}
</style>
"""

def inject():
    st.markdown(CSS, unsafe_allow_html=True)

def brand():
    st.sidebar.markdown(f'<div class="brand"><img src="{photos.mark_uri()}"/><div><b>LivestockChain</b><br><span>Blockchain Livestock Management</span></div></div>', unsafe_allow_html=True)

def hero(title, subtitle):
    cover = photos.cover_uri()
    if cover:
        bg = (f"background-image: linear-gradient(90deg, rgba(11,37,89,.93) 0%, rgba(11,37,89,.80) 42%, rgba(11,37,89,.10) 100%), url('{cover}');")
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

def animal_card(a, status, css):
    uri = photos.animal_uri(a["species"], a["tag"], a.get("breed"), a.get("photo"))
    st.markdown(f'''<div class="acard"><img src="{uri}"/>
        <div class="nm">{a["name"]} <span class="meta">&middot; {a["tag"]}</span></div>
        <div class="meta">{a["species"]} &middot; {a["breed"]} &middot; {a["age_months"]} months &middot; {a["weight_kg"]:.0f} kg</div>
        <div class="meta">{a.get("shed") or "Main Shed"} &middot; Owner: {a["owner"]}</div><span class="chip {css}">{status}</span></div>''', unsafe_allow_html=True)

def collage(species=("Cow", "Buffalo", "Goat", "Sheep")):
    tiles = "".join(f'<div class="c"><img src="{photos.animal_uri(s)}"/><span>{s}</span></div>' for s in species)
    st.markdown(f'<div class="collage">{tiles}</div>'
                '<div class="points"><div>Digital ID for every animal</div><div>Health and milk records</div><div>Blockchain-verified history</div></div>',
                unsafe_allow_html=True)

def blockstrip(blocks, count=5):
    """The newest blocks of the chain, drawn as linked boxes."""
    cards = []
    for b in list(blocks)[-count:]:
        cards.append(f'<div class="blk"><b>&#9939; Block {b["index"]}</b><span>hash {b["hash"][:10]}</span>'
                     f'<span>prev {b["prev"][:10]}</span><span>{len(b["records"])} record(s)</span></div>')
    st.markdown('<div class="chain">' + '<div class="link"></div>'.join(cards) + '</div>', unsafe_allow_html=True)
