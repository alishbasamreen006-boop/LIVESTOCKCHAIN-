"""The 'Blockchain Network' page: three validator nodes that check each other."""
import pandas as pd
import streamlit as st
import db, service, ui
from blockchain import VALIDATORS

CSS = """<style>
.node{background:#fff;border:2px solid #D8E3DA;border-radius:18px;padding:14px 18px;margin-bottom:8px}
.node.bad{border-color:#B03A2E;background:#FFF3F1}.node.off{opacity:.55;background:#F1F1EC}
.node h4{margin:0 0 4px 0;color:#0F3D2E}.node .s{font-size:.82rem;color:#5C6B62}
.pill{display:inline-block;padding:3px 12px;border-radius:14px;font-weight:700;font-size:.82rem;margin-top:6px}
.pill.ok{background:#BFE0C8;color:#14532d}.pill.bad{background:#F6D6D2;color:#8d241f}.pill.off{background:#E6E3D8;color:#555}
</style>"""

def render(chain):
    ui.pagehead("Blockchain Network", "Our own blockchain: three validator nodes keep a copy each and check every block.")
    st.markdown(CSS, unsafe_allow_html=True)
    st.caption("Each record is signed by the person who made it. Validators take turns adding blocks (proof of authority). "
               "A record needs at least 2 of 3 valid, online nodes. Only fingerprints go on the chain, full records stay in the database.")
    status = chain.node_status()
    cols = st.columns(3)
    for col, s in zip(cols, status):
        css = "bad" if not s["valid"] else ("off" if not s["online"] else "")
        pill = ('<span class="pill bad">TAMPERED at block %s</span>' % s["bad_index"]) if not s["valid"] else (
               '<span class="pill ok">CHAIN VALID</span>' if s["online"] else '<span class="pill off">OFFLINE</span>')
        with col:
            st.markdown(f'<div class="node {css}"><h4>{s["id"]}</h4><div class="s">{s["label"]}</div>'
                        f'<div class="s">Height: <b>{s["height"]}</b> blocks<br>Head: <code>{s["head"][:14]}</code></div>{pill}</div>', unsafe_allow_html=True)
            if not s["valid"]: st.caption(s["reason"])
            b1, b2, b3 = st.columns(3)
            if b1.button("Tamper", key=f"t_{s['id']}", help="Demo: edit stored data on this node directly"): chain.tamper(s["id"]); st.rerun()
            if b2.button("Heal", key=f"h_{s['id']}", help="Copy the correct chain from the honest majority"): chain.heal(s["id"]); st.rerun()
            if b3.button("Turn on" if not s["online"] else "Turn off", key=f"o_{s['id']}"): chain.set_online(s["id"], not s["online"]); st.rerun()

    st.markdown("### Try it")
    a = db.q("SELECT tag FROM animals ORDER BY tag LIMIT 1")
    c1, c2 = st.columns([2, 1])
    if c1.button("Add a demo vaccination record through the network", type="primary", disabled=not a):
        try:
            _, h, tx = service.add_record(chain, a[0]["tag"], "VACCINATION", __import__("datetime").date.today(), "Network demo: booster dose", "Dr. Demo Vet")
            st.success(f"Block added. Fingerprint {h[:16]}... Block hash {tx}...")
        except Exception as e:
            st.error(str(e))
    if not a: c1.caption("Load the dummy demo data first (sidebar).")
    if c2.button("Reset network (demo)"): chain.reset(); service.resync(chain); st.rerun()
    st.info("Suggested demo: 1) press Tamper on one node and watch it turn red while the other two stay green. "
            "2) Turn one node off and add a record: the network still works with two nodes. "
            "3) Press Heal and Turn on to bring them back in line.")

    st.markdown("### Block explorer")
    pick = st.selectbox("Show the chain held by", [s["id"] for s in status])
    rows = []
    for b in chain.chains[pick]:
        rows.append({"Block": b["index"], "Validator": b["proposer"] + (f" (round {b['round']})" if b["round"] else ""),
                     "Records": "; ".join(f"{r['rec']['type']} {r['rec']['tag']} by {r['rec']['actor']}" for r in b["records"]) or "genesis",
                     "Hash": b["hash"][:16] + "...", "Previous": b["prev"][:12] + "..."})
    st.dataframe(pd.DataFrame(rows[::-1]), width="stretch", hide_index=True)
