
import hashlib
import json
from datetime import datetime

class Block:
  def __init__(self, index, timestamp, data, previous_hash, nonce=0) -> None:
    self.index = index
    self.timestamp = timestamp
    self.data = data
    self.previous_hash = previous_hash
    self.nonce = nonce
    self.hash = self.calculate_hash()

  def calculate_hash(self):
    block_string = json.dumps({
      "index":self.index,
      "timestamp":self.timestamp.isoformat(),
      "data":self.data,
      "previous_hash":self.previous_hash,
      "nonce":self.nonce
    }, sort_keys=True)
    return hashlib.sha256(block_string.encode()).hexdigest()
  
  def mine_block(self, difficulty):
    target = "0" + difficulty
    while self.hash[:difficulty] != target:
      self.nonce += 1
      self.hash = self.calculate_hash()

  def to_dict(self):
    return {
      "index":self.index,
      "timestamp":self.timestamp.isoformat(),
      "data":self.data,
      "previous_hash":self.previous_hash,
      "nonce":self.nonce,
      "hash":self.hash
    }
  
  @classmethod
  def from_dict(cls, block_dict):
    timestamp = datetime.fromisoformat(block_dict["timestamp"])
    block = cls(
      block_dict["index"],
      timestamp,
      block_dict["data"],
      block_dict["previous_hash"],
      block_dict["nonce"]
    )
    block.hash = block_dict["hash"]
    return block
  
  def __str__(self) -> str:
    return f"Block ${self.index} [Hash : {self.hash[:10]}...]"
