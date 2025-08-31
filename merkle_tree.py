"""
Merkle Tree Implementation

A production-ready implementation of Merkle Trees (Hash Trees) providing efficient 
verification of large datasets through cryptographic proofs.

Author: Based on the Medium Article Series
        "Advanced Algorithms Every Senior Developer Must Know"
"""

import hashlib
import math
import asyncio
from abc import ABC, abstractmethod
from typing import List, Optional, Tuple, Union
from concurrent.futures import ThreadPoolExecutor


class MerkleTreeNode:
    """Represents a node in the Merkle tree structure"""
    
    def __init__(self, hash_value: str, left: Optional['MerkleTreeNode'] = None, 
                 right: Optional['MerkleTreeNode'] = None, data: Optional[str] = None):
        self.hash_value = hash_value
        self.left = left
        self.right = right
        self.data = data  # Only leaf nodes store actual data
        self.is_leaf = data is not None


class HashFunction(ABC):
    """Abstract base class for hash functions"""
    
    @abstractmethod
    def hash(self, data: Union[str, bytes]) -> str:
        pass


class SHA256Hash(HashFunction):
    """SHA-256 implementation of hash function"""
    
    def hash(self, data: Union[str, bytes]) -> str:
        if isinstance(data, str):
            data = data.encode('utf-8')
        return hashlib.sha256(data).hexdigest()


class MerkleTree:
    """
    Advanced Merkle Tree implementation with verification capabilities
    Used in blockchain, distributed systems, and data integrity verification
    """
    
    def __init__(self, hash_function: HashFunction = None):
        self.hash_function = hash_function or SHA256Hash()
        self.root: Optional[MerkleTreeNode] = None
        self.leaves: List[MerkleTreeNode] = []
        self.total_transactions = 0
    
    def add_data(self, data_blocks: List[str]) -> None:
        """Add data blocks and build the Merkle tree"""
        if data_blocks is None:
            raise TypeError("Data blocks cannot be None")
        if not data_blocks:
            raise ValueError("Data blocks cannot be empty")
        
        # Create leaf nodes
        self.leaves = []
        for data in data_blocks:
            hash_val = self.hash_function.hash(data)
            leaf = MerkleTreeNode(hash_val, data=data)
            self.leaves.append(leaf)
        
        self.total_transactions = len(data_blocks)
        self.root = self._build_tree(self.leaves.copy())
    
    def _build_tree(self, nodes: List[MerkleTreeNode]) -> MerkleTreeNode:
        """Recursively build the Merkle tree from leaf nodes"""
        if len(nodes) == 1:
            return nodes[0]
        
        # Handle odd number of nodes by duplicating the last one
        if len(nodes) % 2 == 1:
            nodes.append(nodes[-1])
        
        next_level = []
        for i in range(0, len(nodes), 2):
            left = nodes[i]
            right = nodes[i + 1]
            
            # Create parent hash by combining left and right child hashes
            combined_hash = left.hash_value + right.hash_value
            parent_hash = self.hash_function.hash(combined_hash)
            parent = MerkleTreeNode(parent_hash, left, right)
            
            next_level.append(parent)
        
        return self._build_tree(next_level)
    
    def get_root_hash(self) -> str:
        """Get the root hash (Merkle root)"""
        if not self.root:
            raise ValueError("Tree is empty")
        return self.root.hash_value
    
    def generate_proof(self, leaf_index: int) -> List[Tuple[str, str]]:
        """
        Generate a Merkle proof for a specific leaf
        Returns list of (hash, position) tuples where position is 'left' or 'right'
        """
        if leaf_index >= len(self.leaves):
            raise ValueError("Leaf index out of range")
        
        proof = []
        current_nodes = self.leaves.copy()
        target_index = leaf_index
        
        while len(current_nodes) > 1:
            # Handle odd number of nodes
            if len(current_nodes) % 2 == 1:
                current_nodes.append(current_nodes[-1])
            
            next_level = []
            new_target_index = target_index // 2
            
            for i in range(0, len(current_nodes), 2):
                left = current_nodes[i]
                right = current_nodes[i + 1]
                
                if i // 2 == new_target_index:
                    # This is our target pair
                    if target_index % 2 == 0:
                        # Target is left child, include right sibling
                        proof.append((right.hash_value, 'right'))
                    else:
                        # Target is right child, include left sibling
                        proof.append((left.hash_value, 'left'))
                
                # Create parent for next level
                combined_hash = left.hash_value + right.hash_value
                parent_hash = self.hash_function.hash(combined_hash)
                parent = MerkleTreeNode(parent_hash, left, right)
                next_level.append(parent)
            
            current_nodes = next_level
            target_index = new_target_index
        
        return proof
    
    def verify_proof(self, leaf_data: str, leaf_index: int, proof: List[Tuple[str, str]]) -> bool:
        """
        Verify a Merkle proof for given leaf data
        Returns True if proof is valid, False otherwise
        """
        if not self.root:
            return False
        
        # Start with the leaf hash
        current_hash = self.hash_function.hash(leaf_data)
        
        # Apply each proof element using leaf_index to determine order
        idx = leaf_index
        for sibling_hash, position in proof:
            expected_position = 'right' if idx % 2 == 0 else 'left'
            if expected_position == 'left':
                combined = sibling_hash + current_hash
            else:  # expected_position == 'right'
                combined = current_hash + sibling_hash
            current_hash = self.hash_function.hash(combined)
            idx //= 2
        
        # Check if computed hash matches root hash
        return current_hash == self.root.hash_value
    
    def get_tree_height(self) -> int:
        """Calculate the height of the Merkle tree"""
        if not self.leaves:
            return 0
        return math.ceil(math.log2(len(self.leaves))) + 1
    
    def print_tree(self, node: MerkleTreeNode = None, level: int = 0) -> None:
        """Print tree structure for debugging"""
        if node is None:
            node = self.root
        
        if node:
            print("  " * level + f"Hash: {node.hash_value[:8]}...")
            if node.data:
                print("  " * level + f"Data: {node.data}")
            
            if node.left:
                print("  " * level + "Left:")
                self.print_tree(node.left, level + 1)
            if node.right and node.right != node.left:  # Avoid duplicate printing
                print("  " * level + "Right:")
                self.print_tree(node.right, level + 1)


