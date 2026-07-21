import os
from functools import lru_cache

from dotenv import load_dotenv

load_dotenv()


@lru_cache
def get_encrypt_key() -> str:
    encrypt_key = os.environ.get("ENCRYPT_KEY")
    if not encrypt_key:
        raise RuntimeError("ENCRYPT_KEY environment variable is not set")
    return encrypt_key
