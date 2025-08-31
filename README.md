## Merkle Trees in Python

This repository provides a clear, readable implementation of a Merkle Tree in Python with:

- Building Merkle roots from arbitrary leaves
- Generating inclusion proofs (Merkle proofs)
- Verifying proofs independently
- Support for odd-leaf duplication (Bitcoin-style)
- Pluggable hash functions (e.g., SHA-256, SHA-1, double SHA-256)

### Contents

```
merkle-trees/
├── README.md          # This file
├── merkle_tree.py     # Core implementation
├── examples/
│   ├── demo.py        # Demonstration of tree construction and proofs
│   ├── blockchain.py  # SPV wallet example
│   ├── git_use_case.py# Git commit verification example
│   └── cassandra.py   # Distributed system sync example
├── tests/
│   └── test_merkle.py # Unit tests
└── images/
    ├── merkle_structure.png
    ├── merkle_proof_steps.png
    ├── bitcoin_merkle_use.png
    └── distributed_merkle.png
```

### Quick Start

Requirements: Python 3.8+

Build a Merkle tree and verify a proof:

```bash
python3 examples/demo.py
```

Run unit tests (uses Python's built-in unittest):

```bash
python3 -m unittest -v
```

### Usage

```python
from merkle_tree import MerkleTree, sha256

leaves = [b"a", b"b", b"c", b"d"]
tree = MerkleTree.from_bytes(leaves, hash_function=sha256)
root = tree.root_hex()

index = 2  # leaf 'c'
proof = tree.get_proof(index)
assert MerkleTree.verify_proof(b"c", proof, tree.root, hash_function=sha256)
```

### Hash Functions

- Default: SHA-256 (`sha256`)
- Provide any callable that maps bytes -> bytes. Examples in `examples/` include SHA-1 and Bitcoin-style double SHA-256.

### Images

Illustrations are referenced from the `images/` folder:

- `images/merkle_structure.png`
- `images/merkle_proof_steps.png`
- `images/bitcoin_merkle_use.png`
- `images/distributed_merkle.png`

These are placeholder files here; replace with your own diagrams if needed.

### Examples

- `examples/demo.py`: Basics of building a tree and verifying proofs
- `examples/blockchain.py`: Simulated SPV verification using double SHA-256
- `examples/git_use_case.py`: Verifying a commit is included using SHA-1-based tree
- `examples/cassandra.py`: Demonstrates distributed reconciliation via Merkle roots

### Notes

- Odd number of nodes per level duplicates the last node (Bitcoin-compatible). This behavior can be changed by modifying the `duplicate_odd` flag when constructing `MerkleTree`.
- Leaves are hashed on insertion by default. If you already have pre-hashed leaves, you can set `prehashed=True`.



# merkle-trees