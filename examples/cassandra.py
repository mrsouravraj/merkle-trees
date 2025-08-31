from merkle_tree import MerkleTree, sha256


def simulate_partition_sync(partition_a: list[bytes], partition_b: list[bytes]) -> None:
    tree_a = MerkleTree.from_bytes(partition_a, hash_function=sha256)
    tree_b = MerkleTree.from_bytes(partition_b, hash_function=sha256)

    print("Replica A root:", tree_a.root_hex())
    print("Replica B root:", tree_b.root_hex())

    if tree_a.root == tree_b.root:
        print("Replicas are in sync")
    else:
        print("Replicas diverged; walk subtrees (not implemented here)")


def main() -> None:
    partition_a = [b"k1:v1", b"k2:v2", b"k3:v3", b"k4:v4"]
    partition_b = [b"k1:v1", b"k2:v2", b"k3:vDIFF", b"k4:v4"]
    simulate_partition_sync(partition_a, partition_b)


if __name__ == "__main__":
    main()


