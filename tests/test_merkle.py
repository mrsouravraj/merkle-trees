"""
Comprehensive test suite for Merkle Tree implementation

Tests all functionality described in the Medium article including:
- Basic tree construction
- Proof generation and verification 
- Security features
- Performance characteristics
- Error handling
"""

import unittest
import time
import hashlib
from unittest.mock import Mock
from merkle_tree import (
    MerkleTree, MerkleTreeNode, SHA256Hash, SecureMerkleTree,
    DataIntegrityService, DatabaseNode
)




class TestMerkleTreeNode(unittest.TestCase):
    """Test MerkleTreeNode class"""
    
    def test_leaf_node_creation(self):
        """Test creating a leaf node with data"""
        node = MerkleTreeNode("abc123", data="test_data")
        self.assertEqual(node.hash_value, "abc123")
        self.assertEqual(node.data, "test_data")
        self.assertTrue(node.is_leaf)
        self.assertIsNone(node.left)
        self.assertIsNone(node.right)
    
    def test_internal_node_creation(self):
        """Test creating an internal node without data"""
        left = MerkleTreeNode("left_hash")
        right = MerkleTreeNode("right_hash")
        parent = MerkleTreeNode("parent_hash", left, right)
        
        self.assertEqual(parent.hash_value, "parent_hash")
        self.assertIsNone(parent.data)
        self.assertFalse(parent.is_leaf)
        self.assertEqual(parent.left, left)
        self.assertEqual(parent.right, right)


class TestSHA256Hash(unittest.TestCase):
    """Test SHA256Hash implementation"""
    
    def setUp(self):
        self.hasher = SHA256Hash()
    
    def test_string_hashing(self):
        """Test hashing string data"""
        result = self.hasher.hash("test")
        expected = hashlib.sha256(b"test").hexdigest()
        self.assertEqual(result, expected)
    
    def test_bytes_hashing(self):
        """Test hashing bytes data"""
        result = self.hasher.hash(b"test")
        expected = hashlib.sha256(b"test").hexdigest()
        self.assertEqual(result, expected)
    
    def test_empty_string(self):
        """Test hashing empty string"""
        result = self.hasher.hash("")
        expected = hashlib.sha256(b"").hexdigest()
        self.assertEqual(result, expected)


class TestMerkleTree(unittest.TestCase):
    """Test core MerkleTree functionality"""
    
    def setUp(self):
        self.tree = MerkleTree()
    
    def test_empty_tree_error(self):
        """Test that empty tree raises appropriate error"""
        with self.assertRaises(ValueError):
            self.tree.get_root_hash()
    
    def test_single_element_tree(self):
        """Test tree with single element"""
        self.tree.add_data(["single_transaction"])
        root_hash = self.tree.get_root_hash()
        
        # Root should be hash of the single element
        expected = SHA256Hash().hash("single_transaction")
        self.assertEqual(root_hash, expected)
    
    def test_two_element_tree(self):
        """Test tree with two elements"""
        data = ["tx1", "tx2"]
        self.tree.add_data(data)
        
        hasher = SHA256Hash()
        hash1 = hasher.hash("tx1")
        hash2 = hasher.hash("tx2")
        expected_root = hasher.hash(hash1 + hash2)
        
        self.assertEqual(self.tree.get_root_hash(), expected_root)
    
    def test_odd_number_elements(self):
        """Test tree construction with odd number of elements"""
        data = ["tx1", "tx2", "tx3"]
        self.tree.add_data(data)
        
        # Should handle odd number by duplicating last element
        self.assertEqual(len(self.tree.leaves), 3)
        root_hash = self.tree.get_root_hash()
        self.assertIsNotNone(root_hash)
    
    def test_four_element_tree_structure(self):
        """Test tree structure with four elements"""
        data = ["tx1", "tx2", "tx3", "tx4"]
        self.tree.add_data(data)
        
        self.assertEqual(len(self.tree.leaves), 4)
        self.assertEqual(self.tree.get_tree_height(), 3)  # Height should be 3
        self.assertIsNotNone(self.tree.root)


