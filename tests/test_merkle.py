import unittest

from merkle_tree import MerkleTree, MerkleProofItem, sha256, double_sha256, sha1


class TestMerkleTree(unittest.TestCase):
    def test_root_basic(self):
        leaves = [b"a", b"b", b"c", b"d"]
        tree = MerkleTree.from_bytes(leaves)
        self.assertEqual(len(tree.root), 32)

    def test_proof_and_verify(self):
        leaves = [b"a", b"b", b"c", b"d"]
        tree = MerkleTree.from_bytes(leaves, hash_function=sha256)
        for i, leaf in enumerate(leaves):
            proof = tree.get_proof(i)
            self.assertTrue(
                MerkleTree.verify_proof(leaf, proof, tree.root, hash_function=sha256)
            )

    def test_odd_number_of_leaves_duplicate(self):
        leaves = [b"a", b"b", b"c"]
        tree = MerkleTree.from_bytes(leaves, duplicate_odd=True)
        self.assertEqual(len(tree.levels[0]), 3)
        # last leaf should have a sibling equal to itself in proof
        proof = tree.get_proof(2)
        dirs = [p.direction for p in proof]
        sibs = [p.sibling for p in proof]
        # since leaves are hashed on insertion, sibling should equal sha256(b"c")
        from merkle_tree import sha256 as _sha256
        self.assertIn(_sha256(b"c"), sibs)
        self.assertIn("right", dirs)
        self.assertTrue(MerkleTree.verify_proof(b"c", proof, tree.root))

    def test_odd_number_of_leaves_carry(self):
        leaves = [b"a", b"b", b"c"]
        tree = MerkleTree.from_bytes(leaves, duplicate_odd=False)
        # should still produce a root
        self.assertEqual(len(tree.root), 32)
        for i, leaf in enumerate(leaves):
            proof = tree.get_proof(i)
            self.assertTrue(MerkleTree.verify_proof(leaf, proof, tree.root))

    def test_custom_hash_double_sha256(self):
        leaves = [b"x", b"y", b"z", b"w"]
        tree = MerkleTree.from_bytes(leaves, hash_function=double_sha256)
        for i, leaf in enumerate(leaves):
            proof = tree.get_proof(i)
            self.assertTrue(
                MerkleTree.verify_proof(
                    leaf, proof, tree.root, hash_function=double_sha256
                )
            )

    def test_sha1(self):
        leaves = [b"1", b"2", b"3", b"4"]
        tree = MerkleTree.from_bytes(leaves, hash_function=sha1)
        for i, leaf in enumerate(leaves):
            proof = tree.get_proof(i)
            self.assertTrue(
                MerkleTree.verify_proof(leaf, proof, tree.root, hash_function=sha1)
            )

    def test_invalid_index(self):
        leaves = [b"a", b"b"]
        tree = MerkleTree.from_bytes(leaves)
        with self.assertRaises(IndexError):
            tree.get_proof(-1)
        with self.assertRaises(IndexError):
            tree.get_proof(2)

    def test_empty(self):
        with self.assertRaises(ValueError):
            MerkleTree([], hash_function=sha256)


if __name__ == "__main__":
    unittest.main()


