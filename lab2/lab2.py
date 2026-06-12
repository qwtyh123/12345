import random as rnd
import os.path as osp
from collections import defaultdict
from math import log2 as log_two

def show_menu():
    banner = "\n" + "=" * 55
    banner += "\n[1] Compute byte frequencies & entropy for any file"
    banner += "\n[2] Generate demo files for testing"
    banner += "\n[3] Analyze all generated test files"
    banner += "\n[0] Exit"
    banner += "\n" + "=" * 55
    print(banner)

def compute_entropy(freq_table, total_bytes):
    """Энтропия Шеннона: -sum(p_i * log2(p_i))"""
    h = 0.0
    for cnt in freq_table.values():
        prob = cnt / total_bytes
        h -= prob * log_two(prob)
    return h

def inspect_file(filepath):
    if not osp.exists(filepath):
        print(f"! File '{filepath}' not found.")
        return False
    try:
        with open(filepath, "rb") as f:
            raw = f.read()
    except Exception as err:
        print(f"! Read error: {err}")
        return False

    n = len(raw)
    if n == 0:
        print("! Empty file, nothing to analyze.")
        return False

    counter = defaultdict(int)
    for byte in raw:
        counter[byte] += 1

    entropy_val = compute_entropy(counter, n)

    print(f"\n--- Analysis of '{filepath}' ---")
    print(f"File size : {n} bytes")
    print(f"Entropy   : {entropy_val:.8f} bits/byte")
    print("\nByte frequency table (value : count, relative):")
    for b in sorted(counter.keys()):
        cnt = counter[b]
        rel = cnt / n
        print(f"  {b:3d} (0x{b:02X}) : {cnt:6d}  ({rel:.2%})")
    print("-" * 50)
    return True

def make_test_files():
    print("\n[Creating test files...]")

    with open("const_A.bin", "wb") as f:
        f.write(b'Z' * 2000)   
    print("Generated 'const_A.bin' (2000 identical bytes)")

    bin_data = bytes(rnd.choice([0, 255]) for _ in range(1500)) 
    with open("binary_01.bin", "wb") as f:
        f.write(bin_data)
    print("Generated 'binary_01.bin' (1500 random 0x00 or 0xFF)")

    rand_data = bytes(rnd.randint(0, 255) for _ in range(8000))
    with open("full_random.bin", "wb") as f:
        f.write(rand_data)
    print("Generated 'full_random.bin' (8000 uniformly random bytes)")

    balanced = bytearray()
    for val in range(256):
        balanced.extend([val] * 200)
    with open("balanced.bin", "wb") as f:
        f.write(balanced)
    print("Generated 'balanced.bin' (each byte from 0 to 255 appears 200 times)")

    print("Done.\n")

def batch_analysis():
    file_list = ["const_A.bin", "binary_01.bin", "full_random.bin", "balanced.bin"]
    print("\n>>> Batch analysis of test files <<<")
    any_missing = False
    for fname in file_list:
        if osp.exists(fname):
            inspect_file(fname)
        else:
            print(f"Missing: {fname} (run option 2 first)")
            any_missing = True
    if not any_missing:
        print("\nAll test files analyzed successfully.")
    else:
        print("\nSome files were missing. Please generate them.")

def main_program():
    while True:
        show_menu()
        cmd = input("Your choice: ").strip()
        if cmd == "0":
            print("Exiting program. Goodbye!")
            break
        elif cmd == "1":
            fname = input("Enter file path: ").strip()
            if fname:
                inspect_file(fname)
            else:
                print("No file name given.")
        elif cmd == "2":
            make_test_files()
        elif cmd == "3":
            batch_analysis()
        else:
            print("Invalid input. Please choose 0,1,2,3.")

if __name__ == "__main__":
    main_program()