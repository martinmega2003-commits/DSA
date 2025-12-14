# Elektronický podpis (RSA + SHA3-512)

Tkinter desktopová aplikace pro generování klíčů, podepisování souborů a ověřování podpisu. Využívá RSA (vzdělávací implementace) a hash SHA3-512, výsledkem je archiv `.zip` s původním souborem a podpisem.

## Požadavky
- Python 3.9+ s modulům `tkinter` (součást standardní instalace)
- Standardní knihovna: `hashlib`, `zipfile`, `base64`, `random`, `math`, `os`, `shutil`

## Jak spustit
```bash
python dsa.py
```
Spustí se GUI s tlačítky pro generování klíčů, podpis souboru a ověření podpisu.

## Použití
1) **Generovat klíče**  
   Klikni na „Generovat Klíče“. Vytvoří se `private_key.priv` a `public_key.pub` v aktuálním adresáři.
2) **Podepsat soubor (.msg)**  
   - Klikni „Podepsat Soubor“ a vyber soubor s příponou `.msg`.  
   - Aplikace spočítá SHA3-512 hash, podepíše bloky privátním klíčem a uloží `.sign`.  
   - Oba soubory zabalí do `*.zip` vedle původního souboru.
3) **Ověřit podpis (.zip)**  
   - Klikni „Ověřit Podpis“, vyber archiv `.zip` a následně veřejný klíč `.pub`.  
   - Aplikace rozbalí archiv do `temp`, přepočítá hash a ověří bloky veřejným klíčem. Výsledek ukáže dialog.

## Struktura
- `dsa.py` – GUI a implementace RSA podepisování/ověřování.
- `public_key.pub` / `private_key.priv` – uložené klíče po vygenerování.
- `*.msg` – vstupní soubor k podpisu; `*.sign` – výsledný podpis; `*.zip` – archiv obou.

## Omezení a upozornění
- Implementace RSA je čistě demonstrační (prvočíselnost, padding, délka klíčů); nepoužívat v produkčním prostředí.
- Dočasná složka `temp` se při ověřování maže; pokud by mazání selhalo, smaž ji ručně.
- Pracuje se soubory `.msg`; jiné přípony může být nutné upravit v kódu.

Chceš doplnit anglickou verzi nebo ukázkový postup s testovacími soubory? 
