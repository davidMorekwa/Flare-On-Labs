# Flare-On 2014 — Challenge 4: Sploitastic (`APT9001.pdf`)

## Overview
This challenge presents a malicious PDF (`APT9001.pdf`) containing an embedded, zlib-compressed JavaScript exploit payload. After extracting, decompressing, and unescaping the embedded shellcode, static analysis in Ghidra reveals a 32-bit x86 payload that resolves Windows APIs via PEB traversal, decrypts an inline flag string using self-modifying `XOR` operations, and displays it via `MessageBoxA`.

---

## Initial Triage & Extraction Pipeline
1. **PDF Extraction:** Extracted the embedded JavaScript object from `APT9001.pdf` using `pdf-parser` and saved it to `obj6.bin`.
2. **Decompression:** Running `file obj6.bin` identified it as zlib-compressed data. Used `decompress.py` to decompress it into `out.bin`.
3. **Whitespace Removal:** Ran `remove_whitespaces.py` on `out.bin` to produce `cleaned_out.bin`.
4. **Hex Decoding:** Used `xxd` to decode the raw hex bytes from `cleaned_out.bin` into a JavaScript file (`cleaned_out.js`).
5. **Shellcode Extraction:** Pasted the shellcode variable from the `.js` file into `decode_unescape.py` to unescape/clean the payload and save it as `clean_unescape.bin`.
6. **Static Analysis:** Loaded `clean_unescape.bin` into Ghidra as raw 32-bit x86 little-endian binary and disassembled with `D`.

---

## Analysis Breakdown

### 1. Heap Spray & Padding (`0x000` – `0x28B`)
The first 652 bytes consist of corrupt PDF object padding / heap-spray filler before execution reaches the actual shellcode stub.

### 2. PEB Traversal & Dynamic API Resolution (`0x28C` – `0x34B`)
To remain position-independent without a standard PE import table, the shellcode:
- Walks the Process Environment Block (**PEB**) via `FS:[0x30]` to locate `InMemoryOrderModuleList` and computes **ROR13** hashes of loaded module names, matching `0x6a4abc5b` for `kernel32.dll`.

![PEB Traversal](screenshots/PEB%20Traversal.png)

- Parses `kernel32.dll`'s export table to locate `GetProcAddress`.

![GetProcAddress Resolution](screenshots/GetProcAdress.png)

- Dynamically resolves `LoadLibraryA("user32")` and `MessageBoxA`.

![LoadLibraryA Resolution](screenshots/LoadLibrary.png)

### 3. Self-Modifying Inline Decryption (`0x34C` – `0x3C0`)
The shellcode constructs the encrypted flag on the stack using 8 `PUSH` instructions and decrypts it inline using 32-bit little-endian `XOR` keys (starting with `0x32fba316`, i.e., `16 a3 fb 32` in memory order).

![Inline Decryption Logic](screenshots/decryptionlogic.png)

### 4. Payload Execution (`0x3C1` – `0x3FF`)
Once decrypted on the stack, the shellcode calls `MessageBoxA(NULL, flag, "OWNED!!!", MB_OK)` and then cleanly exits via `ExitProcess(0)`.

![MessageBoxA Call](screenshots/MessageBox.png)

![ExitProcess Call](screenshots/ProcessExit.png)

---

## Execution & Result
Decrypting the 8 `PUSH`ed `DWORD` chunks in CyberChef (`From Hex` → `XOR` with little-endian hex keys) yields the final flag

---

## Key Takeaways
- **Multi-Layer PDF Obfuscation:** Malicious PDFs often layer zlib compression, whitespace obfuscation, hex encoding, and JS `%u` unescaping before reaching the raw shellcode.
- **Raw Shellcode in Ghidra:** Raw binary payloads lack headers and symbols, so pressing `D` to disassemble and `F` to define functions is essential for mapping control flow.
- **Endianness Matters:** x86 stores 32-bit `DWORD`s in little-endian order—both the encrypted data and the `XOR` keys must match byte order when decoding in tools like CyberChef.
