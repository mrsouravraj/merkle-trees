"""
Blockchain SPV (Simplified Payment Verification) Example

Demonstrates how Bitcoin-style wallets can verify transactions without 
downloading the entire blockchain using Merkle proofs.

Based on the blockchain use case from the Medium article.
"""
import os
import sys

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from merkle_tree import MerkleTree


class SPVWallet:
    """Simplified Payment Verification wallet implementation"""
    
    def __init__(self, wallet_address: str):
        self.wallet_address = wallet_address
        self.verified_transactions = []
    
    def verify_transaction(self, transaction: str, tx_index: int, 
                         merkle_root: str, proof: list) -> bool:
        """
        Verify a transaction using Merkle proof without downloading full block
        
        Args:
            transaction: The transaction to verify
            tx_index: Index of transaction in the block
            merkle_root: The Merkle root from block header
            proof: Merkle proof for the transaction
            
        Returns:
            bool: True if transaction is verified
        """
        # Create temporary tree with just the root
        temp_tree = MerkleTree()
        temp_tree.root = type('MockRoot', (), {'hash_value': merkle_root})()
        
        # Verify using the proof
        is_valid = temp_tree.verify_proof(transaction, tx_index, proof)
        
        if is_valid:
            self.verified_transactions.append({
                'transaction': transaction,
                'block_merkle_root': merkle_root,
                'verified': True
            })
            print(f"✓ Transaction verified: {transaction[:50]}...")
        else:
            print(f"✗ Transaction verification failed: {transaction[:50]}...")
        
        return is_valid


class BlockchainNode:
    """Full blockchain node that can provide proofs to SPV wallets"""
    
    def __init__(self, node_id: str):
        self.node_id = node_id
        self.blocks = []
    
    def add_block(self, transactions: list) -> dict:
        """Add a new block with transactions"""
        # Build Merkle tree for the block
        merkle_tree = MerkleTree()
        merkle_tree.add_data(transactions)
        
        block = {
            'block_number': len(self.blocks),
            'merkle_root': merkle_tree.get_root_hash(),
            'transactions': transactions,
            'merkle_tree': merkle_tree,
            'transaction_count': len(transactions)
        }
        
        self.blocks.append(block)
        print(f"Block {block['block_number']} added with {len(transactions)} transactions")
        print(f"Merkle Root: {block['merkle_root']}")
        
        return block
    
    def get_transaction_proof(self, block_number: int, tx_index: int) -> dict:
        """Generate proof for a specific transaction"""
        if block_number >= len(self.blocks):
            raise ValueError("Block not found")
        
        block = self.blocks[block_number]
        merkle_tree = block['merkle_tree']
        
        if tx_index >= len(block['transactions']):
            raise ValueError("Transaction not found")
        
        proof = merkle_tree.generate_proof(tx_index)
        
        return {
            'transaction': block['transactions'][tx_index],
            'tx_index': tx_index,
            'merkle_root': block['merkle_root'],
            'proof': proof,
            'block_number': block_number
        }
    
    def get_block_header(self, block_number: int) -> dict:
        """Get block header (what SPV wallets download)"""
        if block_number >= len(self.blocks):
            raise ValueError("Block not found")
        
        block = self.blocks[block_number]
        return {
            'block_number': block_number,
            'merkle_root': block['merkle_root'],
            'transaction_count': block['transaction_count']
            # In real blockchain: timestamp, previous_hash, nonce, etc.
        }


