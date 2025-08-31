"""
Demo script showing Merkle Tree construction and proof verification

This demonstrates the core functionality described in the Medium article:
- Building trees from transaction data
- Generating Merkle proofs
- Verifying data integrity
"""
import os
import sys

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from merkle_tree import MerkleTree, SHA256Hash


def demonstrate_merkle_tree():
    """Demonstrate Merkle Tree functionality with blockchain-like transactions"""
    
    print("=== MERKLE TREE DEMONSTRATION ===\n")
    
    # Create blockchain transactions
    transactions = [
        "Alice sends 10 BTC to Bob",
        "Bob sends 5 BTC to Charlie", 
        "Charlie sends 3 BTC to David",
        "David sends 2 BTC to Eve",
        "Eve sends 1 BTC to Frank",
        "Frank sends 0.5 BTC to Grace",
        "Grace sends 0.3 BTC to Henry",
        "Henry sends 0.1 BTC to Alice"
    ]
    
    print(f"Building Merkle Tree with {len(transactions)} transactions:")
    for i, tx in enumerate(transactions):
        print(f"{i+1}. {tx}")
    
    # Build Merkle Tree
    merkle_tree = MerkleTree()
    merkle_tree.add_data(transactions)
    
    print(f"\nMerkle Root Hash: {merkle_tree.get_root_hash()}")
    print(f"Tree Height: {merkle_tree.get_tree_height()}")
    print(f"Total Transactions: {merkle_tree.total_transactions}")
    
    # Print tree structure
    print("\n=== TREE STRUCTURE ===")
    merkle_tree.print_tree()
    
    # Generate and verify proof for transaction 3
    target_tx_index = 2  # "Charlie sends 3 BTC to David"
    target_tx = transactions[target_tx_index]
    
    print(f"\n=== PROOF GENERATION AND VERIFICATION ===")
    print(f"Generating proof for transaction {target_tx_index + 1}: '{target_tx}'")
    
    proof = merkle_tree.generate_proof(target_tx_index)
    print(f"\nMerkle Proof (length: {len(proof)}):")
    for i, (hash_val, position) in enumerate(proof):
        print(f"  {i+1}. {position}: {hash_val[:16]}...")
    
    # Verify the proof
    is_valid = merkle_tree.verify_proof(target_tx, target_tx_index, proof)
    print(f"\nProof Verification Result: {'VALID' if is_valid else 'INVALID'}")
    
    # Test with tampered data
    tampered_tx = "Charlie sends 100 BTC to David"  # Tampered transaction
    is_tampered_valid = merkle_tree.verify_proof(tampered_tx, target_tx_index, proof)
    print(f"Tampered Transaction Verification: {'VALID' if is_tampered_valid else 'INVALID'}")
    
    return merkle_tree, proof


def performance_demo():
    """Demonstrate performance benefits with larger datasets"""
    print("\n=== PERFORMANCE DEMONSTRATION ===")
    
    import time
    
    # Test with larger dataset
    large_dataset = [f"transaction_{i}" for i in range(1000)]
    tree = MerkleTree()
    
    # Measure tree construction time
    start_time = time.time()
    tree.add_data(large_dataset)
    build_time = time.time() - start_time
    
    print(f"Built tree with {len(large_dataset)} transactions in {build_time:.4f} seconds")
    
    # Measure proof generation time
    start_time = time.time()
    proof = tree.generate_proof(500)
    proof_time = time.time() - start_time
    
    print(f"Generated proof in {proof_time:.6f} seconds")
    print(f"Proof size: {len(proof)} hashes (vs {len(large_dataset)} full transactions)")
    print(f"Space savings: {((len(large_dataset) - len(proof)) / len(large_dataset)) * 100:.1f}%")
    
    # Verify proof performance
    start_time = time.time()
    is_valid = tree.verify_proof(large_dataset[500], 500, proof)
    verify_time = time.time() - start_time
    
    print(f"Verified proof in {verify_time:.6f} seconds: {'VALID' if is_valid else 'INVALID'}")


def interactive_demo():
    """Interactive demonstration allowing user input"""
    print("\n=== INTERACTIVE DEMO ===")
    print("Enter transactions (one per line, empty line to finish):")
    
    transactions = []
    while True:
        tx = input(f"Transaction {len(transactions) + 1}: ")
        if not tx.strip():
            break
        transactions.append(tx.strip())
    
    if not transactions:
        print("No transactions entered.")
        return
    
    tree = MerkleTree()
    tree.add_data(transactions)
    
    print(f"\nMerkle Root: {tree.get_root_hash()}")
    
    # Allow user to verify any transaction
    while True:
        try:
            index_input = input(f"\nEnter transaction index to verify (0-{len(transactions)-1}, or 'q' to quit): ")
            if index_input.lower() == 'q':
                break
            
            index = int(index_input)
            if 0 <= index < len(transactions):
                proof = tree.generate_proof(index)
                is_valid = tree.verify_proof(transactions[index], index, proof)
                print(f"Verification for '{transactions[index]}': {'VALID' if is_valid else 'INVALID'}")
                print(f"Proof length: {len(proof)} hashes")
            else:
                print("Invalid index")
        except ValueError:
            print("Please enter a valid number or 'q'")
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    # Run all demonstrations
    demonstrate_merkle_tree()
    performance_demo()
    
    # Uncomment for interactive demo
    # interactive_demo() 