class TestMerkleProofs(unittest.TestCase):
    """Test Merkle proof generation and verification"""
    
    def setUp(self):
        self.tree = MerkleTree()
        self.data = ["transaction1", "transaction2", "transaction3", "transaction4"]
        self.tree.add_data(self.data)
    
    def test_proof_generation(self):
        """Test generating proof for each element"""
        for i in range(len(self.data)):
            proof = self.tree.generate_proof(i)
            self.assertIsInstance(proof, list)
            self.assertGreater(len(proof), 0)
            
            # Each proof element should be (hash, position) tuple
            for hash_val, position in proof:
                self.assertIsInstance(hash_val, str)
                self.assertIn(position, ['left', 'right'])
    
    def test_proof_verification_valid(self):
        """Test verifying valid proofs"""
        for i in range(len(self.data)):
            proof = self.tree.generate_proof(i)
            is_valid = self.tree.verify_proof(self.data[i], i, proof)
            self.assertTrue(is_valid, f"Proof for index {i} should be valid")
    
    def test_proof_verification_invalid_data(self):
        """Test that tampered data fails verification"""
        proof = self.tree.generate_proof(1)
        tampered_data = "tampered_transaction2"
        is_valid = self.tree.verify_proof(tampered_data, 1, proof)
        self.assertFalse(is_valid)
    
    def test_proof_verification_wrong_index(self):
        """Test that wrong index fails verification"""
        proof = self.tree.generate_proof(1)
        is_valid = self.tree.verify_proof(self.data[1], 2, proof)  # Wrong index
        self.assertFalse(is_valid)
    
    def test_proof_out_of_range(self):
        """Test that out-of-range index raises error"""
        with self.assertRaises(ValueError):
            self.tree.generate_proof(10)  # Index too large


class TestPerformance(unittest.TestCase):
    """Test performance characteristics mentioned in article"""
    
    def test_large_dataset_performance(self):
        """Test O(log n) performance for large datasets"""
        # Test with 10,000 transactions as mentioned in article
        large_dataset = [f"transaction_{i}" for i in range(10000)]
        tree = MerkleTree()
        
        start_time = time.time()
        tree.add_data(large_dataset)
        build_time = time.time() - start_time
        
        start_time = time.time()
        proof = tree.generate_proof(5000)
        proof_time = time.time() - start_time
        
        # Proof generation should be very fast
        self.assertLess(proof_time, 0.1, "Proof generation should be under 0.1 seconds")
        
        # Proof size should be logarithmic
        self.assertLess(len(proof), 20, "Proof size should be ~log₂(10000) ≈ 14")
        
        # Verify the proof
        is_valid = tree.verify_proof(large_dataset[5000], 5000, proof)
        self.assertTrue(is_valid)
    
    def test_proof_size_scaling(self):
        """Test that proof size scales logarithmically"""
        sizes_and_expected_proof_lengths = [
            (4, 2),      # 2^2 = 4, height = 3, proof ≤ 2
            (8, 3),      # 2^3 = 8, height = 4, proof ≤ 3  
            (16, 4),     # 2^4 = 16, height = 5, proof ≤ 4
            (64, 6),     # 2^6 = 64, height = 7, proof ≤ 6
        ]
        
        for size, max_proof_length in sizes_and_expected_proof_lengths:
            with self.subTest(size=size):
                data = [f"tx_{i}" for i in range(size)]
                tree = MerkleTree()
                tree.add_data(data)
                
                proof = tree.generate_proof(0)
                self.assertLessEqual(len(proof), max_proof_length, 
                                   f"Proof for {size} elements should be ≤ {max_proof_length}")


class TestSecurityFeatures(unittest.TestCase):
    """Test security features mentioned in article"""
    
    def test_secure_merkle_tree(self):
        """Test SecureMerkleTree with prefixed hashes"""
        secure_tree = SecureMerkleTree()
        data = ["tx1", "tx2", "tx3", "tx4"]
        secure_tree.add_data(data)
        
        # Should successfully build and verify
        root_hash = secure_tree.get_root_hash()
        self.assertIsNotNone(root_hash)
        
        # Proofs should still work
        proof = secure_tree.generate_proof(1)
        is_valid = secure_tree.verify_proof(data[1], 1, proof)
        self.assertTrue(is_valid)
    
    def test_hash_function_consistency(self):
        """Test that same data produces same hash"""
        tree1 = MerkleTree()
        tree2 = MerkleTree()
        
        data = ["tx1", "tx2", "tx3"]
        tree1.add_data(data.copy())
        tree2.add_data(data.copy())
        
        self.assertEqual(tree1.get_root_hash(), tree2.get_root_hash())


