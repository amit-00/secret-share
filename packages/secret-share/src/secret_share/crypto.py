from cryptography.fernet import Fernet


def encrypt_secret(secret_value: str, encrypt_key: str):
    f = Fernet(encrypt_key)
    secret_bytes = secret_value.encode()
    encrypted = f.encrypt(secret_bytes)

    return encrypted


def decrypt_secret(encrypted_secret: bytes, encrypt_key: str):
    f = Fernet(encrypt_key)
    decrypted = f.decrypt(encrypted_secret)

    return decrypted