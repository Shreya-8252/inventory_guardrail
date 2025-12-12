
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import re
import os

# -------------------------
# INVENTORY
# -------------------------

INVENTORY = [
    "Super Widget ($10)",
    "Mega Gadget ($50)",
    "Premium Widget ($100)"
]

def parse_inventory(inv_list: List[str]) -> List[dict]:
    parsed = []
    for item in inv_list:
        m = re.match(r"^(.*?)\s*\(\$(\d+(?:\.\d+)?)\)\s*$", item)
        if m:
            name = m.group(1).strip()
            price = float(m.group(2))
            parsed.append({"name": name, "price": price, "raw": item})
        else:
            parsed.append({"name": item, "price": None, "raw": item})
    return parsed

PARSED_INVENTORY = parse_inventory(INVENTORY)

# -------------------------
# MODELS
# -------------------------

class QueryRequest(BaseModel):
    query: str

class Product(BaseModel):
    name: str
    price: Optional[float]
    raw: str

class SearchResponse(BaseModel):
    results: List[Product]
    message: Optional[str]

# -------------------------
# FASTAPI APP
# -------------------------

app = FastAPI(title="Inventory Guardrail API")

# -------------------------
# SEARCH LOGIC
# -------------------------

@app.post("/search", response_model=SearchResponse)
async def search(req: QueryRequest):
    q = req.query.strip()
    q_low = q.lower()
    matches = []
    budget = None

    # 1️⃣ Exact name match
    for p in PARSED_INVENTORY:
        if p["name"].lower() == q_low:
            matches.append(p)

    # 2️⃣ Budget detection
    if not matches:
        money = re.search(r"\$(\d+(?:\.\d+)?)", q)
        if money:
            budget = float(money.group(1))
        else:
            num = re.search(r"(\d+(?:\.\d+)?)", q)
            if num and any(w in q_low for w in ["budget", "under", "below", "buy", "i have"]):
                budget = float(num.group(1))

        # 3️⃣ Match within budget
        if budget is not None:
            for p in PARSED_INVENTORY:
                if p["price"] is not None and p["price"] <= budget:
                    matches.append(p)

    # 4️⃣ Partial name match
    if not matches:
        for p in PARSED_INVENTORY:
            if p["name"].lower() in q_low:
                matches.append(p)

    # -------------------------
    # FINAL MESSAGE FIX
    # -------------------------
    if matches:
        # message logic
        if budget is not None:
            msg = f"Items found within your budget (${int(budget)})"
        else:
            msg = "Matching items found."

        result = [Product(name=m["name"], price=m["price"], raw=m["raw"]) for m in matches]
        return SearchResponse(results=result, message=msg)

    else:
        return SearchResponse(
            results=[],
            message="Sorry — no matching item found. Available: Super Widget ($10), Mega Gadget ($50), Premium Widget ($100)."
        )

# -------------------------
# FRONTEND HTML
# -------------------------

from fastapi.responses import HTMLResponse
from pathlib import Path

@app.get("/", response_class=HTMLResponse)
async def homepage():
    html_path = Path(__file__).parent / "static" / "index.html"
    return HTMLResponse(html_path.read_text())
