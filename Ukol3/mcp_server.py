# MCP server s nástroji pro agenta.
# Agent (main.py) si ho spustí sám, ručně se nespouští.

import psycopg
from fastmcp import FastMCP

mcp = FastMCP("eshop")

# Databáze e-shopu z kurzu (03_N8N/databases), běží v Dockeru
DATABAZE = "host=localhost port=5433 dbname=ecommerce user=postgres password=Heslo_1234"


@mcp.tool
def vypis_produkty() -> list:
    """Vrátí všechny produkty z databáze: název, značku, cenu v USD, počet kusů skladem a hodnocení."""
    spojeni = psycopg.connect(DATABAZE)
    radky = spojeni.execute(
        "SELECT name, brand, price::float, stock_quantity, rating::float FROM products"
    ).fetchall()
    spojeni.close()

    produkty = []
    for radek in radky:
        produkty.append(
            {
                "nazev": radek[0],
                "znacka": radek[1],
                "cena": radek[2],
                "skladem": radek[3],
                "hodnoceni": radek[4],
            }
        )
    return produkty


@mcp.tool
def vypis_objednavky() -> list:
    """Vrátí všechny objednávky z databáze: číslo, datum, stav, celkovou cenu v USD a město doručení."""
    spojeni = psycopg.connect(DATABAZE)
    radky = spojeni.execute(
        "SELECT order_number, order_date::date::text, status, total_amount::float, shipping_city FROM orders"
    ).fetchall()
    spojeni.close()

    objednavky = []
    for radek in radky:
        objednavky.append(
            {
                "cislo": radek[0],
                "datum": radek[1],
                "stav": radek[2],
                "cena": radek[3],
                "mesto": radek[4],
            }
        )
    return objednavky


@mcp.tool
def kalkulacka(a: float, b: float, operace: str) -> str:
    """Spočítá příklad se dvěma čísly. Operace: plus, minus, krat, deleno."""
    if operace == "plus":
        return str(a + b)
    elif operace == "minus":
        return str(a - b)
    elif operace == "krat":
        return str(a * b)
    elif operace == "deleno":
        if b == 0:
            return "Nulou nelze dělit"
        return str(a / b)
    else:
        return "Neznámá operace"


if __name__ == "__main__":
    mcp.run(show_banner=False)
