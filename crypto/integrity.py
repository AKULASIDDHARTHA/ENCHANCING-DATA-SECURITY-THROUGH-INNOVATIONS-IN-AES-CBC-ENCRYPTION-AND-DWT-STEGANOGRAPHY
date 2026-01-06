import hashlib

def generate_hash(message: str) -> str:
    return hashlib.sha256(message.encode()).hexdigest()

def verify_hash(message: str, hash_value: str) -> bool:
    return generate_hash(message) == hash_value
