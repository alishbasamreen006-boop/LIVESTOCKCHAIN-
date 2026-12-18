# LivestockChain (Phase 1 + own blockchain)

Streamlit app for large livestock farms (cows, buffaloes, goats, sheep, bulls, calves) with its own blockchain.

## Run locally
    pip install -r requirements.txt
    streamlit run app.py
Demo logins: owner/owner123, vet/vet123, buyer/buyer123. Press "Load dummy demo data" in the sidebar (Farm Owner).

## Our blockchain (written from scratch, no ready-made blockchain service)
- lschain.py: blocks linked by SHA-256 hash, Merkle root of records, Ed25519 signatures, validation rules.
- blockchain.py: a network of 5 validator nodes (Farm, Vet Hospital, University, Livestock Department, Dairy Company). Each keeps its own copy and re-checks every block.
  Validators take turns (proof of authority). A record needs at least 3 of 5 valid, online nodes.
  Records are signed by role keys; only a vet can add vaccinations or treatments, only the owner can register or sell.
- netpage.py: "Blockchain Network" page. Tamper one node (it turns red), turn a node off, heal it, explore the blocks.
- Only fingerprints go on the chain. Full records stay in the database (farm.db). Verify & QR compares both.

## Files (all in one folder)
app.py, auth.py, db.py, service.py, seed.py, ui.py, photos.py, livestock.py, lschain.py, blockchain.py, netpage.py, requirements.txt
farm.db and ledger_data.json are created at run time. ledger_data.json holds DEMO private keys, never share real keys.

## Next
Supabase database, per-user keys, nodes on separate machines (see livestockchain_nodes), anchoring the head hash on a public test network.

## Real photos
Photos are flat files next to app.py (no folders), named species_breed_number.jpg, for example cow_sahiwal_1.jpg, buffalo_nili-ravi_2.jpg.
cover.jpg is the wide banner. An animal shows (1) the photo uploaded for it, else (2) a photo of its breed, else (3) any photo of its species, else a plain green tile.
To add more photos just upload more files with the same naming (for example goat_teddy_1.jpg). svg_art.py (old cartoons) is no longer used: delete it from the repo.
Register a new animal: pick a breed from the list or choose "Other" and type any new breed; you can upload a photo of the animal (stored in the database).
Note: farm.db resets when Streamlit Cloud restarts, so uploaded animal photos and demo data are lost then (Supabase in Phase 2 fixes this).

## Blockchain network
Five validator nodes (farm, vet hospital, university, livestock department, dairy company). A record needs 3 of 5 valid, online nodes. Changing the number of nodes makes an old ledger_data.json unusable, so the app starts a fresh ledger and re-anchors the database records automatically.
