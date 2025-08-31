"""
Git-style Merkle Tree Implementation

Demonstrates how Git uses Merkle trees for commit verification and 
repository integrity checking.

Based on the Git use case from the Medium article.
"""

from merkle_tree import MerkleTree
import time


class GitCommit:
    """Represents a Git commit with file changes"""
    
    def __init__(self, author: str, message: str):
        self.author = author
        self.message = message
        self.timestamp = time.time()
        self.files = {}  # filename -> content_hash
        self.merkle_tree = MerkleTree()
        self.commit_hash = None
    
    def add_file(self, filename: str, content: str):
        """Add or modify a file in this commit"""
        content_hash = self.merkle_tree.hash_function.hash(content)
        self.files[filename] = content_hash
        print(f"Added {filename}: {content_hash[:16]}...")
    
    def finalize_commit(self):
        """Create the commit by building Merkle tree of files"""
        if not self.files:
            raise ValueError("Cannot commit without files")
        
        # Create file representations for Merkle tree
        file_entries = []
        for filename, content_hash in self.files.items():
            file_entries.append(f"{filename}: {content_hash}")
        
        # Build Merkle tree
        self.merkle_tree.add_data(file_entries)
        self.commit_hash = self.merkle_tree.get_root_hash()
        
        print(f"Commit {self.commit_hash[:16]}... created by {self.author}")
        print(f"Message: {self.message}")
        return self.commit_hash
    
    def verify_file_integrity(self, filename: str, content: str) -> bool:
        """Verify a file hasn't been tampered with"""
        if filename not in self.files:
            return False
        
        # Calculate hash of provided content
        provided_hash = self.merkle_tree.hash_function.hash(content)
        stored_hash = self.files[filename]
        
        return provided_hash == stored_hash
    
    def get_file_proof(self, filename: str):
        """Get Merkle proof for a specific file"""
        file_entries = [f"{fname}: {fhash}" for fname, fhash in self.files.items()]
        filenames = list(self.files.keys())
        
        try:
            file_index = filenames.index(filename)
            return self.merkle_tree.generate_proof(file_index)
        except ValueError:
            raise ValueError(f"File {filename} not found in commit")


class GitRepository:
    """Simplified Git repository with Merkle-based integrity"""
    
    def __init__(self, repo_name: str):
        self.repo_name = repo_name
        self.commits = []
        self.current_files = {}  # filename -> content
    
    def modify_file(self, filename: str, content: str):
        """Modify a file in the working directory"""
        self.current_files[filename] = content
        print(f"Modified {filename}")
    
    def commit(self, author: str, message: str) -> str:
        """Create a new commit with current file changes"""
        commit = GitCommit(author, message)
        
        # Add all current files to commit
        for filename, content in self.current_files.items():
            commit.add_file(filename, content)
        
        commit_hash = commit.finalize_commit()
        self.commits.append(commit)
        
        return commit_hash
    
    def verify_repository_integrity(self) -> bool:
        """Verify integrity of all commits in repository"""
        print(f"\n--- Verifying {self.repo_name} Repository Integrity ---")
        
        all_valid = True
        for i, commit in enumerate(self.commits):
            # Rebuild Merkle tree and check hash
            file_entries = [f"{fname}: {fhash}" for fname, fhash in commit.files.items()]
            
            temp_tree = MerkleTree()
            temp_tree.add_data(file_entries)
            calculated_hash = temp_tree.get_root_hash()
            
            is_valid = calculated_hash == commit.commit_hash
            status = "✓ VALID" if is_valid else "✗ CORRUPTED"
            
            print(f"Commit {i+1}: {commit.commit_hash[:16]}... {status}")
            
            if not is_valid:
                all_valid = False
        
        return all_valid
    
    def get_commit(self, commit_index: int) -> GitCommit:
        """Get a specific commit"""
        if 0 <= commit_index < len(self.commits):
            return self.commits[commit_index]
        raise ValueError("Commit not found")
    
    def show_history(self):
        """Show commit history"""
        print(f"\n--- {self.repo_name} Commit History ---")
        for i, commit in enumerate(self.commits):
            print(f"{i+1}. {commit.commit_hash[:16]}... by {commit.author}")
            print(f"   {commit.message}")
            print(f"   Files: {', '.join(commit.files.keys())}")


