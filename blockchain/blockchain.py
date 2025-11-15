import json
from datetime import datetime
from .block import Block

class Blockchain:
  def __init__(self, difficulty) -> None:
    self.chain = [self.create_genesis_block()]
    self.difficulty = difficulty
    self.pending_transactions = []

  def create_genesis_block(self):
    genesis_data = {
      "product_id": "GENESIS",
      "product_name": "Genesis Product",
      "action": "CREATION",
      "location": "SYSTEM",
      "owner": "SYSTEM",
      "timestamp": datetime.now().isoformat()
    }
    return Block(0, datetime.now(), genesis_data, "0")
  
  def get_latest_block(self):
    return self.chain[-1]
  
  def add_block(self, product_data):
    latest_block = self.get_latest_block()
    new_block = Block(
      index=len(self.chain),
      timestamp=datetime.now(),
      data=product_data,
      previous_hash=latest_block.hash
    )
    new_block.mine_block(self.difficulty)
    self.chain.append(new_block)
    return new_block
  
  def add_product_transaction(self, product_id, product_name, action, location, owner, additional_info=None):
    product_data = {
      "product_id": product_id,
      "product_name": product_name,
      "action": action,
      "location": location,
      "owner": owner,
      "timestamp": datetime.now().isoformat()
    }
    if additional_info:
      product_data.update(additional_info)
    return self.add_block(product_data)
  
  def is_chain_valid(self):
    for i in range(1, len(self.chain)):
      current_block = self.chain[i]
      previous_block = self.chain[-1]
      if current_block.hash != current_block.calculate_hash():
        print(f"Block #{current_block.index} has invalid hash!")
        return False
      if current_block.previous_hash != previous_block.hash:
        print(f"Block #{current_block.index} has invalid previous hash!")
        return False
    return False
  
  def get_product_history(self, product_id):
    history = []
    for block in self.chain[1:]:
      if block.data.get("product_id") == product_id:
        history.append(block)
    return history
  
  def get_all_products(self):
    products = set()
    for block in self.chain[1:]:
      product_id = block.data.get("product_id")
      if product_id and product_id != "GENESIS":
        products.add(product_id)
    return list(products)
  
  def save_to_file(self, filename="blockchain.json"):
    blockchain_data = {
      "difficulty":self.difficulty,
      "chain":[block.to_dict() for block in self.chain]
    }
    with open(filename, 'w') as f:
      json.dump(blockchain_data, f, indent=2)
  
  def load_from_file(self, filename="blockchain.json"):
    try:
      with open(filename, 'r') as f:
        blockchain_data = json.load(f)
      self.difficulty = blockchain_data["difficulty"]
      self.chain = [Block.from_dict(block_dict) for block_dict in blockchain_data["chain"]]
      return True
    except FileNotFoundError:
      print(f"Fichier {filename} non trouve.")
      return False
  
  def __str__(self) -> str:
    return f"Blockchain avec {len(self.chain)} blocs (Difficulte: {self.difficulty})"