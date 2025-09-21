import hashlib
from datetime import datetime
import json


class Block:
    def __init__(self, index, timestamp, action, data, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.action = action
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        record = f"{self.index}{self.timestamp}{self.action}{self.data}{self.previous_hash}"
        return hashlib.sha256(record.encode()).hexdigest()

    def to_dict(self):
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "action": self.action,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "hash": self.hash
        }


class Blockchain:
    def __init__(self):
        self.chain = []
        self.create_genesis_block()

    def create_genesis_block(self):
        """Creates the first block in the chain"""
        genesis_block = Block(
            0,
            str(datetime.now()),   # ✅ fixed
            "GENESIS",
            "Start of Chain",
            "0"
        )
        self.chain.append(genesis_block)

    def add_block(self, action, data):
        """Add a new block with an action + data payload"""
        previous_block = self.chain[-1]
        new_block = Block(
            index=len(self.chain),
            timestamp=str(datetime.now()),
            action=action,
            data=data,
            previous_hash=previous_block.hash
        )
        self.chain.append(new_block)

    def to_list(self):
        """Return the blockchain as a list of dictionaries"""
        return [block.to_dict() for block in self.chain]

    def is_chain_valid(self):
        """Verify that the blockchain is consistent and unaltered"""
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            prev = self.chain[i - 1]

            if current.hash != current.calculate_hash():
                return False
            if current.previous_hash != prev.hash:
                return False
        return True


# ✅ Global blockchain instance
blockchain = Blockchain()


def get_blockchain_data():
    """Helper to get the blockchain logs in list form"""
    return blockchain.to_list()
