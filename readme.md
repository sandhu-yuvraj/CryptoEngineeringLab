# Crypto Engineering Lab

This repository contains my submissions for all three tasks of the **Kharagpur Blockchain Society (KBS)** Core Team Selection process.

## Repository Structure

```text
.
├── pepecoin_report.tex         # Task 1: LaTeX source for the 400-word PDF report
├── PersonalSavingsBank.sol     # Task 2: Solidity Smart Contract (Part A)
├── merkle_tree.py              # Task 3: Merkle Tree & Proof Verification in Python
└── README.md                   # Documentation for all 3 tasks
```

---

## Task 1: Research & Storytelling (`pepecoin_report.tex`)

- **Article Chosen:** *Pepecoin and the Rise of the Meme-Backed Currency* (Stanford Blockchain Review)
- **Format:** Structured LaTeX document designed to compile into a clean, single-page PDF report under the 400-word limit (including title and references).
- **Key Concepts Covered:** ERC-20 tokens, smart contracts, decentralized exchanges (DEXs), liquidity pools, and the economics of internet attention vs. FOMO-driven risk.

### Compiling to PDF
Compile `pepecoin_report.tex` using XeLaTeX or LuaLaTeX (or upload it directly to Overleaf):
```bash
xelatex pepecoin_report.tex
```

---

## Task 2: Solidity Smart Contract Development (`PersonalSavingsBank.sol`)

**Option Chosen:** Part A — Personal Savings Bank (with Bonus).

### Contract Overview
`PersonalSavingsBank` is an Ethereum smart contract that allows anyone to deposit ETH while restricting withdrawals strictly to the contract deployer (`owner`).

### Functions & Features
- **`constructor()`**: Sets `owner = msg.sender` upon deployment.
- **`deposit()`** (`payable`): Accepts ETH deposits greater than `0` wei and emits a `Deposited` event.
- **`getBalance()`** (`view`): Returns the contract's current ETH balance in wei via `address(this).balance`.
- **`withdraw(uint256 amount)`** (`onlyOwner`):
  - Restricted to `owner` via the `onlyOwner` modifier.
  - **Bonus implemented:** Uses `require(amount <= address(this).balance, "Insufficient contract balance")` to prevent over-withdrawal.
  - Transfers ETH safely using `.call{value: amount}("")` and emits a `Withdrawn` event.

### How to Test in Remix IDE
1. Open [Remix IDE](https://remix.ethereum.org/) and create `PersonalSavingsBank.sol`.
2. Compile with Solidity `^0.8.20`.
3. Deploy using the **Remix VM** environment.
4. Enter a value (e.g., `1 Ether`) in the *Value* field and click **`deposit`**.
5. Call **`getBalance`** to confirm the deposited wei balance.
6. Call **`withdraw`** with an amount $\le$ balance from the deployer account (succeeds), then test with an amount $>$ balance or from a different account (reverts as expected).

---

## Task 3: Merkle Tree Implementation in Python (`merkle_tree.py`)

A from-scratch Merkle Tree implementation using only Python's built-in `hashlib` (SHA-256) library.

### How It Works
1. **Hashing:** Each transaction string is encoded as UTF-8 and hashed with SHA-256 to form the leaf level.
2. **Tree Construction:** Adjacent pairs of hashes are concatenated (`left + right`) and hashed to build the parent level. This repeats until a single **Merkle Root** remains.
3. **Edge-Case Handling:**
   - **Odd number of nodes:** When any level has an odd number of nodes (greater than 1), the **final hash at that level is duplicated** so every node has a pair.
   - **Single transaction:** The single leaf hash directly becomes the Merkle Root, and its proof is an empty list `[]`.
   - **Empty list:** `root` is set to `None`, and verification returns `False`.
4. **Merkle Proof Verification:**
   - `get_proof(index)` collects only the sibling hash and its relative position (`"left"` or `"right"`) at each level—$O(\log n)$ hashes instead of the entire tree.
   - `verify_proof(transaction, proof, merkle_root)` hashes the transaction and iteratively combines it with each sibling in the specified order, returning `True` if the final hash matches `merkle_root`.

### Visual Representation (5-Transaction Tree)

```text
                          [ Merkle Root ]
                         /               \
               [ H(H01+H23) ]          [ H(H44+H44) ]
               /           \                |
         [ H01 ]          [ H23 ]        [ H44 ]   <-- H4 duplicated
         /     \          /     \        /     \
       [H0]   [H1]      [H2]   [H3]    [H4]   [H4]*
        |      |         |      |       |
       Tx0    Tx1       Tx2    Tx3     Tx4
```
*(An asterisk `*` indicates a duplicated node used to handle an odd node count.)*

### How to Run & Test
Requires Python 3.7+ (no external packages needed):
```bash
python merkle_tree.py
```

Running the script automatically executes:
1. Tree construction and terminal visualization for 5 transactions.
2. Merkle Proof generation and verification for a valid transaction.
3. **Tampering experiment:** Modifying a single transaction and showing that the Merkle Root changes completely.
4. **Non-member experiment:** Attempting to verify a transaction not in the original list (returns `False`).
5. **Edge-case tests:** Single-transaction and empty-list behavior.

### Made by Yuvraj Singh Sandhu (26MI10111)
