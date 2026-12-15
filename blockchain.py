"""LivestockChain's own blockchain, running inside the app as a small network of three validator nodes.
Nothing here is a ready-made blockchain service: blocks, hash links, Merkle roots, signatures and
validation are written in lschain.py. Each node keeps its own copy of the chain and checks every block."""
import copy, hashlib, json, threading
from pathlib import Path
from lschain import (genesis, make_block, make_record, validate_block, validate_chain, gen_key, pub_of, order, ROLE_RULES)

FILE = Path(__file__).parent / "ledger_data.json"
VALIDATORS = {"V1-Farm": "Farm node", "V2-VetHospital": "Vet hospital node", "V3-University": "University node"}
ACTORS = {"farm_owner": "owner", "farm_manager": "manager", "dr_vet": "vet"}
DEFAULT_ACTOR = {"REGISTRATION": "farm_owner", "SALE": "farm_owner", "DEATH": "farm_owner", "BREEDING": "farm_manager",
                 "VACCINATION": "dr_vet", "TREATMENT": "dr_vet", "CHECKUP": "dr_vet"}


def record_hash(payload: dict) -> str:
    """SHA-256 fingerprint of a record. Any change in any field changes this hash."""
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class Chain:
    live = False          # kept so older code that checks chain.live still works

    def __init__(self):
        self.lock = threading.RLock()
        data = json.loads(FILE.read_text()) if FILE.exists() else None
        if data:
            self.keys, self.chains, self.online = data["keys"], data["chains"], data["online"]
        else:
            self._fresh()
        self.net = {"validators": {v: {"pub": pub_of(self.keys[v])} for v in VALIDATORS},
                    "actors": {a: {"role": r, "pub": pub_of(self.keys[a])} for a, r in ACTORS.items()}}

    def _fresh(self):
        self.keys = {name: gen_key()[0] for name in list(VALIDATORS) + list(ACTORS)}
        self.chains = {v: [genesis()] for v in VALIDATORS}
        self.online = {v: True for v in VALIDATORS}
        self._save()

    def _save(self):
        FILE.write_text(json.dumps({"keys": self.keys, "chains": self.chains, "online": self.online}))

    def reset(self):
        with self.lock: self._fresh()

    # ---------- reading ----------
    def node_status(self):
        out = []
        with self.lock:
            for v, label in VALIDATORS.items():
                ch = self.chains[v]; ok, bad, why = validate_chain(self.net, ch)
                out.append({"id": v, "label": label, "online": self.online[v], "height": len(ch), "head": ch[-1]["hash"],
                            "valid": ok, "bad_index": bad, "reason": why})
        return out

    def consensus_chain(self):
        """The best valid chain: the longest one that passes full validation (ties: the one most nodes hold)."""
        with self.lock:
            cands = [c for c in self.chains.values() if validate_chain(self.net, c)[0]]
            if not cands: return None
            heads = [c[-1]["hash"] for c in cands]
            return max(cands, key=lambda c: (len(c), heads.count(c[-1]["hash"])))

    def height(self):
        c = self.consensus_chain(); return len(c) if c else 0

    def get_events(self, tag):
        c = self.consensus_chain() or []
        return [{"event_type": r["rec"]["type"], "hash": r["rec"]["data_hash"], "recorded_by": r["rec"]["actor"],
                 "timestamp": r["rec"]["ts"], "block": b["index"]} for b in c for r in b["records"] if r["rec"]["tag"] == tag]

    def has_event(self, tag, hash_hex):
        return any(e["hash"] == hash_hex for e in self.get_events(tag))

    # ---------- writing ----------
    def add_event(self, tag, event_type, hash_hex, actor=None):
        actor = actor or DEFAULT_ACTOR[event_type]
        sr = make_record(actor, self.keys[actor], tag, event_type, hash_hex)
        return self.submit(sr)["hash"][:16]

    def submit(self, sr):
        with self.lock:
            base = self.consensus_chain()
            live = [v for v in VALIDATORS if self.online[v] and validate_chain(self.net, self.chains[v])[0]]
            if base is None or len(live) < 2:
                raise RuntimeError("No quorum: at least 2 of 3 validator nodes must be online and valid")
            height, o = len(base), order(self.net)
            for rnd in range(len(o)):
                pid = o[(height + rnd) % len(o)]
                if pid not in live: continue        # proposer is offline or tampered: the next validator takes over
                block = make_block(self.net, base, [sr], pid, self.keys[pid], rnd)
                ok, why = validate_block(self.net, block, base[-1])
                if not ok: raise RuntimeError(why)
                for v in live: self.chains[v] = copy.deepcopy(base) + [copy.deepcopy(block)]    # each node validated and keeps its own copy
                self._save(); return block
            raise RuntimeError("No validator available")

    # ---------- demo controls ----------
    def tamper(self, vid):
        """Edit stored data on ONE node directly (like a hacker or a careless admin). Hashes are not recomputed."""
        with self.lock:
            for b in self.chains[vid][1:]:
                if b["records"]:
                    b["records"][0]["rec"]["data_hash"] = "f" * 64; self._save(); return True
        return False

    def heal(self, vid):
        with self.lock:
            best = self.consensus_chain()
            if best and not validate_chain(self.net, self.chains[vid])[0] or (best and len(best) > len(self.chains[vid])):
                self.chains[vid] = copy.deepcopy(best); self._save(); return True
        return False

    def set_online(self, vid, flag):
        with self.lock:
            self.online[vid] = flag
            if flag and validate_chain(self.net, self.chains[vid])[0]:
                best = self.consensus_chain()
                if best and len(best) > len(self.chains[vid]): self.chains[vid] = copy.deepcopy(best)
            self._save()
