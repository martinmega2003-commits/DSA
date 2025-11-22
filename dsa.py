import random
import math
import base64
import hashlib
import os
import zipfile
import tkinter as tk
from tkinter import filedialog, messagebox
from datetime import datetime
import shutil
from tkinter import filedialog, messagebox

def cisloselector(en):
    while True:
        i = random.randint(2, en - 1)
        if math.gcd(i, en) == 1:
            return i

def mod_inverse(a, m):
    m0, x0, x1 = m, 0, 1
    while a > 1:
        q = a // m
        a, m = m, a % m
        x0, x1 = x1 - q * x0, x0
    return x1 + m0 if x1 < 0 else x1

def jePrvocislo(n, x, y):
    while True:
        if n < 2:
            n = random.randint(x, y)
            continue
        if all(n % i != 0 for i in range(2, int(math.sqrt(n)) + 1)):
            return n
        n = random.randint(x, y)

def generate_keys(x, y):
    p = jePrvocislo(random.randint(x, y), x, y)
    q = jePrvocislo(random.randint(x, y), x, y)
    n = p * q
    en = (p - 1) * (q - 1)
    e = cisloselector(en)
    d = mod_inverse(e, en)
    return n, e, d

def compute_sha3_512(file_path):
    sha3_512_hash = hashlib.sha3_512()
    with open(file_path, "rb") as file:
        while chunk := file.read(8192):
            sha3_512_hash.update(chunk)
    return sha3_512_hash.hexdigest()

def hash_to_blocks(file_hash, n):
    max_bits = n.bit_length() - 1
    binary_hash = bin(int(file_hash, 16))[2:]
    blocks = [int(binary_hash[i:i + max_bits], 2) for i in range(0, len(binary_hash), max_bits)]
    for block in blocks:
        if block >= n:
            raise ValueError(f"Blok {block} je větší nebo rovný modulu n: {n}")
    return blocks

def encrypt_list(number_list, d, n):
    return [pow(num, d, n) for num in number_list]

def decrypt_list(encrypted_list, e, n):
    return [pow(num, e, n) for num in encrypted_list]

def save_keys(n, e, d):
    with open("private_key.priv", "w") as priv:
        priv.write(f"RSA_SHA3-512 {base64.b64encode(f'{n},{d}'.encode()).decode()}")
    with open("public_key.pub", "w") as pub:
        pub.write(f"RSA {base64.b64encode(f'{n},{e}'.encode()).decode()}")

def sign_file(file_path, d, n):
    file_hash = compute_sha3_512(file_path)
    blocks = hash_to_blocks(file_hash, n)
    encrypted_blocks = encrypt_list(blocks, d, n)
    encrypted_string = ','.join(map(str, encrypted_blocks))
    signature_base64 = f"RSA_SHA3-512 {base64.b64encode(encrypted_string.encode()).decode()}"
    sign_path = file_path.replace(".msg", ".sign")
    with open(sign_path, "w") as sign_file:
        sign_file.write(signature_base64)
    return sign_path

def archive_files(file_path, sign_path):
    archive_path = file_path.replace(".msg", ".zip")
    with zipfile.ZipFile(archive_path, "w") as zipf:
        zipf.write(file_path, os.path.basename(file_path))
        zipf.write(sign_path, os.path.basename(sign_path))
    return archive_path

