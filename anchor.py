"""Sends the chain head hash and height to the LivestockAnchor contract on Sepolia."""
import streamlit as st
from web3 import Web3

ABI = [
    {"name": "anchor", "type": "function", "stateMutability": "nonpayable",
     "inputs": [{"name": "chainHead", "type": "bytes32"}, {"name": "height", "type": "uint256"}],
     "outputs": []},
    {"name": "isAnchored", "type": "function", "stateMutability": "view",
     "inputs": [{"name": "chainHead", "type": "bytes32"}],
     "outputs": [{"name": "", "type": "bool"}, {"name": "", "type": "uint256"}]},
]


def anchor_head(head_hex, height):
    """head_hex must be the FULL 64-character hash, not the short one shown on screen."""
    w3 = Web3(Web3.HTTPProvider(st.secrets["SEPOLIA_RPC_URL"]))
    if w3.eth.chain_id != 11155111:
        raise RuntimeError(f"SEPOLIA_RPC_URL is not Sepolia (chain id {w3.eth.chain_id}). Use the eth-sepolia link.")
    if not w3.eth.get_code(Web3.to_checksum_address(st.secrets["CONTRACT_ADDRESS"])):
        raise RuntimeError("CONTRACT_ADDRESS has no contract on Sepolia. It should be "
                           "0x87660d9ba141FC0b715e7638f63fa524b518E9AE, not your wallet address.")
    contract = w3.eth.contract(
        address=Web3.to_checksum_address(st.secrets["CONTRACT_ADDRESS"]), abi=ABI)
    head = bytes.fromhex(head_hex.removeprefix("0x"))
    if len(head) != 32:
        raise ValueError("Head hash must be 64 hex characters")
    if contract.functions.isAnchored(head).call()[0]:
        return None  # already anchored

    account = w3.eth.account.from_key(st.secrets["WALLET_PRIVATE_KEY"])
    tx = contract.functions.anchor(head, height).build_transaction({
        "from": account.address,
        "nonce": w3.eth.get_transaction_count(account.address, "pending"),
        "chainId": 11155111,
    })
    signed = account.sign_transaction(tx)
    raw = getattr(signed, "raw_transaction", None) or signed.rawTransaction
    tx_hash = w3.eth.send_raw_transaction(raw)
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash, timeout=180)
    if receipt.status != 1:
        raise RuntimeError("Transaction failed on Sepolia")
    return "https://sepolia.etherscan.io/tx/0x" + tx_hash.hex().removeprefix("0x")
