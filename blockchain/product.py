
class ProductTracker:
  def __init__(self, blockchain) -> None:
    self.blockchain = blockchain
  
  def create_product(self, product_id, product_name, initial_location, initial_owner, **kwargs):
    additional_info = kwargs.copy()
    return self.blockchain.add_product_transaction(
      product_id=product_id,
      product_name=product_name,
      action="CREATION",
      location=initial_location,
      owner=initial_owner,
      additional_info=additional_info
    )
  
  def transfer_product(self, product_id, new_location, new_owner, **kwargs):
    history = self.blockchain.get_product_history(product_id)
    if not history:
      raise ValueError(f"Produit {product_id} non trouve")
    current_data = history[-1].data
    product_name = current_data["product_name"]

    additional_info = kwargs.copy()
    return self.blockchain.add_product_transaction(
      product_id=product_id,
      product_name=product_name,
      action="TRANSFER",
      location=new_location,
      owner=new_owner,
      additional_info=additional_info
    )
  
  def quality_check(self, product_id, check_type, result, inspector, **kwargs):
    history = self.blockchain.get_product_history(product_id)
    if not history:
      raise ValueError(f"Produit {product_id} non trouve")
    current_data = history[-1].data
    product_name = current_data["product_name"]
    current_location = current_data["location"]
    current_owner = current_data["owner"]

    additional_info = {
      "check_type": check_type,
      "result": result,
      "inspector": inspector
    }
    additional_info.update(kwargs)
    return self.blockchain.add_product_transaction(
      product_id=product_id,
      product_name=product_name,
      action="QUALITY_CHECK",
      location=current_location,
      owner=current_owner,
      additional_info=additional_info
    )
  
  def get_product_trace(self, product_id):
    history = self.blockchain.get_product_history(product_id)
    if not history:
      return None
    trace = {
      "product_id": product_id,
      "product_name": history[0].data["product_name"],
      "history": []
    }
    for block in history:
      trace["history"].append({
        "timestamp": block.timestamp.isoformat(),
        "action": block.data["action"],
        "location": block.data["owner"],
        "owner": block.data["owner"],
        "block_hash": block.hash[:10] + "...",
        "additional_info": {k: v for k, v in block.data.items() if k not in ["product_id", "product_name", "action", "location", "owner", "timestamp"]}
      })
    return trace
  
  def verify_product_authenticity(self, product_id):
    if not self.blockchain.is_chain_valid():
      return False, "La blockchain est corrompue"
    history = self.blockchain.get_product_history(product_id)
    if not history:
      return False, "Produit non trouve dans la blockchain"
    return True, "Produit authentique et tracable"