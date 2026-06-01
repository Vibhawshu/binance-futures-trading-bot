"""Interactive CLI menu for trading bot."""

import questionary
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from colorama import init, Fore, Style
import time

from bot.orders import OrderManager
from bot.logging_config import app_logger

init(autoreset=True)
console = Console()


class InteractiveTradingBot:
    def __init__(self):
        self.order_manager = None
        self.current_symbol = "BTCUSDT"
        
    def initialize(self):
        """Initialize the bot."""
        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
            progress.add_task(description="Initializing...", total=None)
            try:
                self.order_manager = OrderManager()
                console.print("[green]✅ Bot initialized successfully![/green]")
                return True
            except Exception as e:
                console.print(f"[red]❌ Initialization failed: {e}[/red]")
                return False
    
    def get_current_price(self):
        """Get current price for selected symbol."""
        try:
            price = self.order_manager.client.get_current_price(self.current_symbol)
            return price
        except:
            return None
    
    def show_main_menu(self):
        """Display main menu."""
        while True:
            console.clear()
            console.print(Panel.fit("🤖 ADVANCED TRADING BOT", style="bold cyan"))
            
            current_price = self.get_current_price()
            if current_price:
                console.print(f"[yellow]📊 {self.current_symbol} Price: ${current_price:,.2f}[/yellow]")
            
            console.print("\n[bold cyan]Main Menu:[/bold cyan]")
            
            choice = questionary.select(
                "What would you like to do?",
                choices=[
                    "📈 Place Order",
                    "📊 Advanced Order Types",
                    "📋 View Open Orders",
                    "❌ Cancel Order",
                    "💰 Check Balance",
                    "⚙️ Change Symbol",
                    "📜 View Order History",
                    "🚪 Exit"
                ],
                style=questionary.Style([
                    ('selected', 'fg:cyan bold'),
                    ('pointer', 'fg:cyan bold'),
                    ('highlighted', 'fg:cyan'),
                ])
            ).ask()
            
            if choice == "📈 Place Order":
                self.place_order_menu()
            elif choice == "📊 Advanced Order Types":
                self.advanced_orders_menu()
            elif choice == "📋 View Open Orders":
                self.view_open_orders()
            elif choice == "❌ Cancel Order":
                self.cancel_order_menu()
            elif choice == "💰 Check Balance":
                self.check_balance()
            elif choice == "⚙️ Change Symbol":
                self.change_symbol()
            elif choice == "📜 View Order History":
                self.view_order_history()
            elif choice == "🚪 Exit":
                console.print("[yellow]Goodbye![/yellow]")
                break
    
    def place_order_menu(self):
        """Simple order placement menu."""
        console.clear()
        console.print("[bold]📈 Place Order[/bold]\n")
        
        # Get order details
        side = questionary.select("Side:", choices=["BUY", "SELL"]).ask()
        order_type = questionary.select("Order Type:", choices=["MARKET", "LIMIT", "STOP_MARKET"]).ask()
        quantity = questionary.text("Quantity (min 0.001):", validate=lambda x: float(x) >= 0.001).ask()
        
        price = None
        stop_price = None
        
        if order_type == "LIMIT":
            price = questionary.text("Price:", validate=lambda x: float(x) > 0).ask()
        elif order_type == "STOP_MARKET":
            stop_price = questionary.text("Stop Price:", validate=lambda x: float(x) > 0).ask()
        
        # Confirm order
        console.print("\n[yellow]Order Summary:[/yellow]")
        console.print(f"  Symbol: {self.current_symbol}")
        console.print(f"  Side: {side}")
        console.print(f"  Type: {order_type}")
        console.print(f"  Quantity: {quantity}")
        if price:
            console.print(f"  Price: {price}")
        if stop_price:
            console.print(f"  Stop Price: {stop_price}")
        
        confirm = questionary.confirm("Place this order?").ask()
        
        if confirm:
            try:
                if order_type == "MARKET":
                    result = self.order_manager.place_market_order(self.current_symbol, side, float(quantity))
                elif order_type == "LIMIT":
                    result = self.order_manager.place_limit_order(self.current_symbol, side, float(quantity), float(price))
                elif order_type == "STOP_MARKET":
                    result = self.order_manager.place_stop_market_order(self.current_symbol, side, float(quantity), float(stop_price))
                
                console.print(f"[green]✅ Order placed! Order ID: {result.get('orderId')}[/green]")
                time.sleep(2)
            except Exception as e:
                console.print(f"[red]❌ Order failed: {e}[/red]")
                time.sleep(2)
    
    def advanced_orders_menu(self):
        """Advanced order types menu."""
        console.clear()
        console.print("[bold]📊 Advanced Order Types[/bold]\n")
        
        choice = questionary.select(
            "Select advanced order type:",
            choices=[
                "🛑 STOP-LIMIT Order",
                "🔄 OCO (One-Cancels-Other)",
                "⏰ TWAP Order",
                "📊 Grid Trading",
                "🔙 Back to Main Menu"
            ]
        ).ask()
        
        if choice == "🛑 STOP-LIMIT Order":
            self.stop_limit_order()
        elif choice == "🔄 OCO (One-Cancels-Other)":
            self.oco_order()
        elif choice == "⏰ TWAP Order":
            self.twap_order()
        elif choice == "📊 Grid Trading":
            self.grid_order()
    
    def stop_limit_order(self):
        """Place STOP-LIMIT order."""
        console.clear()
        console.print("[bold]🛑 STOP-LIMIT Order[/bold]\n")
        
        side = questionary.select("Side:", choices=["BUY", "SELL"]).ask()
        quantity = questionary.text("Quantity:", validate=lambda x: float(x) >= 0.001).ask()
        stop_price = questionary.text("Stop Price (trigger):", validate=lambda x: float(x) > 0).ask()
        limit_price = questionary.text("Limit Price:", validate=lambda x: float(x) > 0).ask()
        
        confirm = questionary.confirm("Place STOP-LIMIT order?").ask()
        
        if confirm:
            try:
                result = self.order_manager.place_stop_limit_order(
                    self.current_symbol, side, float(quantity), 
                    float(stop_price), float(limit_price)
                )
                console.print(f"[green]✅ STOP-LIMIT order placed! ID: {result.get('orderId')}[/green]")
                time.sleep(2)
            except Exception as e:
                console.print(f"[red]❌ Failed: {e}[/red]")
                time.sleep(2)
    
    def oco_order(self):
        """Place OCO order."""
        console.clear()
        console.print("[bold]🔄 OCO (One-Cancels-Other) Order[/bold]\n")
        
        side = questionary.select("Side:", choices=["BUY", "SELL"]).ask()
        quantity = questionary.text("Quantity:", validate=lambda x: float(x) >= 0.001).ask()
        
        current_price = self.get_current_price()
        console.print(f"[dim]Current price: ${current_price:,.2f}[/dim]")
        
        if side == "BUY":
            price = questionary.text(f"Limit price (below ${current_price:,.0f}):", validate=lambda x: float(x) < current_price).ask()
            stop_price = questionary.text(f"Stop price (above {price}):", validate=lambda x: float(x) > float(price)).ask()
        else:
            price = questionary.text(f"Limit price (above ${current_price:,.0f}):", validate=lambda x: float(x) > current_price).ask()
            stop_price = questionary.text(f"Stop price (below {price}):", validate=lambda x: float(x) < float(price)).ask()
        
        confirm = questionary.confirm("Place OCO order?").ask()
        
        if confirm:
            try:
                result = self.order_manager.place_oco_order(
                    self.current_symbol, side, float(quantity), 
                    float(price), float(stop_price)
                )
                console.print(f"[green]✅ OCO order placed![/green]")
                time.sleep(2)
            except Exception as e:
                console.print(f"[red]❌ Failed: {e}[/red]")
                time.sleep(2)
    
    def twap_order(self):
        """Place TWAP order."""
        console.clear()
        console.print("[bold]⏰ TWAP (Time-Weighted Average Price) Order[/bold]\n")
        
        side = questionary.select("Side:", choices=["BUY", "SELL"]).ask()
        total_quantity = questionary.text("Total quantity to trade:", validate=lambda x: float(x) >= 0.001).ask()
        duration = questionary.text("Duration (minutes):", validate=lambda x: int(x) > 0).ask()
        intervals = questionary.text("Number of intervals (1-100):", validate=lambda x: 1 <= int(x) <= 100).ask()
        
        confirm = questionary.confirm(f"Execute TWAP: {total_quantity} {side} over {duration} minutes in {intervals} parts?").ask()
        
        if confirm:
            try:
                result = self.order_manager.place_twap_order(
                    self.current_symbol, side, float(total_quantity),
                    int(duration), int(intervals)
                )
                console.print(f"[green]✅ {result['message']}[/green]")
                time.sleep(2)
            except Exception as e:
                console.print(f"[red]❌ Failed: {e}[/red]")
                time.sleep(2)
    
    def grid_order(self):
        """Place Grid trading order."""
        console.clear()
        console.print("[bold]📊 Grid Trading Order[/bold]\n")
        
        current_price = self.get_current_price()
        console.print(f"[dim]Current price: ${current_price:,.2f}[/dim]")
        
        grid_levels = questionary.text("Number of grid levels (2-50):", validate=lambda x: 2 <= int(x) <= 50).ask()
        price_min = questionary.text(f"Minimum price (below ${current_price:,.0f}):", validate=lambda x: float(x) < current_price).ask()
        price_max = questionary.text(f"Maximum price (above ${current_price:,.0f}):", validate=lambda x: float(x) > current_price).ask()
        quantity_per_level = questionary.text("Quantity per grid level:", validate=lambda x: float(x) >= 0.001).ask()
        
        confirm = questionary.confirm(f"Create grid with {grid_levels} levels from ${price_min} to ${price_max}?").ask()
        
        if confirm:
            try:
                result = self.order_manager.place_grid_order(
                    self.current_symbol, int(grid_levels), float(price_min),
                    float(price_max), float(quantity_per_level)
                )
                console.print(f"[green]✅ {result['message']}[/green]")
                time.sleep(2)
            except Exception as e:
                console.print(f"[red]❌ Failed: {e}[/red]")
                time.sleep(2)
    
    def view_open_orders(self):
        """View open orders."""
        console.clear()
        console.print("[bold]📋 Open Orders[/bold]\n")
        
        try:
            orders = self.order_manager.get_open_orders(self.current_symbol)
            
            if not orders:
                console.print("[yellow]No open orders[/yellow]")
            else:
                table = Table(title=f"Open Orders - {self.current_symbol}")
                table.add_column("Order ID", style="cyan")
                table.add_column("Side", style="yellow")
                table.add_column("Type", style="green")
                table.add_column("Quantity", style="white")
                table.add_column("Price", style="white")
                table.add_column("Status", style="magenta")
                
                for order in orders:
                    table.add_row(
                        str(order.get('orderId', '')),
                        order.get('side', ''),
                        order.get('type', ''),
                        order.get('origQty', ''),
                        str(order.get('price', 'MARKET')),
                        order.get('status', '')
                    )
                
                console.print(table)
            
            questionary.text("Press Enter to continue...").ask()
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")
            time.sleep(2)
    
    def cancel_order_menu(self):
        """Cancel an order."""
        console.clear()
        console.print("[bold]❌ Cancel Order[/bold]\n")
        
        try:
            orders = self.order_manager.get_open_orders(self.current_symbol)
            
            if not orders:
                console.print("[yellow]No open orders to cancel[/yellow]")
                time.sleep(2)
                return
            
            choices = [f"ID: {o['orderId']} | {o['side']} {o['type']} {o['origQty']} @ {o.get('price', 'MARKET')}" for o in orders]
            choices.append("🔙 Back")
            
            selected = questionary.select("Select order to cancel:", choices=choices).ask()
            
            if selected != "🔙 Back":
                order_id = int(selected.split("|")[0].split(":")[1].strip())
                confirm = questionary.confirm(f"Cancel order {order_id}?").ask()
                
                if confirm:
                    result = self.order_manager.cancel_order(self.current_symbol, order_id)
                    console.print(f"[green]✅ Order {order_id} cancelled![/green]")
                    time.sleep(2)
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")
            time.sleep(2)
    
    def check_balance(self):
        """Check account balance."""
        console.clear()
        console.print("[bold]💰 Account Balance[/bold]\n")
        
        try:
            balances = self.order_manager.client.get_account_balance()
            
            table = Table(title="Balances")
            table.add_column("Asset", style="cyan")
            table.add_column("Balance", style="green")
            table.add_column("Available", style="yellow")
            table.add_column("Wallet Balance", style="white")
            
            for bal in balances:
                if float(bal.get('balance', 0)) > 0 or float(bal.get('availableBalance', 0)) > 0:
                    table.add_row(
                        bal.get('asset', ''),
                        bal.get('balance', '0'),
                        bal.get('availableBalance', '0'),
                        bal.get('walletBalance', '0')
                    )
            
            console.print(table)
            questionary.text("Press Enter to continue...").ask()
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")
            time.sleep(2)
    
    def change_symbol(self):
        """Change trading symbol."""
        symbols = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "ADAUSDT", "DOGEUSDT"]
        self.current_symbol = questionary.select("Select trading pair:", choices=symbols).ask()
        console.print(f"[green]✅ Symbol changed to {self.current_symbol}[/green]")
        time.sleep(1)
    
    def view_order_history(self):
        """View order history."""
        console.clear()
        console.print("[bold]📜 Order History[/bold]\n")
        console.print("[yellow]This feature requires additional API calls[/yellow]")
        console.print("[dim]Check trading_bot.log for detailed history[/dim]")
        questionary.text("Press Enter to continue...").ask()
    
    def run(self):
        """Run the interactive bot."""
        if self.initialize():
            self.show_main_menu()


if __name__ == "__main__":
    bot = InteractiveTradingBot()
    bot.run()
    