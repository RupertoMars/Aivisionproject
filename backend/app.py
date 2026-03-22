from flask import Flask, jsonify, request
from flask_cors import CORS
import json
import os
from dotenv import load_dotenv

# Load environment variables before importing services that depend on them
load_dotenv()

from vision_service import analyze_shelf
from email_service import notify_phantom_stock, notify_restock_allocated, notify_audit_started

app = Flask(__name__, static_folder='static')
CORS(app)

# Mapping shop IDs to their respective shelf images
SHOP_IMAGE_MAPPING = {
    'SHOP_01': 'test_shelf.jpg',
    'SHOP_02': 'shop2.jpg',
    'SHOP_03': 'shop3.jpg'
}

@app.route('/api/audit', methods=['POST'])
def run_regional_audit():
    data = request.json
    selected_region = data.get('region', 'Chennai South')
    selected_product = data.get('product', 'Dove Soap')

    # 1. Notify Audit Started
    notify_audit_started(selected_region, selected_product)

    # 2. Read Mock Tally
    base_dir = os.path.dirname(os.path.abspath(__file__))
    tally_path = os.path.join(base_dir, 'data', 'mock_tally.json')
    with open(tally_path, 'r') as f:
        all_shops = json.load(f)
    
    # 3. Filter by Region and Product
    regional_shops = [s for s in all_shops if s['region'] == selected_region and s['product'] == selected_product]
    
    results = []
    
    for shop in regional_shops:
        shop_id = shop['shop_id']
        # Get the specific image for this shop, fallback to test_shelf.jpg
        image_name = SHOP_IMAGE_MAPPING.get(shop_id, 'test_shelf.jpg')
        
        # Verify image exists, if not use test_shelf
        upload_dir = os.path.join(base_dir, 'static', 'uploads')
        if not os.path.exists(os.path.join(upload_dir, image_name)):
            print(f"WARNING: {image_name} not found for {shop_id}, using default.")
            image_name = 'test_shelf.jpg'

        # 4. Analyze the specific image for this shop
        print(f"DEBUG: Analyzing {image_name} for {shop['shop_name']}...")
        vision_count, proof_url = analyze_shelf(image_name)

        billing_count = shop['billing_count']
        discrepancy = abs(vision_count - billing_count)
        
        status = "Enough Stock"
        action_message = "No Action Required"
        shop_email = shop.get('email', 'sr26012005@gmail.com')
        
        # PHANTOM STOCK: If vision and billing differ significantly
        if discrepancy > 5:
            status = "Phantom Stock"
            action_message = "Product count diff, check the store"
            notify_phantom_stock(shop['shop_name'], shop_email)
        
        # NEED STOCK: If stock is below threshold
        elif vision_count <= shop['min_threshold']:
            status = "Need Stock"
            action_message = f"Restock is booked with the value: {shop['default_restock_qty']}"
            notify_restock_allocated(shop['shop_name'], shop_email, shop['product'], shop['default_restock_qty'])
        
        results.append({
            "shop_name": shop['shop_name'],
            "region": shop['region'],
            "product": shop['product'],
            "billing_count": billing_count,
            "vision_count": int(vision_count),
            "status": status,
            "action": action_message,
            "proof_url": f"http://localhost:5000/{proof_url}"
        })

    return jsonify(results)

if __name__ == '__main__':
    app.run(debug=True, port=5000)