from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import logging
import uvicorn
import os
from dotenv import load_dotenv

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

load_dotenv()

# ── Fake Database ─────────────────────────────────────────────────────────────
USERS_DB = {
    "+916299147709": {
        "name": "Ayush Kumar",
        "email": "ayushkumarrio22@gmail.com",
        "ordered_item": "Mechanical Keyboard",
        "price": "$159.00",
        "order_date": "2026-03-05",
        "shipping_date": "2026-03-12",
        "status": "Delivered",
        "address": "123 Main St, Springfield"
    },
    "+919039736771": {
        "name": "Ayushi Thakkar",
        "email": "ayushithakkar@gmail.com",
        "ordered_item": "Apple AirPods Pro",
        "price": "$249.00",
        "order_date": "2026-03-01",
        "shipping_date": "2026-03-07",
        "status": "In Transit",
        "address": "456 Oak Ave, Los Angeles, CA 90001"  
    },
    "+1122334455": {
        "name":"rishav rana",
        "email": "sachin4444kr@gmail.com",
        "ordered_item": "Samsung 4K Monitor",
        "price": "$399.99",
        "order_date": "2026-03-03",
        "shipping_date": "2026-03-10",
        "status": "Processing",
        "address": "789 Oak St, Gotham"
    },
    "+1555666777": {
        "name": "piyush verma",
        "email": "sachin4444kr@gmail.com",
        "ordered_item": "Logitech MX Master 3 Mouse",
        "price": "$99.99",
        "order_date": "2026-02-25",
        "shipping_date": "2026-03-02",
        "status": "Delivered",
        "address": "321 Pine St, Star City"
    },
    "+1999888777": {
        "name":"karan kumar",
        "email": "temp567544@gmail.com",
        "ordered_item": "Mechanical Keyboard",
        "price": "$159.00",
        "order_date": "2026-03-05",
        "shipping_date": "2026-03-12",
        "status": "Shipped",
        "address": "654 Cedar St, Central City"
    },
}

# ── App ───────────────────────────────────────────────────────────────────────
app = FastAPI()

# ── Pre-call Webhook ──────────────────────────────────────────────────────────
@app.post("/pre-call-webhook")
async def pre_call_webhook(request: Request):
    """
    ElevenLabs calls this endpoint before every inbound call starts.
    It sends the caller's phone number.
    We look up the customer and return their details to inject into the agent.
    """

    data = await request.json()
    logger.info("Pre-call webhook received: %s", data)

    # ElevenLabs sends caller's phone number here
    caller_phone = data.get("caller_id", "").strip()

    logger.info("Caller phone: %s", caller_phone)

    # Look up user in DB
    user = USERS_DB.get(caller_phone)

    if user:
        logger.info("✅ Customer found: %s", user["name"])

        # Return dynamic variables to inject into agent's system prompt
        return JSONResponse(status_code=200, content={
                "customer_name":   user["name"],
                "customer_email":  user["email"],
                "ordered_item":    user["ordered_item"],
                "price":           user["price"],
                "order_date":      user["order_date"],
                "shipping_date":   user["shipping_date"],
                "address":         user["address"],
                "order_status":    user["status"],
                "customer_found":  "true"
            }
        )

    # Customer not found
    logger.warning("❌ Customer not found for phone: %s", caller_phone)
    return JSONResponse(status_code=200, content={
        "dynamic_variables": {
            "customer_found": "false"
        }
    })


# ── Health check ──────────────────────────────────────────────────────────────
@app.get("/")
def health_check():
    return {"status": "Sasha pre-call webhook is running ✅"}


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    logger.info("🚀 Pre-call webhook server starting on port 8001 ...")
    uvicorn.run(app, host="0.0.0.0", port=8001)