def demonstrate_git_workflow():
    """Demonstrate Git-style workflow with Merkle trees"""
    print("=== GIT MERKLE TREE DEMONSTRATION ===\n")
    
    # Create repository
    repo = GitRepository("my-project")
    
    # Initial commit
    print("--- Initial Commit ---")
    repo.modify_file("README.md", "# My Project\nThis is a sample project.")
    repo.modify_file("main.py", "def main():\n    print('Hello, World!')")
    repo.modify_file("config.json", '{"version": "1.0", "debug": false}')
    
    commit1_hash = repo.commit("Alice", "Initial commit with basic files")
    
    # Second commit
    print("\n--- Second Commit ---")
    repo.modify_file("main.py", "def main():\n    print('Hello, World!')\n    print('Updated!')")
    repo.modify_file("utils.py", "def helper():\n    return 'utility function'")
    
    commit2_hash = repo.commit("Bob", "Add utility function and update main")
    
    # Third commit
    print("\n--- Third Commit ---")
    repo.modify_file("tests.py", "import unittest\n\nclass TestMain(unittest.TestCase):\n    pass")
    
    commit3_hash = repo.commit("Alice", "Add test file")
    
    # Show repository state
    repo.show_history()
    
    # Verify repository integrity
    is_valid = repo.verify_repository_integrity()
    print(f"\nRepository integrity: {'VALID' if is_valid else 'CORRUPTED'}")
    
    return repo


def demonstrate_file_verification():
    """Demonstrate individual file verification"""
    print("\n=== FILE VERIFICATION DEMONSTRATION ===\n")
    
    repo = demonstrate_git_workflow()
    
    # Get the second commit
    commit = repo.get_commit(1)  # Second commit (index 1)
    
    print(f"Verifying files in commit: {commit.commit_hash[:16]}...")
    
    # Test file verification
    test_cases = [
        ("main.py", "def main():\n    print('Hello, World!')\n    print('Updated!')"),  # Correct
        ("utils.py", "def helper():\n    return 'utility function'"),  # Correct
        ("main.py", "def main():\n    print('Hello, Hacker!')"),  # Tampered
        ("nonexistent.py", "malicious code")  # Doesn't exist
    ]
    
    for filename, content in test_cases:
        try:
            is_valid = commit.verify_file_integrity(filename, content)
            status = "✓ VALID" if is_valid else "✗ TAMPERED"
            print(f"{filename}: {status}")
        except Exception as e:
            print(f"{filename}: ✗ ERROR - {e}")


def demonstrate_merkle_proof_verification():
    """Demonstrate Merkle proof verification for files"""
    print("\n=== MERKLE PROOF VERIFICATION ===\n")
    
    # Create a commit with multiple files
    commit = GitCommit("Charlie", "Multi-file commit for proof demo")
    
    files = {
        "src/main.py": "def main(): pass",
        "src/utils.py": "def util(): pass", 
        "tests/test_main.py": "import unittest",
        "tests/test_utils.py": "import unittest",
        "README.md": "# Project",
        "LICENSE": "MIT License",
        "setup.py": "from setuptools import setup",
        "requirements.txt": "pytest==7.0"
    }
    
    for filename, content in files.items():
        commit.add_file(filename, content)
    
    commit.finalize_commit()
    
    # Generate and verify proof for a specific file
    target_file = "src/main.py"
    print(f"Generating Merkle proof for: {target_file}")
    
    try:
        proof = commit.get_file_proof(target_file)
        print(f"Proof generated with {len(proof)} elements")
        
        # Verify the proof
        file_entries = [f"{fname}: {commit.files[fname]}" for fname in files.keys()]
        filenames = list(files.keys())
        target_index = filenames.index(target_file)
        target_entry = f"{target_file}: {commit.files[target_file]}"
        
        is_valid = commit.merkle_tree.verify_proof(target_entry, target_index, proof)
        print(f"Proof verification: {'VALID' if is_valid else 'INVALID'}")
        
        # Performance comparison
        print(f"\n--- Performance Analysis ---")
        print(f"Total files in commit: {len(files)}")
        print(f"Proof size: {len(proof)} hashes")
        print(f"Verification efficiency: {len(proof)}/{len(files)} = {(len(proof)/len(files)*100):.1f}% of full verification")
        
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    demonstrate_git_workflow()
    demonstrate_file_verification() 
    demonstrate_merkle_proof_verification()