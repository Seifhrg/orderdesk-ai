"""First integration test: read customers and their latest order from Odoo.

Run from the project root:
    uv run python scripts/odoo_hello.py

Uses Odoo 19's JSON-2 API: POST /json/2/<model>/<method>
with a bearer API key and named arguments in a JSON body.
"""

import os
import sys

import httpx
from dotenv import find_dotenv, load_dotenv

ENV_FILE = find_dotenv(usecwd=True)  # looks for .env in the folder you run from, then its parents
if not ENV_FILE:
    sys.exit("No .env file found. Run from the project root, and check the file isn't named .env.txt")
load_dotenv(ENV_FILE)
print(f"Using settings from {ENV_FILE}")

ODOO_URL = os.getenv("ODOO_URL", "http://localhost:8069")
ODOO_DB = os.getenv("ODOO_DB", "atlas")
ODOO_API_KEY = os.getenv("ODOO_API_KEY")

if not ODOO_API_KEY:
    sys.exit(f"ODOO_API_KEY is empty in {ENV_FILE}. Check it's set once, with no empty duplicate line later in the file")

client = httpx.Client(
    base_url=ODOO_URL,
    headers={
        "Authorization": f"bearer {ODOO_API_KEY}",
        "X-Odoo-Database": ODOO_DB,
        "Content-Type": "application/json; charset=utf-8",
        "User-Agent": "orderdesk-ai/0.1",
    },
    timeout=10.0,
)


def call(model: str, method: str, **kwargs):
    """Call any Odoo model method. kwargs become the JSON body (named args only)."""
    try:
        response = client.post(f"/json/2/{model}/{method}", json=kwargs)
    except httpx.ConnectError:
        sys.exit(f"Cannot reach Odoo at {ODOO_URL}. Is `docker compose up -d` running?")

    if response.status_code != 200:
        # Odoo returns a JSON error object: name, message, arguments, context, debug
        try:
            error = response.json()
            sys.exit(f"Odoo error {response.status_code}: {error.get('name')}: {error.get('message')}")
        except ValueError:
            sys.exit(f"Odoo error {response.status_code}: {response.text[:300]}")

    return response.json()


def main() -> None:
    # Start from the ORDERS, not from customer_rank:
    # demo data is loaded directly, so many real buyers keep customer_rank = 0.

    # Call 1: recent orders (newest first)
    orders = call(
        "sale.order",
        "search_read",
        domain=[],
        fields=["name", "partner_id", "date_order", "amount_total", "state"],
        order="date_order desc",
        limit=200,
    )

    # Call 2: for every customer on those orders, its company and city.
    # One call for all partners instead of one per customer (no N+1).
    partner_ids = sorted({o["partner_id"][0] for o in orders if o["partner_id"]})
    partners = call("res.partner", "read", ids=partner_ids, fields=["commercial_partner_id", "city"])
    info = {
        p["id"]: (p["commercial_partner_id"][1] if p["commercial_partner_id"] else "-", p.get("city") or "")
        for p in partners
    }

    # Group in Python: orders are newest first, so the first one seen per company is its latest.
    latest_by_company = {}
    for o in orders:
        if not o["partner_id"]:
            continue
        company, city = info.get(o["partner_id"][0], ("-", ""))
        latest_by_company.setdefault(company, (city, o))

    print(f"{len(orders)} orders from {len(latest_by_company)} companies (2 API calls)\n")
    for company, (city, o) in list(latest_by_company.items())[:10]:
        last = f"{o['name']}  {o['date_order'][:10]}  {o['amount_total']:>10.2f}  {o['state']}"
        print(f"{company[:30]:<30}  {str(city)[:15]:<15}  {last}")


if __name__ == "__main__":
    main()