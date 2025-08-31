from merkle_tree import MerkleTree, sha1


def main() -> None:
    # Simulate commit ids as bytes (Git uses SHA-1 historically)
    commits = [b"c1", b"c2", b"c3", b"c4", b"c5", b"c6"]
    tree = MerkleTree.from_bytes(commits, hash_function=sha1)
    print("Commit merkle root:", tree.root_hex())

    index = 4
    proof = tree.get_proof(index)
    ok = MerkleTree.verify_proof(commits[index], proof, tree.root, hash_function=sha1)
    print("Commit included?", ok)


if __name__ == "__main__":
    main()


