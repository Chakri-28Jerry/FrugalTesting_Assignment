import secrets
import time
import uuid

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from security import generate_mac

app = FastAPI(title="FrugalTesting Secure Transaction API")

transactions = {}

SALT_SEQUENCE = "FRUGAL-SALT-001"


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.post("/transactions")
async def create_transaction(request: Request):
    data = await request.json()

    transaction_id = str(uuid.uuid4())
    challenge_token = secrets.token_hex(32)
    server_timestamp = str(time.time_ns() // 1000)

    transactions[transaction_id] = {
        "data": data,
        "challenge_token": challenge_token,
        "server_timestamp": server_timestamp,
        "salt_sequence": SALT_SEQUENCE,
        "used": False,
        "previous_hash": "GENESIS"
    }

    return JSONResponse(
        content={
            "message": "Transaction created",
            "challenge_token": challenge_token,
            "server_timestamp": server_timestamp,
            "salt_sequence": SALT_SEQUENCE
        },
        headers={
            "X-Transaction-ID": transaction_id
        },
        status_code=201
    )


@app.put("/transactions/{transaction_id}")
async def update_transaction(
    transaction_id: str,
    request: Request
):
    if transaction_id not in transactions:
        return JSONResponse(
            status_code=404,
            content={"error": "Transaction not found"}
        )

    transaction = transactions[transaction_id]

    # Detect duplicate/replayed requests
    if transaction["used"]:
        return JSONResponse(
            status_code=409,
            content={
                "error": "REPLAY_ATTACK_DETECTED",
                "message": "Duplicate request rejected"
            }
        )

    raw_body = await request.body()

    timestamp = request.headers.get("X-Timestamp")
    mac = request.headers.get("X-Frugal-Mac")
    challenge = request.headers.get("X-Challenge-Token")

    if not timestamp or not mac or not challenge:
        return JSONResponse(
            status_code=400,
            content={"error": "Missing security headers"}
        )

    if challenge != transaction["challenge_token"]:
        return JSONResponse(
            status_code=401,
            content={"error": "Invalid challenge token"}
        )

    try:
        client_timestamp = int(timestamp)
    except ValueError:
        return JSONResponse(
            status_code=400,
            content={"error": "Invalid timestamp"}
        )

    server_now = time.time_ns() // 1000

    # Allow a maximum 30-second timestamp difference
    if abs(server_now - client_timestamp) > 30_000_000:
        return JSONResponse(
            status_code=401,
            content={"error": "Expired timestamp"}
        )

    expected_mac = generate_mac(
        raw_body,
        timestamp,
        transaction["salt_sequence"],
        transaction["challenge_token"],
        transaction["server_timestamp"]
    )

    if not secrets.compare_digest(mac, expected_mac):
        return JSONResponse(
            status_code=401,
            content={"error": "Invalid HMAC authentication"}
        )

    try:
        import json
        update_data = json.loads(raw_body)
    except Exception:
        return JSONResponse(
            status_code=400,
            content={"error": "Invalid JSON"}
        )

   # Generate a genuine SHA-256 hash chain
import hashlib

chain_data = (
    transaction["previous_hash"]
    + transaction_id
    + raw_body.decode("utf-8")
    + mac
)

new_hash = hashlib.sha256(
    chain_data.encode("utf-8")
).hexdigest()

transaction["previous_hash"] = new_hash
transaction["used"] = True
transaction["updated_data"] = update_data

    return {
        "status": "success",
        "message": "Transaction updated securely",
        "transaction_id": transaction_id,
        "hash_chain": transaction["previous_hash"]
    }