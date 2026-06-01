"""Input validation functions."""

from typing import Union, List
from datetime import datetime, timedelta


def validate_symbol(symbol: str) -> bool:
    """Validate trading symbol."""
    if not symbol or not isinstance(symbol, str):
        raise ValueError("Symbol must be a non-empty string")
    
    symbol = symbol.upper()
    if not symbol.endswith("USDT"):
        raise ValueError("Symbol must end with USDT (e.g., BTCUSDT)")
    
    return True


def validate_quantity(quantity: Union[float, int]) -> bool:
    """Validate order quantity."""
    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValueError(f"Quantity must be a number, got: {quantity}")
    
    if quantity <= 0:
        raise ValueError(f"Quantity must be greater than 0, got: {quantity}")
    
    if quantity < 0.001:
        raise ValueError(f"Quantity too small. Minimum recommended: 0.001, got: {quantity}")
    
    return True


def validate_price(price: Union[float, int]) -> bool:
    """Validate order price."""
    try:
        price = float(price)
    except (TypeError, ValueError):
        raise ValueError(f"Price must be a number, got: {price}")
    
    if price <= 0:
        raise ValueError(f"Price must be greater than 0, got: {price}")
    
    return True


def validate_side(side: str) -> str:
    """Validate and normalize order side."""
    side = side.upper()
    if side not in ["BUY", "SELL"]:
        raise ValueError(f"Side must be BUY or SELL, got: {side}")
    
    return side


def validate_order_type(order_type: str) -> str:
    """Validate order type."""
    order_type = order_type.upper()
    valid_types = ["MARKET", "LIMIT", "STOP_MARKET", "STOP_LIMIT", "OCO", "TWAP", "GRID"]
    
    if order_type not in valid_types:
        raise ValueError(f"Order type must be one of {valid_types}")
    
    return order_type


def validate_stop_price(stop_price: Union[float, int]) -> bool:
    """Validate stop price."""
    try:
        stop_price = float(stop_price)
    except (TypeError, ValueError):
        raise ValueError(f"Stop price must be a number, got: {stop_price}")
    
    if stop_price <= 0:
        raise ValueError(f"Stop price must be greater than 0, got: {stop_price}")
    
    return True


def validate_stop_limit_params(stop_price: float, limit_price: float, side: str, current_price: float) -> bool:
    """Validate stop-limit order parameters."""
    if side == "BUY":
        if stop_price <= limit_price:
            raise ValueError("For BUY orders, stop price must be greater than limit price")
        if stop_price <= current_price:
            raise ValueError(f"Stop price ({stop_price}) must be above current price ({current_price}) for BUY orders")
    else:  # SELL
        if stop_price >= limit_price:
            raise ValueError("For SELL orders, stop price must be less than limit price")
        if stop_price >= current_price:
            raise ValueError(f"Stop price ({stop_price}) must be below current price ({current_price}) for SELL orders")
    
    return True


def validate_oco_params(price: float, stop_price: float, side: str, current_price: float) -> bool:
    """Validate OCO order parameters."""
    if side == "BUY":
        if price >= current_price:
            raise ValueError(f"Limit price ({price}) must be below current price ({current_price}) for BUY OCO")
        if stop_price <= price:
            raise ValueError(f"Stop price ({stop_price}) must be above limit price ({price}) for BUY OCO")
    else:  # SELL
        if price <= current_price:
            raise ValueError(f"Limit price ({price}) must be above current price ({current_price}) for SELL OCO")
        if stop_price >= price:
            raise ValueError(f"Stop price ({stop_price}) must be below limit price ({price}) for SELL OCO")
    
    return True


def validate_twap_params(total_quantity: float, duration_minutes: int, num_intervals: int) -> bool:
    """Validate TWAP order parameters."""
    if total_quantity <= 0:
        raise ValueError(f"Total quantity must be positive, got: {total_quantity}")
    
    if duration_minutes <= 0:
        raise ValueError(f"Duration must be positive, got: {duration_minutes} minutes")
    
    if num_intervals <= 0 or num_intervals > 100:
        raise ValueError(f"Number of intervals must be between 1 and 100, got: {num_intervals}")
    
    quantity_per_order = total_quantity / num_intervals
    if quantity_per_order < 0.001:
        raise ValueError(f"Quantity per order ({quantity_per_order:.6f}) is too small. Minimum: 0.001")
    
    return True


def validate_grid_params(grid_levels: int, price_min: float, price_max: float, quantity_per_level: float) -> bool:
    """Validate grid trading parameters."""
    if grid_levels < 2 or grid_levels > 50:
        raise ValueError(f"Grid levels must be between 2 and 50, got: {grid_levels}")
    
    if price_min <= 0 or price_max <= 0:
        raise ValueError("Price boundaries must be positive")
    
    if price_min >= price_max:
        raise ValueError(f"Min price ({price_min}) must be less than max price ({price_max})")
    
    if quantity_per_level <= 0:
        raise ValueError(f"Quantity per level must be positive, got: {quantity_per_level}")
    
    if quantity_per_level < 0.001:
        raise ValueError(f"Quantity per level ({quantity_per_level}) too small. Minimum: 0.001")
    
    return True