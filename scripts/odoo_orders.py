



"""Diagnostic: shows which customers and companies the sales orders belong to.
Used to discover that customer_rank is unreliable in demo data (see docs/journal.md)."""
"""Look at the data first: who do the sales orders actually belong to?

Run from the project root:
    uv run python scripts/odoo_orders.py
"""

import os
import sys

import httpx
from dotenv import find_dotenv, load_dotenv

ENV_FILE = find_dotenv(usecwd=True)
if not ENV_FILE:
    sys.exit("No .env file found. Run from the project root.")
load_dotenv(ENV_FILE)

client = httpx.Client(
    base_url=os.getenv("ODOO_URL", "http://localhost:8069"),
    headers={
        "Authorization": f"bearer {os.getenv('ODOO_API_KEY')}",
        "X-Odoo-Database": os.getenv("ODOO_DB", "atlas"),
        "Content-Type": "application/json; charset=utf-8",
    },
    timeout=10.0,
)


def call(model: str, method: str, **kwargs):
    response = client.post(f"/json/2/{model}/{method}", json=kwargs)
    if response.status_code != 200:
        sys.exit(f"Odoo error {response.status_code}: {response.text[:300]}")
    return response.json()


# How many orders exist in total?
total = call("sale.order", "search_count", domain=[])
print(f"Sales orders in Odoo: {total}\n")

# The 10 most recent orders and the customer on each
orders = call(
    "sale.order",
    "search_read",
    domain=[],
    fields=["name", "partner_id", "amount_total", "state"],
    order="date_order desc",
    limit=10,
)

# Which company does each customer belong to?
# commercial_partner_id lives on res.partner (not on sale.order), so we read the partners.
# ONE call for all of them, instead of one call per order (avoids the N+1 pattern).
partner_ids = sorted({o["partner_id"][0] for o in orders if o["partner_id"]})
partners = call("res.partner", "read", ids=partner_ids, fields=["commercial_partner_id"])
company_of = {p["id"]: p["commercial_partner_id"][1] for p in partners if p["commercial_partner_id"]}

print(f"{'Order':<8}  {'Customer on the order':<35}  {'Belongs to company':<25}  {'Total':>10}  State")
for o in orders:
    # many2one fields come back as [id, "Display name"], or false if empty
    partner_id, partner_name = o["partner_id"] if o["partner_id"] else (None, "-")
    company = company_of.get(partner_id, "-")
    print(f"{o['name']:<8}  {partner_name[:35]:<35}  {company[:25]:<25}  {o['amount_total']:>10.2f}  {o['state']}")
