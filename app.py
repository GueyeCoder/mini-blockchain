
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
import json
from datetime import datetime
from blockchain.blockchain import Blockchain
from blockchain.product import ProductTracker

app = Flask(__name__)
app.secret_key = 'blockchain_traceability_secret_key'

blockchain = Blockchain(difficulty=2)
tracker = ProductTracker(blockchain)

def load_blockchain():
  if not blockchain.load_from_file():
    print("initialisation d'une nouvelle blockchain...")
    save_blockchain()

def save_blockchain():
  blockchain.save_to_file()

load_blockchain()

@app.route('/')
def index():
  stats = {
    'total_blocks': len(blockchain.chain),
    'total_products': len(blockchain.get_all_products()),
    'blockchain_valid': blockchain.is_chain_valid(),
    'difficulty': blockchain.difficulty
  }
  return render_template('index.html', stats=stats)

@app.route('/produtct')
def products_list():
  products = []
  for product_id in blockchain.get_all_products():
    history = blockchain.get_product_history(product_id)
    if history:
      product_data = {
        'id': product_id,
        'name': history[0].data['product_name'],
        'owner': history[-1].data['owner'],
        'current_location': history[-1].data['location'],
        'event_count': len(history),
        "last_action": history[-1].data['action'],
        'last_timestamp': history[-1].timestamp
      }
      products.append(product_data)
  return render_template('products.html', products=products)

@app.route('/products/<product_id>')
def product_detail(product_id):
  trace = tracker.get_product_trace(product_id)
  if not trace:
    flash('Produit non trouve', 'error')
    return redirect(url_for('products_list'))
  is_authentic, auth_message = tracker.verify_product_authenticity(product_id)
  return render_template('product_detail.html', product=trace, is_authentic=is_authentic, auth_message=auth_message)

@app.route('/create-product', methods=['GET', 'POST'])
def create_product():
  if request.method == 'POST':
    try:
      product_id = request.form['product_id']
      product_name = request.form['product_name']
      initial_location = request.form['intial_location']
      initial_owner = request.form['initial_owner']

      additional_info = {}
      for key in request.form:
        if key.startswith('additional_') and request.form[key]:
          field_name = key.replace('additional_', '')
          additional_info[field_name] = request.form[key]
      block = tracker.create_product(
        product_id,
        product_name,
        initial_location,
        initial_owner,
        **additional_info
      )
      save_blockchain()
      flash(f"Produit {product_name} cree avec succes!", "success")
      return redirect(url_for('product_detail', product_id=product_id))
    except Exception as e:
      flash(f"Erreur lors de la creation: {str(e)}", "error")
  return render_template('create_product.html')

@app.route('/transfer-product', methods=['GET', 'POST'])
def transfer_product():
  products = blockchain.get_all_products()
  if request.method == 'POST':
    try:
      product_id = request.form['product_id']
      new_location = request.form['new_location']
      new_owner = request.form['new_owner']
      additional_info = {}
      for key in request.form:
        if key.startswith('additional_') and request.form[key]:
          field_name = key.replace('additional_', '')
          additional_info[field_name] = request.form[key]
      block = tracker.transfer_product(
        product_id,
        new_location,
        new_owner,
        **additional_info
      )
      save_blockchain()
      flash(f"Produit transfere avec succes!", "succes")
      return redirect(url_for('product_detail', product_id=product_id))
    except Exception as e:
      flash(f"Erreur lors du transfert: {str(e)}", "error")

  return render_template('transfer_product.html', products=products)

@app.route('/quality-check', methods=['GET', 'POST'])
def quality_check():
  products = blockchain.get_all_products()
  if request.method == 'POST':
    try:
      product_id = request.form['product_id']
      check_type = request.form['check_type']
      result = request.form['result']
      inspector = request.form['inspector']

      additional_info = {}
      for key in request.form:
        if key.startswith('additional_') and request.form[key]:
          field_name = key.replace('additional_', '')
          additional_info[field_name] = request.form[key]
      block = tracker.quality_check(
        product_id,
        check_type,
        result,
        inspector,
        **additional_info
      )
      save_blockchain()
      flash('Controle qualite enregistre avec succes!', 'success')
      return redirect(url_for('product_detail', product_id=product_id))
    except Exception as e:
      flash(f"Erreur lors du controle qualite: {str(e)}", "error")
  return render_template('quality_check.html', products=products)

@app.route('/verify')
def verify_authenticity():
  product_id = request.args.get('product_id', '')
  result = None
  if product_id:
    is_valid, message = tracker.verify_product_authenticity(product_id)
    result = {
      'product_id': product_id,
      'is_valid': is_valid,
      'message': message
    }
  return render_template('verify.html', result=result)

@app.route('/api/blockchain')
def api_blockchain():
  chain_data = [block.to_dict() for block in blockchain.chain]
  return jsonify({
    'chain': chain_data,
    'length': len(chain_data),
    'valid': blockchain.is_chain_valid()
  })

@app.route('/api/products')
def api_products():
  products = []
  for product_id in blockchain.get_all_products():
    history = blockchain.get_product_history(product_id)
    if history:
      products.append(
        {
        'id': product_id,
        'name': history[0].data['product_name'],
        'current_owner': history[-1].data['owner'],
        'current_location': history[-1].data['location'],
        'event_count': len(history)
        }
      )
  return jsonify(products)

@app.route('/api/products/<product_id>')
def api_product_detail(product_id):
  trace = tracker.get_product_trace(product_id)
  if not trace:
    return jsonify({'error': 'Produit non trouve'}), 404
  is_authentic, auth_message = tracker.verify_product_authenticity(product_id)
  trace['authentic'] = {
    'is_authentic': is_authentic,
    'message': auth_message
  }
  return jsonify(trace)

@app.route('/api/verify/<product_id>')
def api_verify(product_id):
  is_valid, message = tracker.verify_product_authenticity(product_id)
  return jsonify({
    'product_id':product_id,
    'is_valid': is_valid,
    'message': message
  })


if __name__ == '__main__':
  app.run(debug=True, host='0.0.0.0', port=5000)

