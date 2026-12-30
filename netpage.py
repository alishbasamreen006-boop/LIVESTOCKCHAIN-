"""The 'Blockchain Network' page: five validator nodes that check each other."""
import math
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import db, service, ui
from blockchain import VALIDATORS, NODE_INFO, quorum

CSS = """<style>
.node{background:#fff;border:2px solid #AFCFF0;border-radius:6px;padding:14px 18px;box-shadow:5px 5px 0 #CDE0F5;margin-bottom:8px}
.node.bad{border-color:#B03A2E;background:#FFF3F1}.node.off{opacity:.55;background:#F1F1EC}
.node h4{margin:0 0 4px 0;color:#111111}.node .s{font-size:.82rem;color:#4F6B70}
.pill{display:inline-block;padding:3px 12px;border-radius:14px;font-weight:700;font-size:.82rem;margin-top:6px}
.pill.ok{background:#BFE0C8;color:#14532d}.pill.bad{background:#F6D6D2;color:#8d241f}.pill.off{background:#E6E3D8;color:#555}
</style>"""

def network_map(status):
    """All nodes are connected to each other (full mesh). Colour shows each node's state."""
    n = len(status)
    pos = {s["id"]: (math.cos(2 * math.pi * i / n + math.pi / 2), math.sin(2 * math.pi * i / n + math.pi / 2)) for i, s in enumerate(status)}
    good = {s["id"] for s in status if s["online"] and s["valid"]}
    ex_ok, ey_ok, ex_bad, ey_bad = [], [], [], []
    ids = [s["id"] for s in status]
    for i in range(n):
        for j in range(i + 1, n):
            a, b = ids[i], ids[j]
            target = (ex_ok, ey_ok) if (a in good and b in good) else (ex_bad, ey_bad)
            target[0].extend([pos[a][0], pos[b][0], None]); target[1].extend([pos[a][1], pos[b][1], None])
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=ex_bad, y=ey_bad, mode="lines", line=dict(color="rgba(150,150,150,.45)", width=1.5, dash="dot"), hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=ex_ok, y=ey_ok, mode="lines", line=dict(color="rgba(29,111,184,.55)", width=2), hoverinfo="skip"))
    colours = ["#C0392B" if not s["valid"] else ("#9AA39B" if not s["online"] else "#1D6FB8") for s in status]
    state = ["TAMPERED" if not s["valid"] else ("OFFLINE" if not s["online"] else "VALID") for s in status]
    fig.add_trace(go.Scatter(x=[pos[i][0] for i in ids], y=[pos[i][1] for i in ids], mode="markers+text", text=[f"{s['id']}<br>{st_}" for s, st_ in zip(status, state)],
                             textposition=["top center" if pos[s["id"]][1] > 0.5 else "bottom center" if pos[s["id"]][1] < -0.5 else "middle right" if pos[s["id"]][0] > 0 else "middle left" for s in status],
                             marker=dict(symbol="square", size=34, color=colours, line=dict(color="#ffffff", width=3)), hovertext=[f"{s['label']}: {s['height']} blocks" for s in status], hoverinfo="text"))
    fig.update_layout(showlegend=False, height=420, margin=dict(l=70, r=70, t=30, b=30), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      xaxis=dict(visible=False, range=[-1.7, 1.7]), yaxis=dict(visible=False, range=[-1.4, 1.4]),
                      annotations=[dict(x=0, y=0, text=f"Every node is connected to every other node<br>A record needs {quorum()} of {n} valid, online nodes", showarrow=False, bgcolor="rgba(255,255,255,.92)", borderpad=6, font=dict(size=13, color="#155A96"))])
    return fig


def anchor_section(status):
    """Public anchoring: writes the head hash agreed by the honest nodes to Sepolia."""
    st.markdown("### Public anchor (Sepolia)")
    good = [s for s in status if s["online"] and s["valid"]]
    heads = [(s["head"], s["height"]) for s in good]
    best = max(set(heads), key=heads.count) if heads else None
    if not best or heads.count(best) < quorum():
        st.warning(f"Anchoring needs at least {quorum()} valid, online nodes with the same head.")
        return
    head, height = best
    st.caption(f"Head {head[:14]}... at height {height}. Only this fingerprint and the height are sent.")
    if st.button("Anchor to Sepolia", type="primary"):
        try:
            from anchor import anchor_head
            with st.spinner("Waiting for Sepolia to confirm..."):
                link = anchor_head(head, height)
            st.session_state["anchor_result"] = (head, link)
        except Exception as e:
            st.error(f"Anchoring failed: {e}")
    saved = st.session_state.get("anchor_result")
    if saved and saved[0] == head:
        if saved[1]:
            st.success("Anchored on Sepolia.")
            st.link_button("View transaction on Etherscan", saved[1])
        else:
            st.info("This head is already anchored.")


def render(chain):
    n = len(VALIDATORS); q = quorum()
    ui.pagehead("Blockchain Network", f"Our own blockchain: {n} validator nodes keep a copy each and check every block.")
    st.markdown(CSS, unsafe_allow_html=True)
    st.caption(f"Each record is signed by the person who made it. Validators take turns adding blocks (proof of authority). "
               f"A record needs at least {q} of {n} valid, online nodes. Only fingerprints go on the chain, full records stay in the database.")
    st.markdown("#### Latest blocks")
    honest = [s for s in chain.node_status() if s["online"] and s["valid"]]
    if honest: ui.blockstrip(chain.chains[honest[0]["id"]])
    status = chain.node_status()
    st.plotly_chart(network_map(status), width="stretch")

    for start in range(0, n, 3):
        cols = st.columns(3)
        for col, s in zip(cols, status[start:start + 3]):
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

    with st.expander("Who runs each node and why it is in the network"):
        st.dataframe(pd.DataFrame([{"Node": v, "Organisation": NODE_INFO[v][0], "Why it is a validator": NODE_INFO[v][1]} for v in VALIDATORS]),
                     width="stretch", hide_index=True)
        st.caption("Buyers and traders do not need a validator node. They check an animal through the Verify page, which compares the database with the chain.")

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
    lr = chain.last_round
    if lr:
        with st.expander(f"How each node reacted to the latest block (block {lr['block']}, proposed by {lr['proposer']})", expanded=True):
            st.dataframe(pd.DataFrame(lr["nodes"]).rename(columns={"node": "Node", "result": "Result"}), width="stretch", hide_index=True)
    st.info(f"Suggested demo: 1) press Tamper on one node and watch it turn red while the others stay green. "
            f"2) Turn two nodes off and add a record: the network still works with {n - 2} nodes. "
            f"3) Turn a third node off and try again: the record is refused because fewer than {q} nodes are left. "
            f"4) Press Heal and Turn on to bring every node back in line.")

    anchor_section(chain.node_status())

    st.markdown("### Block explorer")
    pick = st.selectbox("Show the chain held by", [s["id"] for s in status])
    rows = []
    for b in chain.chains[pick]:
        rows.append({"Block": b["index"], "Validator": b["proposer"] + (f" (round {b['round']})" if b["round"] else ""),
                     "Records": "; ".join(f"{r['rec']['type']} {r['rec']['tag']} by {r['rec']['actor']}" for r in b["records"]) or "genesis",
                     "Hash": b["hash"][:16] + "...", "Previous": b["prev"][:12] + "..."})
    st.dataframe(pd.DataFrame(rows[::-1]), width="stretch", hide_index=True)
