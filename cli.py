"""CLI entry point with enhanced features."""

import typer
from typing import Optional
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from bot.orders import OrderManager
from bot.logging_config import app_logger
from bot.validators import *

app = typer.Typer(help="Binance Futures Trading Bot CLI")
console = Console()


@app.command()
def interactive():
    """Launch interactive menu mode."""
    console.print("[cyan]Launching interactive trading bot...[/cyan]")
    from interactive_cli import InteractiveTradingBot
    bot = InteractiveTradingBot()
    bot.run()


@app.command()
def web():
    """Launch web UI dashboard."""
    console.print("[cyan]Starting web UI...[/cyan]")
    console.print("[green]Web UI running at: http://localhost:5000[/green]")
    from web_ui import run_web_ui
    run_web_ui()


@app.command()
def place_order(
    symbol: str = typer.Option(..., help="Trading pair symbol"),
    side: str = typer.Option(..., help="BUY or SELL"),
    type: str = typer.Option(..., help="Order type"),
    quantity: float = typer.Option(..., help="Order quantity"),
    price: Optional[float] = typer.Option(None, help="Price for LIMIT orders"),
    stop_price: Optional[float] = typer.Option(None, help="Stop price"),
    limit_price: Optional[float] = typer.Option(None, help="Limit price for STOP_LIMIT")
):
    """Place trading orders."""
    try:
        console.print(Panel.fit("🚀 Binance Futures Trading Bot", style="bold blue"))
        
        order_manager = OrderManager()
        
        if type.upper() == "MARKET":
            response = order_manager.place_market_order(symbol, side, quantity)
        elif type.upper() == "LIMIT":
            response = order_manager.place_limit_order(symbol, side, quantity, price)
        elif type.upper() == "STOP_MARKET":
            response = order_manager.place_stop_market_order(symbol, side, quantity, stop_price)
        elif type.upper() == "STOP_LIMIT":
            response = order_manager.place_stop_limit_order(symbol, side, quantity, stop_price, limit_price)
        elif type.upper() == "OCO":
            response = order_manager.place_oco_order(symbol, side, quantity, price, stop_price)
        else:
            console.print("[red]Unsupported order type[/red]")
            return
        
        console.print(f"[green]✅ Order placed! ID: {response.get('orderId')}[/green]")
        
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


@app.command()
def test_connection():
    """Test connection to Binance."""
    console.print("[yellow]Testing connection...[/yellow]")
    try:
        import requests
        response = requests.get("https://testnet.binancefuture.com/fapi/v1/time")
        if response.status_code == 200:
            console.print("[green]✓ Connection successful![/green]")
        else:
            console.print(f"[red]✗ Failed: {response.status_code}[/red]")
    except Exception as e:
        console.print(f"[red]✗ Error: {e}[/red]")


if __name__ == "__main__":
    app()