def demonstrate_spv():
    """Demonstrate SPV wallet verification process"""
    print("=== BLOCKCHAIN SPV DEMONSTRATION ===\n")
    
    # Create a blockchain node
    node = BlockchainNode("node1")
    
    # Create block with transactions
    block_transactions = [
        "1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2 -> 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa: 0.5 BTC",
        "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa -> 1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2: 0.3 BTC",
        "3J98t1WpEZ73CNmQviecrnyiWrnqRhWNLy -> 1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2: 1.2 BTC",
        "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa -> 3J98t1WpEZ73CNmQviecrnyiWrnqRhWNLy: 0.8 BTC",
        "1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2 -> 1C4nddEfJfYfCwkzBsL8L3qczmhFKdxvQp: 2.1 BTC"
    ]
    
    print(f"Full node creating block with {len(block_transactions)} transactions...")
    block = node.add_block(block_transactions)
    
    # SPV wallet wants to verify a specific transaction
    spv_wallet = SPVWallet("1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa")
    target_tx_index = 1  # Second transaction
    
    print(f"\n--- SPV Wallet Verification Process ---")
    print(f"SPV wallet wants to verify transaction {target_tx_index + 1}")
    
    # Step 1: SPV wallet downloads block header (very small)
    header = node.get_block_header(0)
    print(f"Downloaded block header: {header}")
    header_size = len(str(header))  # Approximate size
    
    # Step 2: SPV wallet requests proof for specific transaction
    proof_data = node.get_transaction_proof(0, target_tx_index)
    print(f"Received transaction proof with {len(proof_data['proof'])} elements")
    proof_size = len(str(proof_data))  # Approximate size
    
    # Step 3: SPV wallet verifies the transaction
    is_verified = spv_wallet.verify_transaction(
        proof_data['transaction'],
        proof_data['tx_index'],
        proof_data['merkle_root'],
        proof_data['proof']
    )
    
    # Calculate bandwidth savings
    full_block_size = len(str(block_transactions)) * len(block_transactions)  # Approximate
    spv_download_size = header_size + proof_size
    bandwidth_saved = ((full_block_size - spv_download_size) / full_block_size) * 100
    
    print(f"\n--- Performance Analysis ---")
    print(f"Full block size (approx): {full_block_size} bytes")
    print(f"SPV download size (approx): {spv_download_size} bytes")
    print(f"Bandwidth saved: {bandwidth_saved:.1f}%")
    print(f"Verification result: {'SUCCESS' if is_verified else 'FAILED'}")


def demonstrate_large_block():
    """Demonstrate SPV efficiency with larger block"""
    print("\n=== LARGE BLOCK SPV DEMONSTRATION ===\n")
    
    # Create a large block (simulating real Bitcoin block)
    large_transactions = []
    for i in range(2000):  # Typical Bitcoin block size
        sender = f"addr{i}"
        receiver = f"addr{i+1000}"
        amount = f"{(i % 10) + 0.1:.1f}"
        large_transactions.append(f"{sender} -> {receiver}: {amount} BTC")
    
    print(f"Creating block with {len(large_transactions)} transactions...")
    
    node = BlockchainNode("large_node")
    block = node.add_block(large_transactions)
    
    # SPV wallet verification
    spv_wallet = SPVWallet("test_wallet")
    target_index = 1000  # Middle transaction
    
    print(f"SPV wallet verifying transaction {target_index + 1}...")
    
    proof_data = node.get_transaction_proof(0, target_index)
    proof_size = len(proof_data['proof'])
    
    is_verified = spv_wallet.verify_transaction(
        proof_data['transaction'],
        proof_data['tx_index'],
        proof_data['merkle_root'],
        proof_data['proof']
    )
    
    # Real-world performance numbers
    avg_tx_size = 250  # bytes (typical Bitcoin transaction)
    full_block_size = len(large_transactions) * avg_tx_size
    proof_download_size = proof_size * 32 + 80  # 32 bytes per hash + header
    
    print(f"\n--- Real-world Performance ---")
    print(f"Full block size: ~{full_block_size / 1024:.1f} KB")
    print(f"SPV proof size: ~{proof_download_size} bytes")
    print(f"Bandwidth reduction: {((full_block_size - proof_download_size) / full_block_size) * 100:.2f}%")
    print(f"Mobile wallet can verify transaction with minimal data transfer!")


if __name__ == "__main__":
    demonstrate_spv()
    demonstrate_large_block()