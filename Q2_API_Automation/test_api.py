import json
import time
import requests

from security import generate_mac

BASE_URL = "http://127.0.0.1:8001"

results = []


def record(name, passed, details):
    status = "PASS" if passed else "FAIL"

    results.append({
        "test": name,
        "status": status,
        "details": details
    })

    print(f"[{status}] {name}: {details}")


def main():

    print("\n===== Q2 CRYPTOGRAPHIC REPLAY TESTING =====\n")

    # STEP 1: Create transaction
    initial_data = {
        "amount": 2500,
        "currency": "INR",
        "description": "Q2 security transaction"
    }

    post_response = requests.post(
        f"{BASE_URL}/transactions",
        json=initial_data
    )

    transaction_id = post_response.headers.get(
        "X-Transaction-ID"
    )

    challenge_data = post_response.json()

    challenge_token = challenge_data["challenge_token"]
    server_timestamp = challenge_data["server_timestamp"]
    salt_sequence = challenge_data["salt_sequence"]

    record(
        "Dynamic Transaction Creation",
        post_response.status_code == 201 and transaction_id is not None,
        f"Transaction ID: {transaction_id}"
    )

    # STEP 2: Generate authenticated PUT request
    update_data = {
        "amount": 2750,
        "currency": "INR",
        "description": "Authenticated transaction update"
    }

    raw_body = json.dumps(
        update_data,
        separators=(",", ":")
    ).encode("utf-8")

    # Local microsecond timestamp
    timestamp = str(time.time_ns() // 1000)

    mac = generate_mac(
        raw_body,
        timestamp,
        salt_sequence,
        challenge_token,
        server_timestamp
    )

    headers = {
        "Content-Type": "application/json",
        "X-Timestamp": timestamp,
        "X-Frugal-Mac": mac,
        "X-Challenge-Token": challenge_token
    }

    record(
        "HMAC-SHA512 Generation",
        len(mac) == 128,
        f"Generated MAC length: {len(mac)} hexadecimal characters"
    )

      # STEP 3: First authenticated PUT
    put_response = requests.put(
        f"{BASE_URL}/transactions/{transaction_id}",
        data=raw_body,
        headers=headers
    )

    first_put_completed_at = time.perf_counter()

    # STEP 4: Replay the EXACT same packet
    replay_start = time.perf_counter()

    replay_response = requests.put(
        f"{BASE_URL}/transactions/{transaction_id}",
        data=raw_body,
        headers=headers
    )

    replay_gap_ms = (
        replay_start - first_put_completed_at
    ) * 1000

    record(
        "Authenticated PUT Request",
        put_response.status_code == 200,
        f"HTTP {put_response.status_code}: {put_response.text}"
    )

    record(
        "Replay Timing",
        replay_gap_ms <= 150,
        f"Replay sent {replay_gap_ms:.3f}ms after first PUT completed"
    )

    # STEP 5: Replay attack assertion
    replay_rejected = replay_response.status_code == 409

    record(
        "Replay Attack Detection",
        replay_rejected,
        f"HTTP {replay_response.status_code}: {replay_response.text}"
    )

    if not replay_rejected:
        print(
            "\n[HIGH-RISK SECURITY ALERT] "
            "Duplicate transaction was not rejected!"
        )

    # STEP 6: Final report
    passed = sum(
        item["status"] == "PASS" for item in results
    )

    failed = len(results) - passed

    report = {
        "total_tests": len(results),
        "passed": passed,
        "failed": failed,
        "overall_status": "PASS" if failed == 0 else "FAIL",
        "results": results
    }

    with open("test_results.json", "w") as file:
        json.dump(report, file, indent=4)

    print("\n===== FINAL Q2 REPORT =====")
    print(json.dumps(report, indent=4))


if __name__ == "__main__":
    main()