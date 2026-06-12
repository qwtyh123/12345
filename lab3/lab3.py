import os
import random

def create_key_file(filename: str, num_bytes: int) -> None:
    """Creates a file with random bytes (0..255)"""
    if num_bytes <= 0:
        raise ValueError("Size must be positive")
    rand_bytes = bytes(random.getrandbits(8) for _ in range(num_bytes))
    with open(filename, "wb") as f:
        f.write(rand_bytes)
    print(f"[+] Key file '{filename}' created ({num_bytes} bytes)")

def xor_transform(input_path: str, key_path: str, output_path: str) -> None:
    """Applies bytewise XOR to input file using key file"""
    if not os.path.exists(input_path):
        print(f"! Error: file '{input_path}' not found")
        return
    if not os.path.exists(key_path):
        print(f"! Error: key file '{key_path}' missing")
        return

    in_size = os.path.getsize(input_path)
    key_size = os.path.getsize(key_path)

    if key_size < in_size:
        print(f"! Warning: key ({key_size} bytes) is shorter than data ({in_size} bytes). Aborted.")
        return

    with open(input_path, "rb") as fin, open(key_path, "rb") as fkey, open(output_path, "wb") as fout:
        while True:
            chunk = fin.read(8192)
            if not chunk:
                break
            key_chunk = fkey.read(len(chunk))
            encrypted = bytes([a ^ b for a, b in zip(chunk, key_chunk)])
            fout.write(encrypted)
    print(f"[+] Vernam: {input_path} → {output_path} (success)")

class ARC4:
    """RC4 stream cipher (alternative implementation)"""
    def __init__(self, user_key: bytes):
        self._state = list(range(256))
        j = 0
        for i in range(256):
            j = (j + self._state[i] + user_key[i % len(user_key)]) & 0xFF
            self._state[i], self._state[j] = self._state[j], self._state[i]
        self._x = 0
        self._y = 0

    def _next_byte(self) -> int:
        """Generates next pseudorandom byte of keystream"""
        self._x = (self._x + 1) & 0xFF
        self._y = (self._y + self._state[self._x]) & 0xFF
        self._state[self._x], self._state[self._y] = self._state[self._y], self._state[self._x]
        idx = (self._state[self._x] + self._state[self._y]) & 0xFF
        return self._state[idx]

    def encrypt_decrypt(self, data: bytes) -> bytes:
        """Applies XOR with RC4 keystream to whole data block"""
        result = bytearray(len(data))
        for i, b in enumerate(data):
            result[i] = b ^ self._next_byte()
        return bytes(result)

def rc4_process(input_file: str, output_file: str, key_string: bytes) -> None:
    """Encrypts/decrypts a file using RC4"""
    if not os.path.exists(input_file):
        print(f"! File '{input_file}' not found")
        return
    if not key_string:
        print("! Key cannot be empty")
        return

    cipher = ARC4(key_string)
    with open(input_file, "rb") as fin, open(output_file, "wb") as fout:
        plain_data = fin.read()
        encrypted_data = cipher.encrypt_decrypt(plain_data)
        fout.write(encrypted_data)
    print(f"[+] RC4: {input_file} → {output_file} (done)")

def show_menu() -> None:
    print("\n" + "-" * 55)
    print("| 1 | Generate key file (random bytes)")
    print("| 2 | Vernam cipher (XOR with key file)")
    print("| 3 | RC4 stream cipher (password string)")
    print("| 0 | Exit")
    print("-" * 55)

def main_loop():
    while True:
        show_menu()
        cmd = input("Your choice: ").strip()

        if cmd == "0":
            print("Goodbye!")
            break

        elif cmd == "1":
            name = input("Key file name: ").strip()
            if not name:
                print("Name cannot be empty")
                continue
            try:
                size = int(input("Size in bytes: "))
            except ValueError:
                print("Error: enter a positive integer")
                continue
            if size > 0:
                create_key_file(name, size)
            else:
                print("Size must be positive")

        elif cmd == "2":
            src = input("Input file: ").strip()
            key = input("Key file: ").strip()
            dst = input("Output file: ").strip()
            if src and key and dst:
                xor_transform(src, key, dst)
            else:
                print("All three filenames are required")

        elif cmd == "3":
            src = input("Input file: ").strip()
            dst = input("Output file: ").strip()
            pwd = input("Password (string): ").strip().encode()
            if src and dst and pwd:
                rc4_process(src, dst, pwd)
            else:
                print("Please fill all fields (password cannot be empty)")

        else:
            print("Unknown command. Allowed: 0,1,2,3")

if __name__ == "__main__":
    main_loop()