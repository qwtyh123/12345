import string
import nltk
nltk.download('words', quiet=True)
from nltk.corpus import words as nltk_words

# ------------------------------------------------------------
UPPER_CASE = string.ascii_uppercase   # 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
EN_DICT = set(nltk_words.words())      # словарь английских слов
# ------------------------------------------------------------

def display_commands():
    print("\n" + "-"*40)
    print("1 — Encrypt text")
    print("2 — Decrypt text")
    print("3 — Known-plaintext attack")
    print("4 — Brute-force attack")
    print("5 — Dictionary-based attack")
    print("0 — Exit")
    print("-"*40 + "\n")

def obtain_shift():
    """Запрос числового ключа (сдвига) от 0 до 25"""
    while True:
        try:
            shift = int(input("Enter shift (0-25): "))
            if 0 <= shift <= 25:
                return shift
            else:
                print("Shift out of range, try again.")
        except ValueError:
            print("Invalid input, need integer.")

def caesar_encrypt(plain: str, shift: int) -> str:
    """Шифрование текста сдвигом (все буквы приводятся к верхнему регистру)"""
    plain = plain.upper()
    result_chars = []
    for ch in plain:
        if ch in UPPER_CASE:
            idx = (UPPER_CASE.index(ch) + shift) % 26
            result_chars.append(UPPER_CASE[idx].lower())
        else:
            result_chars.append(ch.lower())
    return ''.join(result_chars)

def caesar_decrypt(cipher: str, shift: int) -> str:
    """Дешифрование текста сдвигом (все буквы приводятся к верхнему регистру)"""
    cipher = cipher.upper()
    result_chars = []
    for ch in cipher:
        if ch in UPPER_CASE:
            idx = (UPPER_CASE.index(ch) - shift) % 26
            result_chars.append(UPPER_CASE[idx].lower())
        else:
            result_chars.append(ch.lower())
    return ''.join(result_chars)

def known_plaintext_attack(plain_text: str, cipher_text: str) -> None:
    """По известной паре (открытый текст, шифротекст) определяет ключ"""
    plain_up = plain_text.strip().upper()
    cipher_up = cipher_text.strip().upper()
    if not plain_up or not cipher_up or len(plain_up) != len(cipher_up):
        print("Error: texts must be non‑empty and of equal length.")
        return
    shifts = set()
    for p, c in zip(plain_up, cipher_up):
        if p in UPPER_CASE and c in UPPER_CASE:
            shift = (UPPER_CASE.index(c) - UPPER_CASE.index(p)) % 26
            shifts.add(shift)
        else:
            print("Only English letters are allowed for this attack.")
            return
    if len(shifts) == 1:
        key = shifts.pop()
        print(f"Probable key: {key}")
    else:
        print("This is not a Caesar cipher (inconsistent shift).")

def brute_force_attack(cipher_text: str) -> None:
    """Перебор всех 26 ключей и вывод всех вариантов"""
    ciph = cipher_text.strip().upper()
    if not ciph:
        print("Empty ciphertext.")
        return
    for k in range(26):
        decrypted = caesar_decrypt(ciph, k)
        print(f"Key {k:2d} → {decrypted}")

def dictionary_attack(cipher_text: str) -> None:
    """Перебор ключей, поиск осмысленного английского слова в словаре NLTK"""
    ciph = cipher_text.strip().upper()
    if not ciph:
        print("Empty ciphertext.")
        return
    best_key = 0
    best_word = ""
    found = False
    for k in range(26):
        candidate = caesar_decrypt(ciph, k)
        if candidate in EN_DICT:
            best_key, best_word, found = k, candidate, True
            break   
    if found:
        print(f"Found key: {best_key}")
        print(f"Decrypted text: {best_word}")
    else:
        print("No English word found. Try brute-force (option 4).")

# ------------------------------------------------------------
def main_loop():
    while True:
        display_commands()
        cmd = input("Your choice: ").strip()
        if cmd == '0':
            print("Goodbye!")
            break
        elif cmd == '1':
            txt = input("Text to encrypt: ").strip()
            if not txt:
                print("Empty text.")
                continue
            s = obtain_shift()
            result = caesar_encrypt(txt, s)
            print(f"Encrypted: {result}")
        elif cmd == '2':
            txt = input("Text to decrypt: ").strip()
            if not txt:
                print("Empty text.")
                continue
            s = obtain_shift()
            result = caesar_decrypt(txt, s)
            print(f"Decrypted: {result}")
        elif cmd == '3':
            p = input("Plaintext: ").strip()
            c = input("Ciphertext: ").strip()
            known_plaintext_attack(p, c)
        elif cmd == '4':
            c = input("Ciphertext: ").strip()
            brute_force_attack(c)
        elif cmd == '5':
            c = input("Ciphertext: ").strip()
            dictionary_attack(c)
        else:
            print("Unknown command, try again.")

if __name__ == "__main__":
    main_loop()