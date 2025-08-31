"""
Cassandra-style Distributed System Synchronization

Demonstrates how distributed databases like Apache Cassandra use Merkle trees 
for efficient anti-entropy repair and replica synchronization.

Based on the distributed systems use case from the Medium article.
"""

import asyncio
import random
from typing import Dict, List, Set
from merkle_tree import MerkleTree, DatabaseNode


class CassandraNode(DatabaseNode):
    """Enhanced database node with Cassandra-like features"""
    
    def __init__(self, node_id: str, datacenter: str = "DC1"):
        super().__init__(node_id)
        self.datacenter = datacenter
        self.data_store = {}  # key -> value storage
        self.last_sync = {}   # node_id -> timestamp
        self.repair_count = 0
    
    def write_data(self, key: str, value: str, timestamp: float = None):
        """Write data to this node"""
        if timestamp is None:
            timestamp = asyncio.get_event_loop().time()
        
        self.data_store[key] = {
            'value': value,
            'timestamp': timestamp
        }
        print(f"Node {self.node_id}: Wrote {key} = {value}")
        
        # Rebuild Merkle tree after data change
        self._rebuild_merkle_tree()
    
    def _rebuild_merkle_tree(self):
        """Rebuild Merkle tree from current data"""
        if not self.data_store:
            return
        
        # Create data entries for Merkle tree
        data_entries = []
        for key in sorted(self.data_store.keys()):  # Sort for consistency
            data = self.data_store[key]
            entry = f"{key}:{data['value']}:{data['timestamp']}"
            data_entries.append(entry)
        
        self.data_merkle_tree.add_data(data_entries)
    
    def get_data_summary(self) -> Dict:
        """Get summary of node's data for comparison"""
        return {
            'node_id': self.node_id,
            'merkle_root': self.data_merkle_tree.get_root_hash() if self.data_store else "empty",
            'data_count': len(self.data_store),
            'keys': sorted(self.data_store.keys())
        }
    
    async def sync_with_replica(self, other_node: 'CassandraNode'):
        """Enhanced synchronization with detailed logging"""
        print(f"\n--- Syncing {self.node_id} with {other_node.node_id} ---")
        
        my_summary = self.get_data_summary()
        other_summary = other_node.get_data_summary()
        
        print(f"{self.node_id} root: {my_summary['merkle_root'][:16]}...")
        print(f"{other_node.node_id} root: {other_summary['merkle_root'][:16]}...")
        
        if my_summary['merkle_root'] == other_summary['merkle_root']:
            print("✓ Nodes are in sync - no repair needed")
            return
        
        print("⚠ Merkle roots differ - starting repair process")
        await self._perform_repair(other_node)
    
    async def _perform_repair(self, other_node: 'CassandraNode'):
        """Perform anti-entropy repair with another node"""
        self.repair_count += 1
        other_node.repair_count += 1
        
        # In a real implementation, this would:
        # 1. Compare Merkle tree branches to find differences
        # 2. Exchange only the differing data ranges
        # 3. Resolve conflicts based on timestamps
        
        # Simplified repair: compare all keys and sync newer values
        all_keys = set(self.data_store.keys()) | set(other_node.data_store.keys())
        synced_keys = []
        
        for key in all_keys:
            my_data = self.data_store.get(key)
            other_data = other_node.data_store.get(key)
            
            if my_data is None and other_data is not None:
                # I'm missing this key
                self.data_store[key] = other_data.copy()
                synced_keys.append(f"+{key}")
                
            elif my_data is not None and other_data is None:
                # Other node is missing this key
                other_node.data_store[key] = my_data.copy()
                synced_keys.append(f"+{key}")
                
            elif my_data and other_data and my_data['timestamp'] != other_data['timestamp']:
                # Conflict - use newer timestamp
                if my_data['timestamp'] > other_data['timestamp']:
                    other_node.data_store[key] = my_data.copy()
                    synced_keys.append(f"~{key}")
                else:
                    self.data_store[key] = other_data.copy()
                    synced_keys.append(f"~{key}")
        
        # Rebuild Merkle trees after repair
        self._rebuild_merkle_tree()
        other_node._rebuild_merkle_tree()
        
        print(f"✓ Repair completed. Synced keys: {synced_keys}")


