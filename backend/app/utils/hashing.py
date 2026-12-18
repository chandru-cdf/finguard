import hashlib

def calculate_sha256(file_bytes: bytes) -> str:
    """Calculates SHA-256 cryptographic hash of binary file content."""
    sha256_hash = hashlib.sha256()
    sha256_hash.update(file_bytes)
    return sha256_hash.hexdigest()

def calculate_file_sha256(filepath: str) -> str:
    """Calculates SHA-256 cryptographic hash of a file on disk."""
    sha256_hash = hashlib.sha256()
    with open(filepath, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()