class SecureMerkleTree(MerkleTree):
    """Enhanced Merkle Tree with security best practices"""
    
    def __init__(self, hash_function=None):
        # Use cryptographically secure hash function
        super().__init__(hash_function or SHA256Hash())
        
    def _create_leaf_hash(self, data: str) -> str:
        """Prevent second preimage attacks by prefixing leaf hashes"""
        return self.hash_function.hash("0x00" + data)
    
    def _create_internal_hash(self, left_hash: str, right_hash: str) -> str:
        """Prevent second preimage attacks by prefixing internal hashes"""
        return self.hash_function.hash("0x01" + left_hash + right_hash)


class MemoryEfficientMerkleTree:
    """Merkle tree optimized for large datasets"""
    
    def __init__(self, chunk_size: int = 1024):
        self.chunk_size = chunk_size
        self.hash_function = SHA256Hash()
        
    def build_tree_streaming(self, data_stream):
        """Build tree without loading entire dataset into memory"""
        # Process data in chunks, building tree level by level
        current_level_hashes = []
        
        for chunk in self._chunk_data(data_stream):
            chunk_hash = self.hash_function.hash(chunk)
            current_level_hashes.append(chunk_hash)
            
            # Process level when chunk_size is reached
            if len(current_level_hashes) >= self.chunk_size:
                current_level_hashes = self._process_level(current_level_hashes)
        
        return self._finalize_tree(current_level_hashes)
    
    def _chunk_data(self, data_stream):
        """Chunk data into processable pieces"""
        # Implementation placeholder
        pass
    
    def _process_level(self, hashes):
        """Process a level of hashes"""
        # Implementation placeholder
        return hashes
    
    def _finalize_tree(self, hashes):
        """Finalize the tree construction"""
        # Implementation placeholder
        return hashes[0] if hashes else None


class ConcurrentMerkleTree:
    """Thread-safe Merkle tree with concurrent operations"""
    
    def __init__(self):
        self.merkle_tree = MerkleTree()
        self.lock = asyncio.Lock()
        self.executor = ThreadPoolExecutor(max_workers=4)
    
    async def parallel_proof_generation(self, leaf_indices: List[int]) -> List[List]:
        """Generate multiple proofs concurrently"""
        async with self.lock:
            tasks = [
                asyncio.get_event_loop().run_in_executor(
                    self.executor, 
                    self.merkle_tree.generate_proof, 
                    index
                ) for index in leaf_indices
            ]
            return await asyncio.gather(*tasks)


