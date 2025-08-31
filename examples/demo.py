from merkle_tree import MerkleTree, sha256


def main() -> None:
    leaves = [b"a", b"b", b"c", b"d"]
    tree = MerkleTree.from_bytes(leaves, hash_function=sha256)
    print("Root:", tree.root_hex())

    for i, leaf in enumerate(leaves):
        proof = tree.get_proof(i)
        ok = MerkleTree.verify_proof(leaf, proof, tree.root, hash_function=sha256)
        print(f"Leaf index {i} included?", ok)


if __name__ == "__main__":
    main()


