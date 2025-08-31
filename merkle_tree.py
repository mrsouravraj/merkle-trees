from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Callable, Iterable, List, Optional, Sequence, Tuple


HashFn = Callable[[bytes], bytes]


def sha256(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


def double_sha256(data: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()


def sha1(data: bytes) -> bytes:
    return hashlib.sha1(data).digest()


@dataclass(frozen=True)
class MerkleProofItem:
    sibling: bytes
    direction: str  # 'left' or 'right'


class MerkleTree:
    def __init__(
        self,
        leaves: Sequence[bytes],
        hash_function: HashFn = sha256,
        duplicate_odd: bool = True,
        prehashed: bool = False,
    ) -> None:
        if not isinstance(leaves, Sequence):
            raise TypeError("leaves must be a sequence of bytes")
        if len(leaves) == 0:
            raise ValueError("MerkleTree requires at least one leaf")

        self.hash_function: HashFn = hash_function
        self.duplicate_odd: bool = duplicate_odd

        self.leaves: List[bytes] = [
            leaf if prehashed else self.hash_function(leaf) for leaf in leaves
        ]

        self.levels: List[List[bytes]] = []
        self._build()

    @classmethod
    def from_bytes(
        cls,
        leaves: Iterable[bytes],
        hash_function: HashFn = sha256,
        duplicate_odd: bool = True,
        prehashed: bool = False,
    ) -> "MerkleTree":
        leaf_list = list(leaves)
        return cls(
            leaf_list,
            hash_function=hash_function,
            duplicate_odd=duplicate_odd,
            prehashed=prehashed,
        )

    def _build(self) -> None:
        current_level: List[bytes] = list(self.leaves)
        self.levels = [current_level]
        while len(current_level) > 1:
            next_level: List[bytes] = []
            num_nodes = len(current_level)
            i = 0
            while i < num_nodes:
                left = current_level[i]
                if i + 1 < num_nodes:
                    right = current_level[i + 1]
                else:
                    right = left if self.duplicate_odd else b""

                if right:
                    parent = self.hash_function(left + right)
                else:
                    parent = left  # if not duplicating, carry up the odd node
                next_level.append(parent)
                i += 2
            self.levels.append(next_level)
            current_level = next_level

    @property
    def root(self) -> bytes:
        return self.levels[-1][0]

    def root_hex(self) -> str:
        return self.root.hex()

    def get_proof(self, index: int) -> List[MerkleProofItem]:
        if index < 0 or index >= len(self.leaves):
            raise IndexError("leaf index out of range")

        proof: List[MerkleProofItem] = []
        idx = index
        for level in self.levels[:-1]:
            is_last = idx == len(level) - 1
            is_odd = len(level) % 2 == 1
            is_right = idx % 2 == 1

            if is_right:
                sibling_index = idx - 1
                sibling = level[sibling_index]
                proof.append(MerkleProofItem(sibling=sibling, direction="left"))
            else:
                sibling_index = idx + 1
                if sibling_index < len(level):
                    sibling = level[sibling_index]
                    proof.append(MerkleProofItem(sibling=sibling, direction="right"))
                else:
                    if self.duplicate_odd and is_odd and is_last:
                        sibling = level[idx]
                        proof.append(
                            MerkleProofItem(sibling=sibling, direction="right")
                        )
                    else:
                        # no sibling carried up (non duplicating)
                        pass

            idx = idx // 2

        return proof

    @staticmethod
    def verify_proof(
        leaf: bytes,
        proof: Sequence[MerkleProofItem],
        expected_root: bytes,
        hash_function: HashFn = sha256,
        prehashed: bool = False,
    ) -> bool:
        current = leaf if prehashed else hash_function(leaf)
        for item in proof:
            if item.direction == "left":
                current = hash_function(item.sibling + current)
            elif item.direction == "right":
                current = hash_function(current + item.sibling)
            else:
                raise ValueError("Invalid direction in proof; must be 'left' or 'right'")
        return current == expected_root

    def levels_hex(self) -> List[List[str]]:
        return [[node.hex() for node in level] for level in self.levels]


