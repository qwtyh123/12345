import os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

def derive_master_key(secret: str, salt: bytes, key_len: int = 32) -> bytes:
    """Derives a cryptographic key from a password using PBKDF2"""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA512(),          # Changed from SHA256 to SHA512
        length=key_len,
        salt=salt,
        iterations=200000,                  # Increased from 100000
        backend=default_backend()
    )
    return kdf.derive(secret.encode())

def add_padding(data: bytes, block_size: int = 16) -> bytes:
    """Adds PKCS7 padding to data"""
    padding_len = block_size - (len(data) % block_size)
    return data + bytes([padding_len] * padding_len)

def remove_padding(data: bytes) -> bytes:
    """Removes PKCS7 padding, raises error if invalid"""
    if not data:
        raise ValueError("Empty data")
    pad_len = data[-1]
    if pad_len < 1 or pad_len > 16:
        raise ValueError("Invalid padding")
    return data[:-pad_len]

def aes_cbc_encrypt(input_path: str, output_path: str, passphrase: str) -> None:
    """Encrypts a file using AES-256 in CBC mode with PBKDF2 key derivation"""
    if not os.path.exists(input_path):
        print(f"[!] Input file '{input_path}' not found")
        return
    if not passphrase:
        print("[!] Passphrase cannot be empty")
        return

    salt = os.urandom(8)
    iv = os.urandom(16)
    key = derive_master_key(passphrase, salt, key_len=32)

    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    encryptor = cipher.encryptor()

    with open(input_path, "rb") as fin, open(output_path, "wb") as fout:
        fout.write(iv)
        fout.write(salt)

        while True:
            chunk = fin.read(4096)
            if not chunk:
                break
            if len(chunk) < 4096:
                chunk = add_padding(chunk, 16)
            encrypted_chunk = encryptor.update(chunk)
            fout.write(encrypted_chunk)
        final = encryptor.finalize()
        if final:
            fout.write(final)

    print(f"[+] Encryption complete: {input_path} → {output_path} (AES-CBC)")

def aes_cbc_decrypt(input_path: str, output_path: str, passphrase: str) -> None:
    """Decrypts a file encrypted with the above scheme"""
    if not os.path.exists(input_path):
        print(f"[!] Encrypted file '{input_path}' not found")
        return
    if not passphrase:
        print("[!] Passphrase cannot be empty")
        return

    with open(input_path, "rb") as fin:
        iv = fin.read(16)
        salt = fin.read(8)
        if len(iv) != 16 or len(salt) != 8:
            print("[!] Corrupted encrypted file (missing IV or salt)")
            return

        key = derive_master_key(passphrase, salt, key_len=32)

        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()

        decrypted_chunks = []
        while True:
            chunk = fin.read(4096)
            if not chunk:
                break
            decrypted = decryptor.update(chunk)
            decrypted_chunks.append(decrypted)
        decrypted_chunks.append(decryptor.finalize())

        full_data = b''.join(decrypted_chunks)
        try:
            plain_data = remove_padding(full_data)
        except ValueError:
            print("[!] Decryption failed: invalid padding (wrong password or corrupted file)")
            return

        with open(output_path, "wb") as fout:
            fout.write(plain_data)

    print(f"[+] Decryption complete: {input_path} → {output_path} (AES-CBC)")

def display_menu() -> None:
    print("\n" + "=" * 55)
    print("| 1 | Encrypt file (AES-CBC block cipher)")
    print("| 2 | Decrypt file")
    print("| 0 | Exit")
    print("=" * 55)

def program_loop() -> None:
    while True:
        display_menu()
        choice = input("Your choice: ").strip()

        if choice == "0":
            print("Goodbye!")
            break
        elif choice == "1":
            src = input("Source file: ").strip()
            dst = input("Destination file: ").strip()
            pwd = input("Password: ").strip()
            if src and dst and pwd:
                aes_cbc_encrypt(src, dst, pwd)
            else:
                print("[!] All fields are required")
        elif choice == "2":
            src = input("Encrypted file: ").strip()
            dst = input("Decrypted file: ").strip()
            pwd = input("Password: ").strip()
            if src and dst and pwd:
                aes_cbc_decrypt(src, dst, pwd)
            else:
                print("[!] All fields are required")
        else:
            print("[!] Invalid command. Use 0, 1, or 2.")

if __name__ == "__main__":
    program_loop()