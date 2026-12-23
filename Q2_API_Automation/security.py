import hashlib
import hmac

SECRET_KEY = b"FrugalTesting_Q2_Local_Secret_2026"


def generate_mac(
    raw_body,
    timestamp,
    salt_sequence,
    challenge_token,
    server_timestamp
):
    message = (
        raw_body
        + b"|"
        + timestamp.encode()
        + b"|"
        + salt_sequence.encode()
        + b"|"
        + challenge_token.encode()
        + b"|"
        + server_timestamp.encode()
    )

    return hmac.new(
        SECRET_KEY,
        message,
        hashlib.sha512
    ).hexdigest()