class CassandraCluster:
    """Simulates a Cassandra cluster with multiple nodes"""
    
    def __init__(self, cluster_name: str):
        self.cluster_name = cluster_name
        self.nodes = {}
        self.replication_factor = 3
    
    def add_node(self, node_id: str, datacenter: str = "DC1") -> CassandraNode:
        """Add a new node to the cluster"""
        node = CassandraNode(node_id, datacenter)
        self.nodes[node_id] = node
        print(f"Added node {node_id} to {datacenter}")
        return node
    
    def get_replica_nodes(self, key: str) -> List[CassandraNode]:
        """Get replica nodes for a given key (simplified)"""
        node_list = list(self.nodes.values())
        # Simplified: just return first N nodes
        return node_list[:min(self.replication_factor, len(node_list))]
    
    def write(self, key: str, value: str):
        """Write data to replica nodes"""
        replica_nodes = self.get_replica_nodes(key)
        timestamp = asyncio.get_event_loop().time()
        
        print(f"\nWriting {key}={value} to {len(replica_nodes)} replicas...")
        for node in replica_nodes:
            node.write_data(key, value, timestamp)
    
    async def anti_entropy_repair(self):
        """Perform anti-entropy repair across all nodes"""
        print(f"\n=== ANTI-ENTROPY REPAIR FOR {self.cluster_name} ===")
        
        node_list = list(self.nodes.values())
        repair_tasks = []
        
        # Compare all node pairs
        for i in range(len(node_list)):
            for j in range(i + 1, len(node_list)):
                task = node_list[i].sync_with_replica(node_list[j])
                repair_tasks.append(task)
        
        # Run all repairs concurrently
        await asyncio.gather(*repair_tasks)
        
        print(f"\n--- Repair Summary ---")
        for node in node_list:
            summary = node.get_data_summary()
            print(f"{node.node_id}: {summary['data_count']} keys, "
                  f"{node.repair_count} repairs, root: {summary['merkle_root'][:16]}...")
    
    def simulate_network_partition(self, node_ids: List[str]):
        """Simulate network partition by creating inconsistent data"""
        print(f"\n--- Simulating Network Partition ---")
        print(f"Nodes {node_ids} will have inconsistent data...")
        
        # Write different values to different partitions
        for i, node_id in enumerate(node_ids):
            if node_id in self.nodes:
                node = self.nodes[node_id]
                # Create partition-specific data
                node.write_data(f"partition_key_{i}", f"partition_value_{i}")
                node.write_data("shared_key", f"partition_{i}_value")


async def demonstrate_cassandra_sync():
    """Demonstrate Cassandra-style synchronization"""
    print("=== CASSANDRA DISTRIBUTED SYNC DEMONSTRATION ===\n")
    
    # Create cluster
    cluster = CassandraCluster("test-cluster")
    
    # Add nodes
    node1 = cluster.add_node("node1", "DC1")
    node2 = cluster.add_node("node2", "DC1") 
    node3 = cluster.add_node("node3", "DC2")
    node4 = cluster.add_node("node4", "DC2")
    
    # Write some initial data
    print("\n--- Initial Data Writes ---")
    cluster.write("user:1001", "alice@example.com")
    cluster.write("user:1002", "bob@example.com")
    cluster.write("user:1003", "charlie@example.com")
    
    # Perform initial sync
    await cluster.anti_entropy_repair()
    
    # Simulate network partition
    cluster.simulate_network_partition(["node3", "node4"])
    
    # Additional writes during partition
    print("\n--- Writes During Partition ---")
    node1.write_data("user:1004", "david@example.com")
    node3.write_data("user:1005", "eve@example.com")
    node4.write_data("user:1001", "alice_updated@example.com")  # Conflict
    
    # Repair after partition heals
    print("\n--- Partition Healed - Running Repair ---")
    await cluster.anti_entropy_repair()


async def demonstrate_performance_benefits():
    """Demonstrate performance benefits of Merkle tree synchronization"""
    print("\n=== PERFORMANCE BENEFITS DEMONSTRATION ===\n")
    
    cluster = CassandraCluster("perf-test")
    node1 = cluster.add_node("node1")
    node2 = cluster.add_node("node2")
    
    # Create large dataset
    print("Creating large dataset...")
    import time
    start_time = time.time()
    
    for i in range(1000):
        key = f"record:{i:04d}"
        value = f"data_value_{i}"
        node1.write_data(key, value)
        node2.write_data(key, value)
    
    setup_time = time.time() - start_time
    print(f"Created 1000 records in {setup_time:.2f} seconds")
    
    # Modify small portion of data on one node
    print("\nModifying 1% of data on node2...")
    for i in range(0, 1000, 100):  # Every 100th record
        key = f"record:{i:04d}"
        value = f"modified_value_{i}"
        node2.write_data(key, value)
    
    # Time the synchronization
    print("\nPerforming Merkle-based synchronization...")
    start_time = time.time()
    await node1.sync_with_replica(node2)
    sync_time = time.time() - start_time
    
    print(f"Synchronization completed in {sync_time:.4f} seconds")
    print(f"Traditional full comparison would require checking all 1000 records")
    print(f"Merkle tree sync detected differences efficiently")


if __name__ == "__main__":
    asyncio.run(demonstrate_cassandra_sync())
    asyncio.run(demonstrate_performance_benefits())