"""LivestockChain core: a small permissioned blockchain written from scratch.
Blocks are hash-linked, every record is signed by a role key (Ed25519), every block is signed by a
validator (proof of authority, round-robin proposer), and every node re-validates everything."""
import json, hashlib, time
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat, PrivateFormat, NoEncryption

ROLE_RULES = {"REGISTRATION": ["owner", "manager"], "VACCINATION": ["vet"], "TREATMENT": ["vet"], "CHECKUP": ["vet"],
              "BREEDING": ["owner", "manager", "vet"], "SALE": ["owner"], "DEATH": ["owner", "vet"]}

def h(x): return hashlib.sha256(x if isinstance(x, bytes) else x.encode()).hexdigest()
def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"))

def gen_key():
    k = Ed25519PrivateKey.generate()
    return (k.private_bytes(Encoding.Raw, PrivateFormat.Raw, NoEncryption()).hex(),
            k.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw).hex())

def sign(priv_hex, msg): return Ed25519PrivateKey.from_private_bytes(bytes.fromhex(priv_hex)).sign(msg.encode()).hex()

def verify(pub_hex, msg, sig):
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub_hex)).verify(bytes.fromhex(sig), msg.encode()); return True
    except Exception:
        return False

def merkle(hashes):
    if not hashes: return h("")
    level = list(hashes)
    while len(level) > 1:
        if len(level) % 2: level.append(level[-1])
        level = [h(level[i] + level[i + 1]) for i in range(0, len(level), 2)]
    return level[0]

def order(net): return sorted(net["validators"])

def make_record(actor, priv, tag, rtype, data_hash):
    rec = {"tag": tag, "type": rtype, "data_hash": data_hash, "actor": actor, "ts": int(time.time())}
    return {"rec": rec, "sig": sign(priv, canon(rec))}

def check_record(net, sr):
    try:
        rec = sr["rec"]; a = net["actors"].get(rec["actor"])
        if not a: return False, "unknown actor"
        if rec["type"] not in ROLE_RULES: return False, "unknown record type"
        if a["role"] not in ROLE_RULES[rec["type"]]: return False, f"role '{a['role']}' may not create {rec['type']}"
        if not verify(a["pub"], canon(rec), sr["sig"]): return False, "bad signature"
        return True, "ok"
    except Exception as e:
        return False, f"malformed record ({e})"

def block_hash(b): return h(canon({k: b[k] for k in ("index", "prev", "ts", "round", "proposer", "merkle")}))

def genesis():
    b = {"index": 0, "prev": "0" * 64, "ts": 0, "round": 0, "proposer": "genesis", "merkle": h(""), "records": [], "sig": ""}
    b["hash"] = block_hash(b); return b

def make_block(net, chain, records, vid, priv, rnd=0):
    b = {"index": len(chain), "prev": chain[-1]["hash"], "ts": int(time.time()), "round": rnd, "proposer": vid,
         "merkle": merkle([h(canon(r["rec"])) for r in records]), "records": records}
    b["hash"] = block_hash(b); b["sig"] = sign(priv, b["hash"]); return b

def validate_block(net, b, prev):
    try:
        if b["index"] != prev["index"] + 1: return False, "wrong index"
        if b["prev"] != prev["hash"]: return False, "previous hash does not match"
        if b["hash"] != block_hash(b): return False, "block hash does not match its content"
        if b["merkle"] != merkle([h(canon(r["rec"])) for r in b["records"]]): return False, "records were changed (Merkle root mismatch)"
        o = order(net)
        if not 0 <= b["round"] < len(o) or b["proposer"] != o[(b["index"] + b["round"]) % len(o)]: return False, "proposer is not allowed in this turn"
        if not verify(net["validators"][b["proposer"]]["pub"], b["hash"], b["sig"]): return False, "validator signature invalid"
        for r in b["records"]:
            ok, why = check_record(net, r)
            if not ok: return False, why
        return True, "ok"
    except Exception as e:
        return False, f"malformed block ({e})"

def validate_chain(net, chain):
    if not chain or chain[0] != genesis(): return False, 0, "genesis block differs"
    for i in range(1, len(chain)):
        ok, why = validate_block(net, chain[i], chain[i - 1])
        if not ok: return False, i, why
    return True, None, "ok"

def pub_of(priv_hex):
    return Ed25519PrivateKey.from_private_bytes(bytes.fromhex(priv_hex)).public_key().public_bytes(Encoding.Raw, PublicFormat.Raw).hex()
