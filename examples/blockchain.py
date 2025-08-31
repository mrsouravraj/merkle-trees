from merkle_tree import MerkleTree, double_sha256


def main() -> None:
    # Simulate transaction ids (txids) as bytes
    txids = [b"tx1", b"tx2", b"tx3", b"tx4", b"tx5"]
    tree = MerkleTree.from_bytes(txids, hash_function=double_sha256)
    print("Block merkle root:", tree.root_hex())

    # SPV: verify inclusion of tx3
    index = 2
    proof = tree.get_proof(index)
    ok = MerkleTree.verify_proof(
        txids[index], proof, tree.root, hash_function=double_sha256
    )
    print("tx3 included?", ok)


if __name__ == "__main__":
    main()


