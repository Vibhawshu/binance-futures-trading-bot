"""Lightweight web UI for trading bot."""

from flask import Flask, render_template_string, request, jsonify
from flask_cors import CORS
from bot.orders import OrderManager
from bot.logging_config import app_logger
import threading
import time

app = Flask(__name__)
CORS(app)

order_manager = None

# HTML Template
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Trading Bot Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; padding: 20px; }
        .container { max-width: 1200px; margin: 0 auto; }
        .header { background: white; border-radius: 10px; padding: 20px; margin-bottom: 20px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        h1 { color: #667eea; margin-bottom: 10px; }
        .price { font-size: 24px; color: #764ba2; font-weight: bold; }
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(350px, 1fr)); gap: 20px; margin-bottom: 20px; }
        .card { background: white; border-radius: 10px; padding: 20px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .card h3 { color: #667eea; margin-bottom: 15px; border-bottom: 2px solid #667eea; padding-bottom: 10px; }
        input, select { width: 100%; padding: 10px; margin: 8px 0; border: 1px solid #ddd; border-radius: 5px; font-size: 14px; }
        button { background: #667eea; color: white; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer; font-size: 16px; width: 100%; margin-top: 10px; }
        button:hover { background: #764ba2; }
        .status { margin-top: 10px; padding: 10px; border-radius: 5px; display: none; }
        .success { background: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
        .error { background: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }
        table { width: 100%; border-collapse: collapse; }
        th, td { padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }
        th { background: #f8f9fa; color: #667eea; }
        .refresh-btn { background: #28a745; margin-bottom: 10px; }
        .refresh-btn:hover { background: #218838; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 Advanced Trading Bot Dashboard</h1>
            <div id="priceDisplay" class="price">Loading price...</div>
        </div>
        
        <div class="grid">
            <div class="card">
                <h3>📈 Quick Order</h3>
                <select id="symbol">
                    <option value="BTCUSDT">BTCUSDT</option>
                    <option value="ETHUSDT">ETHUSDT</option>
                    <option value="BNBUSDT">BNBUSDT</option>
                    <option value="SOLUSDT">SOLUSDT</option>
                </select>
                <select id="side">
                    <option value="BUY">BUY</option>
                    <option value="SELL">SELL</option>
                </select>
                <select id="orderType">
                    <option value="MARKET">MARKET</option>
                    <option value="LIMIT">LIMIT</option>
                    <option value="STOP_MARKET">STOP MARKET</option>
                </select>
                <input type="number" id="quantity" placeholder="Quantity (min 0.001)" step="0.001">
                <input type="number" id="price" placeholder="Price (for LIMIT orders)" step="1">
                <input type="number" id="stopPrice" placeholder="Stop Price (for STOP orders)" step="1">
                <button onclick="placeOrder()">Place Order</button>
                <div id="orderStatus" class="status"></div>
            </div>
            
            <div class="card">
                <h3>🔄 OCO Order</h3>
                <select id="ocoSymbol">
                    <option value="BTCUSDT">BTCUSDT</option>
                    <option value="ETHUSDT">ETHUSDT</option>
                </select>
                <select id="ocoSide">
                    <option value="BUY">BUY</option>
                    <option value="SELL">SELL</option>
                </select>
                <input type="number" id="ocoQuantity" placeholder="Quantity" step="0.001">
                <input type="number" id="ocoLimitPrice" placeholder="Limit Price">
                <input type="number" id="ocoStopPrice" placeholder="Stop Price">
                <button onclick="placeOCO()">Place OCO Order</button>
                <div id="ocoStatus" class="status"></div>
            </div>
            
            <div class="card">
                <h3>💰 Balance</h3>
                <button class="refresh-btn" onclick="getBalance()">Refresh Balance</button>
                <div id="balanceDisplay">
                    <p style="color: #999; text-align: center;">Click refresh to load balance</p>
                </div>
            </div>
        </div>
        
        <div class="card">
            <h3>📋 Open Orders</h3>
            <button class="refresh-btn" onclick="getOpenOrders()">Refresh Orders</button>
            <div id="ordersDisplay">
                <p style="color: #999; text-align: center;">No orders loaded</p>
            </div>
        </div>
    </div>
    
    <script>
        let currentSymbol = 'BTCUSDT';
        
        function updatePrice() {
            const symbol = document.getElementById('symbol').value;
            fetch(`/api/price/${symbol}`)
                .then(res => res.json())
                .then(data => {
                    document.getElementById('priceDisplay').innerHTML = `${symbol} Price: $${data.price.toFixed(2)}`;
                    currentSymbol = symbol;
                })
                .catch(err => console.error('Price update failed:', err));
        }
        
        function placeOrder() {
            const data = {
                symbol: document.getElementById('symbol').value,
                side: document.getElementById('side').value,
                orderType: document.getElementById('orderType').value,
                quantity: parseFloat(document.getElementById('quantity').value),
                price: parseFloat(document.getElementById('price').value) || null,
                stopPrice: parseFloat(document.getElementById('stopPrice').value) || null
            };
            
            fetch('/api/order', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            })
            .then(res => res.json())
            .then(data => {
                const statusDiv = document.getElementById('orderStatus');
                if (data.success) {
                    statusDiv.className = 'status success';
                    statusDiv.style.display = 'block';
                    statusDiv.innerHTML = `✅ Order placed! ID: ${data.orderId}`;
                } else {
                    statusDiv.className = 'status error';
                    statusDiv.style.display = 'block';
                    statusDiv.innerHTML = `❌ Failed: ${data.error}`;
                }
                setTimeout(() => statusDiv.style.display = 'none', 3000);
                getOpenOrders();
                getBalance();
            });
        }
        
        function placeOCO() {
            const data = {
                symbol: document.getElementById('ocoSymbol').value,
                side: document.getElementById('ocoSide').value,
                quantity: parseFloat(document.getElementById('ocoQuantity').value),
                price: parseFloat(document.getElementById('ocoLimitPrice').value),
                stopPrice: parseFloat(document.getElementById('ocoStopPrice').value)
            };
            
            fetch('/api/oco', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            })
            .then(res => res.json())
            .then(data => {
                const statusDiv = document.getElementById('ocoStatus');
                if (data.success) {
                    statusDiv.className = 'status success';
                    statusDiv.style.display = 'block';
                    statusDiv.innerHTML = `✅ OCO order placed!`;
                } else {
                    statusDiv.className = 'status error';
                    statusDiv.style.display = 'block';
                    statusDiv.innerHTML = `❌ Failed: ${data.error}`;
                }
                setTimeout(() => statusDiv.style.display = 'none', 3000);
                getOpenOrders();
            });
        }
        
        function getBalance() {
            fetch('/api/balance')
                .then(res => res.json())
                .then(data => {
                    if (data.balances) {
                        let html = '<table>';
                        for (const [asset, balance] of Object.entries(data.balances)) {
                            if (parseFloat(balance) > 0) {
                                html += `<tr><td><strong>${asset}</strong></td><td>$${parseFloat(balance).toFixed(2)}</td></tr>`;
                            }
                        }
                        html += '</table>';
                        document.getElementById('balanceDisplay').innerHTML = html;
                    }
                });
        }
        
        function getOpenOrders() {
            const symbol = document.getElementById('symbol').value;
            fetch(`/api/orders/${symbol}`)
                .then(res => res.json())
                .then(data => {
                    if (data.orders && data.orders.length > 0) {
                        let html = '<table><tr><th>Order ID</th><th>Side</th><th>Type</th><th>Quantity</th><th>Price</th><th>Status</th></tr>';
                        data.orders.forEach(order => {
                            html += `<tr>
                                <td>${order.orderId}</td>
                                <td>${order.side}</td>
                                <td>${order.type}</td>
                                <td>${order.origQty}</td>
                                <td>${order.price || 'MARKET'}</td>
                                <td>${order.status}</td>
                            </tr>`;
                        });
                        html += '</table>';
                        document.getElementById('ordersDisplay').innerHTML = html;
                    } else {
                        document.getElementById('ordersDisplay').innerHTML = '<p style="color: #999; text-align: center;">No open orders</p>';
                    }
                });
        }
        
        setInterval(updatePrice, 5000);
        updatePrice();
        getBalance();
        getOpenOrders();
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/price/<symbol>')
def get_price(symbol):
    try:
        price = order_manager.client.get_current_price(symbol)
        return jsonify({'price': price})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/order', methods=['POST'])
def place_order():
    try:
        data = request.json
        symbol = data['symbol']
        side = data['side']
        order_type = data['orderType']
        quantity = data['quantity']
        
        if order_type == 'MARKET':
            result = order_manager.place_market_order(symbol, side, quantity)
        elif order_type == 'LIMIT':
            result = order_manager.place_limit_order(symbol, side, quantity, data['price'])
        elif order_type == 'STOP_MARKET':
            result = order_manager.place_stop_market_order(symbol, side, quantity, data['stopPrice'])
        else:
            return jsonify({'success': False, 'error': 'Invalid order type'})
        
        return jsonify({'success': True, 'orderId': result.get('orderId')})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/oco', methods=['POST'])
def place_oco():
    try:
        data = request.json
        result = order_manager.place_oco_order(
            data['symbol'], data['side'], data['quantity'],
            data['price'], data['stopPrice']
        )
        return jsonify({'success': True, 'orderId': result.get('orderListId')})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/balance')
def get_balance():
    try:
        balances = order_manager.client.get_account_balance()
        balance_dict = {}
        for bal in balances:
            balance_dict[bal['asset']] = bal.get('walletBalance', '0')
        return jsonify({'balances': balance_dict})
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/api/orders/<symbol>')
def get_orders(symbol):
    try:
        orders = order_manager.get_open_orders(symbol)
        return jsonify({'orders': orders})
    except Exception as e:
        return jsonify({'error': str(e)})

def run_web_ui():
    global order_manager
    order_manager = OrderManager()
    app.run(host='0.0.0.0', port=5000, debug=True)

if __name__ == '__main__':
    run_web_ui()