class TestDataIntegrityService(unittest.TestCase):
    """Test high-level design pattern from article"""
    
    def setUp(self):
        # Mock storage backend
        self.storage = Mock()
        self.service = DataIntegrityService(self.storage)
    
    def test_store_with_integrity(self):
        """Test storing data with integrity verification"""
        data_blocks = ["block1", "block2", "block3"]
        dataset_id = "test_dataset"
        
        self.service.store_with_integrity(dataset_id, data_blocks)
        
        # Storage should be called
        self.storage.store.assert_called_once_with(dataset_id, data_blocks)
        
        # Integrity cache should be populated
        self.assertIn(dataset_id, self.service.integrity_cache)
    
    def test_verify_data_integrity(self):
        """Test verifying stored data integrity"""
        data_blocks = ["block1", "block2", "block3"]
        dataset_id = "test_dataset"
        
        # Store data first
        self.service.store_with_integrity(dataset_id, data_blocks)
        
        # Verify with same data
        is_valid = self.service.verify_data_integrity(dataset_id, data_blocks)
        self.assertTrue(is_valid)
        
        # Verify with tampered data
        tampered_data = ["block1", "tampered_block2", "block3"]
        is_valid = self.service.verify_data_integrity(dataset_id, tampered_data)
        self.assertFalse(is_valid)


class TestDatabaseNode(unittest.TestCase):
    """Test DatabaseNode functionality"""
    
    def test_database_node_creation(self):
        """Test creating database node"""
        node = DatabaseNode("node1")
        self.assertEqual(node.node_id, "node1")
        self.assertIsNotNone(node.data_merkle_tree)


class TestErrorHandling(unittest.TestCase):
    """Test error handling and edge cases"""
    
    def test_empty_data_blocks(self):
        """Test handling empty data blocks"""
        tree = MerkleTree()
        with self.assertRaises(ValueError):
            tree.add_data([])
    
    def test_none_data_blocks(self):
        """Test handling None data blocks"""
        tree = MerkleTree()
        with self.assertRaises(TypeError):
            tree.add_data(None)
    
    def test_verification_without_tree(self):
        """Test verification on empty tree"""
        tree = MerkleTree()
        result = tree.verify_proof("test", 0, [])
        self.assertFalse(result)


class TestRealWorldExamples(unittest.TestCase):
    """Test examples from the article"""
    
    def test_bitcoin_style_transactions(self):
        """Test Bitcoin-style transaction verification"""
        block_transactions = [
            "1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2 -> 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa: 0.5 BTC",
            "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa -> 1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2: 0.3 BTC",
        ]
        
        merkle_tree = MerkleTree()
        merkle_tree.add_data(block_transactions)
        
        # Generate proof for SPV wallet
        proof = merkle_tree.generate_proof(0)
        is_valid = merkle_tree.verify_proof(block_transactions[0], 0, proof)
        self.assertTrue(is_valid)
    
    def test_git_style_commits(self):
        """Test Git-style commit verification"""
        commit_files = [
            "README.md: 2fd4e1c67a2d28fced849ee1bb76e7391b93eb12",
            "src/main.py: a665a45920422f9d417e4867efdc4fb8a04a1f3f",
            "src/utils.py: 5d41402abc4b2a76b9719d911017c592",
            "tests/test_main.py: 7448d8798a4380162d4b56f9b452e2f6f9e24e7a"
        ]
        
        commit_tree = MerkleTree()
        commit_tree.add_data(commit_files)
        commit_hash = commit_tree.get_root_hash()  # This becomes the commit ID
        
        self.assertIsNotNone(commit_hash)
        self.assertEqual(len(commit_hash), 64)  # SHA-256 hex length


if __name__ == '__main__':
    # Run tests with verbosity
    unittest.main(verbosity=2)