def verify_signature(archive_path, public_key_path):
    # vytvoři temp
    temp_dir = os.path.join(os.getcwd(), "temp")
    os.makedirs(temp_dir, exist_ok=True)

    try:
        # vyčisti
        for item in os.listdir(temp_dir):
            item_path = os.path.join(temp_dir, item)
            try:
                if os.path.isfile(item_path) or os.path.islink(item_path):
                    os.unlink(item_path)
                elif os.path.isdir(item_path):
                    shutil.rmtree(item_path)
            except Exception as e:
                print(f"Could not remove {item_path}: {e}")

        # Extraktuje zipy
        with zipfile.ZipFile(archive_path, 'r') as zip_ref:
            # Extrctuje všechny zipy
            zip_ref.extractall(temp_dir)

        # najde .sign a .msg
        sign_files = [f for f in os.listdir(temp_dir) if f.endswith('.sign')]
        orig_files = [f for f in os.listdir(temp_dir) if f.endswith('.msg')]

        # overeni existence
        if not sign_files or not orig_files:
            raise ValueError("Archive does not contain expected .sign and .msg files")

        # cesty
        sign_path = os.path.join(temp_dir, sign_files[0])
        file_path = os.path.join(temp_dir, orig_files[0])

        # načte verejny klič
        with open(public_key_path, 'r') as pub_file:
            public_key_content = pub_file.read().strip().split()[1]
            public_key_decoded = base64.b64decode(public_key_content).decode()
            n, e = map(int, public_key_decoded.split(','))

        # nasteni podpisu
        with open(sign_path, 'r') as sign_file:
            signature_content = sign_file.read().strip().split()[1]
            encrypted_blocks = list(map(int, base64.b64decode(signature_content).decode().split(',')))

        # vypocita hash
        file_hash = compute_sha3_512(file_path)
        
        # odšifruje a ověří 
        decrypted_blocks = decrypt_list(encrypted_blocks, e, n)
        expected_blocks = hash_to_blocks(file_hash, n)
        
        return decrypted_blocks == expected_blocks

    finally:
        # vyčistí temp
        try:
            shutil.rmtree(temp_dir)
        except Exception as e:
            print(f"Error removing temporary files: {e}")

def generate_keys_gui():
    x, y = int(1e11) + 1, int(1e12)
    n, e, d = generate_keys(x, y)
    save_keys(n, e, d)
    public_key_display.set(f"Veřejný klíč (n, e): {n}, {e}")
    private_key_display.set(f"Soukromý klíč (n, d): {n}, {d}")
    messagebox.showinfo("Úspěch", "Klíče byly úspěšně vygenerovány a uloženy!")

def sign_file_gui():
    messagebox.showinfo("Krok", "Vyberte soubor, který chcete podepsat.")
    file_path = filedialog.askopenfilename(filetypes=[("Zprávy", "*.msg")])
    if not file_path:
        return
    try:
        with open("private_key.priv", "r") as priv_file:
            private_key_decoded = base64.b64decode(priv_file.read().split()[1]).decode()
            n, d = map(int, private_key_decoded.split(','))
        sign_path = sign_file(file_path, d, n)
        archive_path = archive_files(file_path, sign_path)
        messagebox.showinfo("Úspěch", f"Archiv vytvořen: {archive_path}\n"
                                      f"Archiv obsahuje podepsaný soubor a podpis.")
    except Exception as e:
        messagebox.showerror("Chyba", f"Chyba při podepisování: {e}")

def verify_signature_gui():
    messagebox.showinfo("Krok", "Vyberte archiv (.zip), který chcete ověřit.")
    archive_path = filedialog.askopenfilename(filetypes=[("Archivy", "*.zip")])
    if not archive_path:
        return
    messagebox.showinfo("Krok", "Vyberte veřejný klíč (.pub) pro ověření.")
    public_key_path = filedialog.askopenfilename(filetypes=[("Veřejný klíč", "*.pub")])
    if not public_key_path:
        return
    try:
        if verify_signature(archive_path, public_key_path):
            messagebox.showinfo("Výsledek", "Podpis je platný.")
        else:
            messagebox.showwarning("Výsledek", "Podpis není platný.")
    except Exception as e:
        messagebox.showerror("Chyba", f"Chyba při ověřování: {e}")

root = tk.Tk()
root.title("Elektronický Podpis")
root.geometry("400x300")

title_label = tk.Label(root, text="Elektronický Podpis", font=("Arial", 16))
title_label.pack(pady=10)
public_key_display = tk.StringVar()
private_key_display = tk.StringVar()
generate_keys_button = tk.Button(root, text="Generovat Klíče", command=generate_keys_gui, width=25)
generate_keys_button.pack(pady=5)
public_key_label = tk.Label(root, textvariable=public_key_display, wraplength=500, fg="blue")
public_key_label.pack(pady=2)
private_key_label = tk.Label(root, textvariable=private_key_display, wraplength=500, fg="green")
private_key_label.pack(pady=2)
sign_file_button = tk.Button(root, text="Podepsat Soubor", command=sign_file_gui, width=25)
sign_file_button.pack(pady=5)

verify_signature_button = tk.Button(root, text="Ověřit Podpis", command=verify_signature_gui, width=25)
verify_signature_button.pack(pady=5)

footer_label = tk.Label(root, text="© 2024 Elektronický Podpis", font=("Arial", 10))
footer_label.pack(side="bottom", pady=10)

root.mainloop()
