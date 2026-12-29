"""
Merkle Tree Implementation from Scratch (Task 3 - Kharagpur Blockchain Society)

Uses only Python's standard `hashlib` library (SHA-256).
Odd-node handling: When a level has an odd number of nodes (> 1),
the last hash at that level is duplicated before pairing.
"""

import hashlib
from typing import List, Optional, Tuple


def sha256_hash(data: str) -> str:
    """Return the hexadecimal SHA-256 hash of a UTF-8 string."""
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


class MerkleTree:
    """A binary Merkle Tree built from a list of string transactions."""

    def __init__(self, transactions: List[str]) -> None:
        self.transactions: List[str] = list(transactions)
        self.levels: List[List[str]] = []
        self.root: Optional[str] = None
        self._build_tree()

    def _build_tree(self) -> None:
        """Build the Merkle Tree bottom-up from leaf hashes to the Merkle Root."""
        if not self.transactions:
            self.levels = []
            self.root = None
            return

        # Level 0: SHA-256 hashes of individual transactions (leaf nodes)
        current_level = [sha256_hash(tx) for tx in self.transactions]
        self.levels.append(current_level)

        # Repeatedly pair and hash until a single root hash remains
        while len(current_level) > 1:
            working_level = list(current_level)
            # Edge case: duplicate the last hash if the level has an odd number of nodes
            if len(working_level) % 2 == 1:
                working_level.append(working_level[-1])

            next_level: List[str] = []
            for i in range(0, len(working_level), 2):
                combined = working_level[i] + working_level[i + 1]
                next_level.append(sha256_hash(combined))

            self.levels.append(next_level)
            current_level = next_level

        self.root = current_level[0]

    def get_root(self) -> Optional[str]:
        """Return the Merkle Root, or None if the tree is empty."""
        return self.root

    def get_proof(self, index: int) -> List[Tuple[str, str]]:
        """
        Generate a Merkle Proof for the transaction at `index`.

        Returns a list of (sibling_hash, position) tuples, where `position` is
        'left' or 'right', indicating which side the sibling hash goes on when
        concatenating during verification.
        """
        if not self.levels:
            raise ValueError("Cannot generate proof for an empty Merkle Tree.")
        if index < 0 or index >= len(self.transactions):
            raise IndexError(f"Transaction index {index} out of range.")

        proof: List[Tuple[str, str]] = []
        current_index = index

        # Traverse from leaf level up to the level just below the root
        for level in self.levels[:-1]:
            working_level = list(level)
            if len(working_level) % 2 == 1:
                working_level.append(working_level[-1])

            if current_index % 2 == 0:
                sibling_hash = working_level[current_index + 1]
                proof.append((sibling_hash, "right"))
            else:
                sibling_hash = working_level[current_index - 1]
                proof.append((sibling_hash, "left"))

            current_index //= 2

        return proof

    @staticmethod
    def verify_proof(
        tx_hash: str,
        proof: List[Tuple[str, str]],
        merkle_root: Optional[str],
    ) -> bool:
        """
        Verify a transaction's inclusion using only its hash, its Merkle Proof
        (sibling hashes + positions), and the expected Merkle Root.
        Does NOT rebuild the tree.
        """
        if merkle_root is None:
            return False

        computed_hash = tx_hash
        for sibling_hash, position in proof:
            if position == "left":
                computed_hash = sha256_hash(sibling_hash + computed_hash)
            elif position == "right":
                computed_hash = sha256_hash(computed_hash + sibling_hash)
            else:
                raise ValueError(f"Invalid sibling position: {position}")

        return computed_hash == merkle_root

    def print_tree(self) -> None:
        """Print a readable ASCII representation of the tree levels."""
        if not self.levels:
            print("(Empty Merkle Tree)")
            return

        total_levels = len(self.levels)
        for idx in range(total_levels - 1, -1, -1):
            label = "Root  " if idx == total_levels - 1 else (
                "Leaves" if idx == 0 else f"Lvl {idx} "
            )
            short_hashes = [h[:10] + "..." for h in self.levels[idx]]
            print(f"  {label}: {short_hashes}")


def run_demo() -> None:
    print("=" * 68)
    print("MERKLE TREE DEMONSTRATION & EXPERIMENTS")
    print("=" * 68)

    # 1. Build a Merkle Tree with an odd number of transactions (5)
    transactions = [
        "Alice pays Bob 10 ETH",
        "Bob pays Charlie 4 ETH",
        "Charlie pays Dave 2 ETH",
        "Dave pays Eve 1 ETH",
        "Eve pays Frank 0.5 ETH",
    ]
    tree = MerkleTree(transactions)
    print("\n1. Original Tree (5 transactions -> odd-node duplication applied):")
    tree.print_tree()
    print(f"   Merkle Root: {tree.get_root()}")

    # 2. Merkle Proof Generation & Verification (valid transaction)
    target_idx = 2
    target_tx = transactions[target_idx]
    target_hash = sha256_hash(target_tx)
    proof = tree.get_proof(target_idx)

    print(f"\n2. Merkle Proof for Tx[{target_idx}] ('{target_tx}'):")
    print(f"   Tx Hash : {target_hash[:16]}...")
    for step, (sib, pos) in enumerate(proof, 1):
        print(f"   Step {step}  : sibling={sib[:16]}... ({pos})")

    is_valid = MerkleTree.verify_proof(target_hash, proof, tree.get_root())
    print(f"   Verification Result: {is_valid}")

    # 3. Experiment A: Tampering with a single transaction
    tampered_transactions = list(transactions)
    tampered_transactions[2] = "Charlie pays Dave 200 ETH"  # Modified amount
    tampered_tree = MerkleTree(tampered_transactions)

    print("\n3. Experiment A - Modifying One Transaction:")
    print(f"   Original Root : {tree.get_root()}")
    print(f"   Tampered Root : {tampered_tree.get_root()}")
    print(f"   Roots Match?  : {tree.get_root() == tampered_tree.get_root()}")

    # 4. Experiment B: Verifying a transaction NOT in the original list
    fake_tx = "Mallory pays Mallory 999 ETH"
    fake_hash = sha256_hash(fake_tx)
    fake_valid = MerkleTree.verify_proof(fake_hash, proof, tree.get_root())

    print("\n4. Experiment B - Verifying a Non-Member Transaction:")
    print(f"   Fake Tx            : '{fake_tx}'")
    print(f"   Verification Result: {fake_valid}")

    # 5. Edge Cases
    print("\n5. Edge Cases:")
    empty_tree = MerkleTree([])
    print(f"   Empty list   -> Root: {empty_tree.get_root()}")

    single_tree = MerkleTree(["Genesis Tx"])
    single_hash = sha256_hash("Genesis Tx")
    single_proof = single_tree.get_proof(0)
    single_valid = MerkleTree.verify_proof(
        single_hash, single_proof, single_tree.get_root()
    )
    print(f"   Single tx    -> Root: {single_tree.get_root()[:16]}...")
    print(f"   Single proof -> {single_proof}, Valid: {single_valid}")

    odd3_tree = MerkleTree(["Tx1", "Tx2", "Tx3"])
    odd3_proof = odd3_tree.get_proof(2)
    odd3_valid = MerkleTree.verify_proof(
        sha256_hash("Tx3"), odd3_proof, odd3_tree.get_root()
    )
    print(f"   3 txs (odd)  -> Root: {odd3_tree.get_root()[:16]}..., Tx3 Valid: {odd3_valid}")


if __name__ == "__main__":
    run_demo()