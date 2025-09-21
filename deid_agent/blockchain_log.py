import json
from datetime import datetime
from ai_deidentifier.blockchain import blockchain


def log_to_blockchain(data):
    """
    Logs an action + data to the blockchain.
    """
    log_entry = {
        "timestamp": str(datetime.utcnow()),
        "data": data
    }

    # ✅ Must pass both action and data
    blockchain.add_block(
        action="OCR + PII Redaction",
        data=json.dumps(log_entry)
    )

    return log_entry
