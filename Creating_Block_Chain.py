import hashlib
import json
import time


class BlockHeader:
    def __init__(self, version, previous_hash="0", merkle_root="dummy_merkle_root", difficulty=4):
        self.version = version
        self.previous_hash = previous_hash
        self.merkle_root = merkle_root
        self.timestamp = int(time.time())
        self.difficulty = difficulty


class Block:
    def __init__(self, data, blockheader: BlockHeader):
        self.data = data
        self.blockheader = blockheader
        self.nonce = 0
        self.hash = ""
        self.mine(self.blockheader.difficulty)

    def compute_hash(self):
        hash_string = (
            str(self.data)
            + str(self.blockheader.previous_hash)
            + str(self.blockheader.merkle_root)
            + str(self.blockheader.timestamp)
            + str(self.blockheader.version)
            + str(self.nonce)
        )
        return hashlib.sha256(hash_string.encode()).hexdigest()

    def mine(self, difficulty):
        while True:
            self.hash = self.compute_hash()
            if self.hash.startswith("0" * difficulty):
                break
            self.nonce += 1
            print(f"Mining... Nonce: {self.nonce}, Hash: {self.hash}", end="\r")
        print("\nBlock mined!")

    def serialize(self):
        block_dict = {
            "data": self.data,
            "blockheader": self.blockheader.__dict__,
            "nonce": self.nonce,
            "hash": self.hash,
        }
        return json.dumps(block_dict, indent=2)


class Blockchain:
    def __init__(self, difficulty=4):
        self.chain = []
        self.difficulty = difficulty
        self.create_genesis_block()

    def create_genesis_block(self):
        header = BlockHeader(version=1, previous_hash="0" * 64, difficulty=self.difficulty)
        genesis_block = Block("Genesis Block", header)
        self.chain.append(genesis_block)

    def add_block(self, data):
        prev_hash = self.chain[-1].hash
        header = BlockHeader(version=1, previous_hash=prev_hash, difficulty=self.difficulty)
        new_block = Block(data, header)
        self.chain.append(new_block)

    def serialize_chain(self):
        return [json.loads(block.serialize()) for block in self.chain]

    # 🔑 Authentication function
    def is_valid_chain(self):
        for i in range(1, len(self.chain)):
            curr = self.chain[i]
            prev = self.chain[i - 1]

            # 1. Check hash correctness
            if curr.hash != curr.compute_hash():
                print(f" Block {i} has invalid hash!")
                return False

            # 2. Check previous hash link
            if curr.blockheader.previous_hash != prev.hash:
                print(f" Block {i} has invalid previous hash!")
                return False

            # 3. Check proof-of-work
            if not curr.hash.startswith("0" * self.difficulty):
                print(f" Block {i} does not satisfy difficulty!")
                return False

        print(" Blockchain is valid!")
        return True



my_chain = Blockchain(difficulty=4)

my_chain.add_block("Block 1 Data")
my_chain.add_block("Block 2 Data")


print(json.dumps(my_chain.serialize_chain(), indent=2))


my_chain.is_valid_chain()

# Tamper with data (to test validation)
my_chain.chain[2].data = "Block 1 Data"
print("\nAfter tampering:")
my_chain.is_valid_chain()
