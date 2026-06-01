"""Advanced order placement logic."""

from typing import Dict, Any, List, Optional
import time
import threading
from datetime import datetime, timedelta

from bot.client import BinanceFuturesClient
from bot.logging_config import app_logger
from bot.validators import *


class OrderManager:
    """Manages advanced order types."""
    
    def __init__(self):
        self.client = BinanceFuturesClient()
        self.active_twap_orders = {}
        self.active_grid_orders = {}
        app_logger.info("Advanced Order Manager initialized")
    
    def place_market_order(self, symbol: str, side: str, quantity: float) -> Dict[str, Any]:
        """Place MARKET order."""
        return self.client.place_market_order(symbol, side, quantity)
    
    def place_limit_order(self, symbol: str, side: str, quantity: float, price: float) -> Dict[str, Any]:
        """Place LIMIT order."""
        return self.client.place_limit_order(symbol, side, quantity, price)
    
    def place_stop_market_order(self, symbol: str, side: str, quantity: float, stop_price: float) -> Dict[str, Any]:
        """Place STOP_MARKET order."""
        return self.client.place_stop_market_order(symbol, side, quantity, stop_price)
    
    def place_stop_limit_order(self, symbol: str, side: str, quantity: float, stop_price: float, limit_price: float) -> Dict[str, Any]:
        """Place STOP_LIMIT order."""
        current_price = self.client.get_current_price(symbol)
        validate_stop_limit_params(stop_price, limit_price, side, current_price)
        return self.client.place_stop_limit_order(symbol, side, quantity, stop_price, limit_price)
    
    def place_oco_order(self, symbol: str, side: str, quantity: float, price: float, stop_price: float) -> Dict[str, Any]:
        """Place OCO (One-Cancels-Other) order."""
        current_price = self.client.get_current_price(symbol)
        validate_oco_params(price, stop_price, side, current_price)
        return self.client.place_oco_order(symbol, side, quantity, price, stop_price)
    
    def place_twap_order(self, symbol: str, side: str, total_quantity: float, duration_minutes: int, num_intervals: int) -> Dict[str, Any]:
        """Place TWAP (Time-Weighted Average Price) order."""
        validate_twap_params(total_quantity, duration_minutes, num_intervals)
        
        quantity_per_order = total_quantity / num_intervals
        interval_seconds = (duration_minutes * 60) / num_intervals
        
        order_id = f"twap_{symbol}_{int(time.time())}"
        
        def execute_twap():
            for i in range(num_intervals):
                try:
                    current_price = self.client.get_current_price(symbol)
                    order = self.client.place_market_order(symbol, side, quantity_per_order)
                    app_logger.info(f"TWAP Order {i+1}/{num_intervals}: {order}")
                    time.sleep(interval_seconds)
                except Exception as e:
                    app_logger.error(f"TWAP order failed: {e}")
                    break
        
        thread = threading.Thread(target=execute_twap)
        thread.daemon = True
        thread.start()
        
        self.active_twap_orders[order_id] = {"thread": thread, "symbol": symbol, "side": side}
        
        return {"orderId": order_id, "status": "ACTIVE", "message": f"TWAP order started: {num_intervals} orders over {duration_minutes} minutes"}
    
    def place_grid_order(self, symbol: str, grid_levels: int, price_min: float, price_max: float, quantity_per_level: float) -> Dict[str, Any]:
        """Place GRID trading orders."""
        validate_grid_params(grid_levels, price_min, price_max, quantity_per_level)
        
        price_step = (price_max - price_min) / (grid_levels - 1)
        orders = []
        
        for i in range(grid_levels):
            price = price_min + (i * price_step)
            if i < grid_levels // 2:
                # Buy orders for lower half
                order = self.client.place_limit_order(symbol, "BUY", quantity_per_level, price)
            else:
                # Sell orders for upper half
                order = self.client.place_limit_order(symbol, "SELL", quantity_per_level, price)
            orders.append(order)
            time.sleep(0.5)  # Rate limit
        
        grid_id = f"grid_{symbol}_{int(time.time())}"
        self.active_grid_orders[grid_id] = {"orders": orders, "symbol": symbol}
        
        return {"orderId": grid_id, "status": "ACTIVE", "message": f"Grid with {grid_levels} levels placed", "orders": len(orders)}
    
    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """Cancel an order."""
        params = {"symbol": symbol.upper(), "orderId": order_id}
        return self.client._make_request("DELETE", "/fapi/v1/order", params)
    
    def get_open_orders(self, symbol: str = None) -> List[Dict[str, Any]]:
        """Get open orders."""
        params = {}
        if symbol:
            params["symbol"] = symbol.upper()
        return self.client._make_request("GET", "/fapi/v1/openOrders", params)