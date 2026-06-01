"""Binance Futures API client with advanced order types."""

import hashlib
import hmac
import time
import json
from typing import Dict, Any, Optional, List
from urllib.parse import urlencode

import requests
from dotenv import load_dotenv
import os

from bot.logging_config import app_logger
from bot.validators import validate_symbol, validate_quantity

load_dotenv()


class BinanceFuturesClient:
    """Binance Futures Testnet API client with advanced features."""
    
    def __init__(self):
        self.base_url = "https://testnet.binancefuture.com"
        self.api_key = os.getenv("BINANCE_TESTNET_API_KEY")
        self.api_secret = os.getenv("BINANCE_TESTNET_API_SECRET")
        
        if not self.api_key or not self.api_secret:
            raise ValueError("API credentials not found")
        
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/json"
        })
        
        app_logger.info("Binance Futures client initialized")
    
    def _generate_signature(self, params: Dict[str, Any]) -> str:
        """Generate HMAC SHA256 signature."""
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        return signature
    
    def _make_request(self, method: str, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Make authenticated request."""
        url = f"{self.base_url}{endpoint}"
        params = params or {}
        params["timestamp"] = int(time.time() * 1000)
        params["signature"] = self._generate_signature(params)
        
        app_logger.debug(f"API Request: {method} {endpoint}")
        
        try:
            if method.upper() == "POST":
                response = self.session.post(url, params=params)
            elif method.upper() == "DELETE":
                response = self.session.delete(url, params=params)
            else:
                response = self.session.get(url, params=params)
            
            response.raise_for_status()
            result = response.json()
            
            if "code" in result and result["code"] != 0:
                raise Exception(f"API Error: {result.get('msg')}")
            
            return result
            
        except Exception as e:
            app_logger.error(f"Request failed: {str(e)}")
            raise
    
    def place_market_order(self, symbol: str, side: str, quantity: float) -> Dict[str, Any]:
        """Place MARKET order."""
        params = {
            "symbol": symbol.upper(),
            "side": side.upper(),
            "type": "MARKET",
            "quantity": quantity
        }
        return self._make_request("POST", "/fapi/v1/order", params)
    
    def place_limit_order(self, symbol: str, side: str, quantity: float, price: float) -> Dict[str, Any]:
        """Place LIMIT order."""
        params = {
            "symbol": symbol.upper(),
            "side": side.upper(),
            "type": "LIMIT",
            "quantity": quantity,
            "price": price,
            "timeInForce": "GTC"
        }
        return self._make_request("POST", "/fapi/v1/order", params)
    
    def place_stop_market_order(self, symbol: str, side: str, quantity: float, stop_price: float) -> Dict[str, Any]:
        """Place STOP_MARKET order."""
        params = {
            "symbol": symbol.upper(),
            "side": side.upper(),
            "type": "STOP_MARKET",
            "quantity": quantity,
            "stopPrice": stop_price
        }
        return self._make_request("POST", "/fapi/v1/order", params)
    
    def place_stop_limit_order(self, symbol: str, side: str, quantity: float, stop_price: float, limit_price: float) -> Dict[str, Any]:
        """Place STOP_LIMIT order."""
        params = {
            "symbol": symbol.upper(),
            "side": side.upper(),
            "type": "STOP",
            "quantity": quantity,
            "stopPrice": stop_price,
            "price": limit_price,
            "timeInForce": "GTC"
        }
        return self._make_request("POST", "/fapi/v1/order", params)
    
    def place_oco_order(self, symbol: str, side: str, quantity: float, price: float, stop_price: float) -> Dict[str, Any]:
        """Place OCO (One-Cancels-Other) order."""
        params = {
            "symbol": symbol.upper(),
            "side": side.upper(),
            "quantity": quantity,
            "price": price,
            "stopPrice": stop_price,
            "stopLimitPrice": stop_price,
            "stopLimitTimeInForce": "GTC"
        }
        return self._make_request("POST", "/fapi/v1/orderList/oco", params)
    
    def get_current_price(self, symbol: str) -> float:
        """Get current market price."""
        response = self.session.get(f"{self.base_url}/fapi/v1/ticker/price", params={"symbol": symbol.upper()})
        return float(response.json()["price"])
    
    def get_account_balance(self) -> Dict[str, Any]:
        """Get account balance."""
        return self._make_request("GET", "/fapi/v2/balance", {})