# Inventory Guardrail API
A context-aware AI recommender system that strictly recommends items only from a fixed inventory.
If a user asks for something outside the inventory, the system politely declines and returns an empty result.


This project includes:

-FastAPI backend
-Guardrail logic to prevent hallucinated recommendations
-Budget-based filtering
-Clean UI (HTML frontend)
-Pydantic validation
-fully structured JSON responses
-Swagger API documentation
-Environment-variable-based API key loading (safe)


1.Create Virtual Environment
python -m venv venv
venv\Scripts\activate



2.Install Dependencies
pip install --upgrade pip
pip install -r requirements.txt

3.Run the API Server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000


4.Server will run at:
http://127.0.0.1:8000


A simple UI is included.
http://127.0.0.1:8000

Enter queries such as:

"I need a spaceship"

"Give me a Mega Gadget"

"I have a budget of $60"

1.******* Asking for unknown product**********
QUERY: "I need a spaceship"
RESPONSE:
{
  "results": [],
  "message": "Sorry — no matching item found. Available: Super Widget ($10), Mega Gadget ($50), Premium Widget ($100)."
}


2.******* Budget-based query **********
QUERY: "I have $20"
RESPONSE:
{
  "results": [
    { "name": "Super Widget", "price": 10, "raw": "Super Widget ($10)" }
  ],
  "message": "Items found within your budget ($20)"
}


************Testing the API****************
1.  Using Swagger UI

http://127.0.0.1:8000/docs

→ POST /search → Try it out → Execute with:

1️⃣ Test Budget Query

{
  "query": "I have a budget of $20"
}

Expected:

{
  "results": [
    {
      "name": "Super Widget",
      "price": 10.0,
      "raw": "Super Widget ($10)"
    }
  ],
  "message": "Items found within your budget ($20)"
}

2️⃣ Test Exact Product Query
{
  "query": "Mega Gadget"
}
Expected:

{
  "results": [
    { "name": "Mega Gadget", "price": 50.0, "raw": "Mega Gadget ($50)" }
  ],
  "message": "Matching items found."
}



*********Technology Used****************

Python 3.x

FastAPI

Uvicorn

Pydantic

HTML/CSS/JS

dotenv (for environment variables)