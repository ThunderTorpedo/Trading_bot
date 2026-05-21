import argparse
import os
import sys

from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt, Confirm
from rich import box

load_dotenv()

from bot.client import BinanceClient
from bot.orders import place_market, place_limit, place_stop_limit
from bot.validators import ValidationError

console = Console()


def get_client():
    key = os.getenv("BINANCE_API_KEY", "").strip()
    secret = os.getenv("BINANCE_API_SECRET", "").strip()
    if not key or not secret:
        console.print("[red]error: BINANCE_API_KEY and BINANCE_API_SECRET not set in .env[/red]")
        sys.exit(1)
    return BinanceClient(key, secret)


def print_order_summary(data):
    t = Table(show_header=False, box=box.SIMPLE_HEAVY)
    t.add_column("k", style="cyan")
    t.add_column("v")
    t.add_row("Symbol", data.get("symbol", "-"))
    t.add_row("Side", data.get("side", "-"))
    t.add_row("Type", data.get("type", data.get("order_type", "-")))
    t.add_row("Quantity", str(data.get("orig_qty", "-")))
    t.add_row("Status", str(data.get("status", "-")))
    t.add_row("Executed", str(data.get("executed_qty", "-")))
    t.add_row("Avg Price", str(data.get("avg_price", "-")))
    if data.get("price") and data["price"] != "0":
        t.add_row("Limit Price", str(data["price"]))
    if data.get("stop_price") and data["stop_price"] != "0":
        t.add_row("Stop Price", str(data["stop_price"]))
    t.add_row("Order ID", str(data.get("order_id", "-")))
    console.print(t)


def run_interactive(client):
    console.print("\n[bold cyan]Binance Futures Bot[/bold cyan] — interactive mode\n")

    while True:
        console.print("[1] Market order")
        console.print("[2] Limit order")
        console.print("[3] Stop-Limit order")
        console.print("[4] Exit\n")

        choice = Prompt.ask("pick one", choices=["1", "2", "3", "4"])
        if choice == "4":
            break

        symbol = Prompt.ask("Symbol", default="BTCUSDT").upper()
        side = Prompt.ask("Side", choices=["BUY", "SELL"]).upper()
        qty = Prompt.ask("Quantity")

        price = stop_price = None
        if choice in ("2", "3"):
            price = Prompt.ask("Limit price")
        if choice == "3":
            stop_price = Prompt.ask("Stop trigger price")

        console.print()
        if not Confirm.ask("Place this order?"):
            console.print("cancelled\n")
            continue

        with console.status("sending..."):
            if choice == "1":
                result = place_market(client, symbol, side, qty)
            elif choice == "2":
                result = place_limit(client, symbol, side, qty, price)
            else:
                result = place_stop_limit(client, symbol, side, qty, price, stop_price)

        if result["success"]:
            console.print("[green]order placed[/green]")
            print_order_summary(result)
        else:
            console.print(f"[red]failed:[/red] {result['error']}")
        console.print()


def run_direct(args, client):
    order_type = args.type.upper()

    with console.status("sending..."):
        if order_type == "MARKET":
            result = place_market(client, args.symbol, args.side, str(args.quantity))
        elif order_type == "LIMIT":
            if not args.price:
                console.print("[red]--price required for LIMIT[/red]")
                sys.exit(1)
            result = place_limit(client, args.symbol, args.side, str(args.quantity), str(args.price))
        elif order_type == "STOP":
            if not args.price or not args.stop_price:
                console.print("[red]--price and --stop-price required for STOP[/red]")
                sys.exit(1)
            result = place_stop_limit(client, args.symbol, args.side, str(args.quantity), str(args.price), str(args.stop_price))
        else:
            console.print(f"[red]unknown type: {order_type}[/red]")
            sys.exit(1)

    if result["success"]:
        console.print("[green]order placed successfully[/green]")
        print_order_summary(result)
    else:
        console.print(f"[red]order failed:[/red] {result['error']}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="place orders on Binance Futures (demo/testnet)",
        epilog="""
examples:
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
  python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.1 --price 3200
  python cli.py -i
        """
    )
    parser.add_argument("-i", "--interactive", action="store_true")
    parser.add_argument("--symbol", type=str)
    parser.add_argument("--side", type=str, help="BUY or SELL")
    parser.add_argument("--type", type=str, help="MARKET | LIMIT | STOP")
    parser.add_argument("--quantity", type=float)
    parser.add_argument("--price", type=float)
    parser.add_argument("--stop-price", dest="stop_price", type=float)
    parser.add_argument("--tif", type=str, default="GTC")

    args = parser.parse_args()
    client = get_client()

    if args.interactive:
        run_interactive(client)
        return

    missing = [f for f, v in [("--symbol", args.symbol), ("--side", args.side),
                               ("--type", args.type), ("--quantity", args.quantity)] if v is None]
    if missing:
        console.print(f"[red]missing: {', '.join(missing)}[/red]  (use -i for interactive mode)")
        sys.exit(1)

    run_direct(args, client)


if __name__ == "__main__":
    main()