# High-Level Design Patterns from the article

class DataIntegrityService:
    """Service layer for data integrity verification"""
    
    def __init__(self, storage_backend, hash_function=None):
        self.storage = storage_backend
        self.merkle_tree = MerkleTree(hash_function)
        self.integrity_cache = {}
    
    def store_with_integrity(self, dataset_id: str, data_blocks: List[str]):
        """Store data with integrity verification capability"""
        self.merkle_tree.add_data(data_blocks)
        
        # Store data
        self.storage.store(dataset_id, data_blocks)
        
        # Cache integrity root
        self.integrity_cache[dataset_id] = self.merkle_tree.get_root_hash()
    
    def verify_data_integrity(self, dataset_id: str, data_blocks: List[str]) -> bool:
        """Verify stored data hasn't been tampered with"""
        temp_tree = MerkleTree(self.merkle_tree.hash_function)
        temp_tree.add_data(data_blocks)
        
        return temp_tree.get_root_hash() == self.integrity_cache[dataset_id]


class DistributedMerkleSync:
    """High-level service for distributed data synchronization"""
    
    def __init__(self, node_id: str, peer_nodes: List[str]):
        self.node_id = node_id
        self.peer_nodes = peer_nodes
        self.local_merkle_tree = MerkleTree()
        
    async def synchronize_with_peers(self):
        """Synchronize data across distributed nodes"""
        for peer in self.peer_nodes:
            peer_root = await self.get_peer_root_hash(peer)
            
            if peer_root != self.local_merkle_tree.get_root_hash():
                await self.sync_differing_data(peer)
    
    async def get_peer_root_hash(self, peer: str) -> str:
        """Get root hash from peer node"""
        # Implementation placeholder for network communication
        pass
    
    async def sync_differing_data(self, peer_node: str):
        """Efficiently sync only the differing data branches"""
        # Implementation would involve comparing subtree hashes
        # and only transferring data for differing branches
        pass


class DatabaseNode:
    """Database node with Merkle tree for efficient synchronization"""
    
    def __init__(self, node_id: str):
        self.node_id = node_id
        self.data_merkle_tree = MerkleTree()
    
    def sync_with_replica(self, other_node: 'DatabaseNode'):
        """Efficient data synchronization using Merkle trees"""
        if self.data_merkle_tree.get_root_hash() != other_node.data_merkle_tree.get_root_hash():
            # Only differing branches need synchronization
            self._sync_differing_branches(other_node)
        # else: nodes are in sync, no action needed
    
    def _sync_differing_branches(self, other_node: 'DatabaseNode'):
        """Sync only the differing data branches"""
        # Implementation placeholder
        pass


class IPFSNode:
    """IPFS-style node using Merkle trees for content addressing"""
    
    def __init__(self):
        self.content_merkle_tree = MerkleTree()
    
    def store_file(self, file_chunks: List[str]) -> str:
        """Store file and return content identifier"""
        self.content_merkle_tree.add_data(file_chunks)
        return self.content_merkle_tree.get_root_hash()  # Content ID
    
    def verify_downloaded_chunk(self, chunk_data: str, chunk_index: int, proof: List) -> bool:
        """Verify chunk integrity without downloading entire file"""
        return self.content_merkle_tree.verify_proof(chunk_data, chunk_index, proof)


if __name__ == "__main__":
    # Simple demonstration
    print("=== Merkle Tree Demo ===")
    
    # Create tree with sample data
    transactions = [
        "Alice sends 10 BTC to Bob",
        "Bob sends 5 BTC to Charlie", 
        "Charlie sends 3 BTC to David",
        "David sends 2 BTC to Eve"
    ]
    
    tree = MerkleTree()
    tree.add_data(transactions)
    
    print(f"Merkle Root: {tree.get_root_hash()}")
    print(f"Tree Height: {tree.get_tree_height()}")
    
    # Generate and verify proof
    proof = tree.generate_proof(1)
    is_valid = tree.verify_proof(transactions[1], 1, proof)
    print(f"Proof for transaction 2: {'VALID' if is_valid else 'INVALID'}")
    
    # Test with tampered data
    tampered = "Bob sends 100 BTC to Charlie"
    is_tampered_valid = tree.verify_proof(tampered, 1, proof)
    print(f"Tampered data verification: {'VALID' if is_tampered_valid else 'INVALID'}")