# 🚩 CTF Reverse Engineering Writeup: `such_evil` (Flare-On 2014 - Challenge 3)

A complete walkthrough and solution for the **`such_evil`** reverse engineering challenge from Flare-On 2014.

---

## 📋 Overview

| Attribute | Details |
| :--- | :--- |
| **Category** | Reverse Engineering (Shellcode / Dynamic Analysis / CTF) |
| **Target Binary** | `such_evil` |
| **Architecture** | x86 / PE32 Console Executable (Windows Native x86) |
| **Tools Used** | GDB (remote debugging), Python 3, Disassembler (Ghidra / IDA / objdump) |
| **Technique** | Dynamic Memory Extraction, Multi-Layer Polymorphic Shellcode Reversing, Progressive Multi-Stage XOR Decryption |

---

## 🔍 Initial Triage & Dynamic Memory Extraction

### 1. Static Analysis & Behavioral Overview
* **Binary Type**: A 32-bit Windows PE console executable (`such_evil`).
* **Behavior**: The program unpacks and prepares a 512-byte (`0x200`) self-modifying, position-independent shellcode buffer in memory (on the stack at `0x22fd0f`) and transfers control to it at address `0x402495`.
* **Approach**: Rather than statically reconstructing complex loader logic, we use dynamic memory extraction with a GDB automation script to capture the initialized shellcode payload directly from memory at the moment execution reaches the shellcode.

---

### 2. Memory Extraction via GDB (`script.py`)
A GDB script attaches to the remote debugging target (`127.0.0.1:12345`), sets a breakpoint at `0x402495` right before the shellcode executes, reads the 512 bytes of memory from `0x22fd0f`, and saves it as `raw_bytes`.

```python
import gdb

class Breakpoint1(gdb.Breakpoint):
    def __init__(self, location):
        super(Breakpoint1, self).__init__(location, gdb.BP_BREAKPOINT)
    
    def stop(self):
        print("Breakpoint hit")
        inf = gdb.selected_inferior()
        data = inf.read_memory(0x22fd0f, 0x200).tobytes()
        print(f"{data}")
        with open("raw_bytes", "wb") as f:
            f.write(data)
        return True

gdb.execute("set pagination off")
gdb.execute("set confirm off")
gdb.execute("target remote 127.0.0.1:12345")
gdb.execute("handle SIGSEGV pass noprint nostop")
br = Breakpoint1(f"*{0x402495:#x}")

gdb.execute("continue")
print("end of script")
```

---

## 🔬 Multi-Layer Shellcode Decryption Breakdown

Disassembly of `raw_bytes` reveals a nested **"Matryoshka / Russian Doll"** decryption routine. Each stage retrieves its own address using a `call $+5` / `mov esi, [esp]` GetPC sequence, XOR-decrypts the subsequent buffer, and jumps over an embedded ASCII message straight into the newly decoded stage.

```
+-------------------------------------------------------------------------+
| Layer 1: Single-Byte XOR (Key: 0x66)                                    |
|   -> Embedded String: "and so it begins"                                |
+-------------------------------------------------------------------------+
                                    |
                                    v
+-------------------------------------------------------------------------+
| Layer 2: Repeating Key XOR (Key: "nopasaurus")                          |
|   -> Embedded String: "get ready to get nop'ed so damn hard in the ...  |
+-------------------------------------------------------------------------+
                                    |
                                    v
+-------------------------------------------------------------------------+
| Layer 3: 4-Byte DWORD XOR (Key: 0x476c4f62 / "bOlG")                    |
|   -> Decodes Layer 4 Setup & Key Push                                   |
+-------------------------------------------------------------------------+
                                    |
                                    v
+-------------------------------------------------------------------------+
| Layer 4: Repeating Key XOR (Key: "omg is it almost over?!?")            |
|   -> Embedded String: "such.5h311010101@flare-on.com"  <-- FLAG!        |
+-------------------------------------------------------------------------+
                                    |
                                    v
+-------------------------------------------------------------------------+
| Layer 5 & Final Payload: (Key: "aaaaaand i'm spent")                    |
|   -> PEB Traversal -> Resolves FatalAppExitA -> " BrokenByte"           |
+-------------------------------------------------------------------------+
```

### Stage 1: Single-Byte XOR (`0x00` – `0x20`)
* **Routine**:
  ```assembly
  0:  call 0x5
  5:  mov  esi, [esp]          ; ESI = 0x5
  8:  add  esi, 0x1c           ; ESI = 0x21
  b:  mov  ecx, 0x1df          ; Count = 479 bytes
  10: cmp  ecx, 0
  13: je   0x1c
  15: xor  byte ptr [esi], 0x66 ; XOR with 0x66
  18: inc  esi
  19: dec  ecx
  1a: jmp  0x10
  1c: jmp  0x31                ; Jumps over decoded string at 0x21..0x30
  ```
* **Key**: `0x66`
* **Range**: `0x21` to `0x200`
* **Revealed String (0x21..0x30)**: `"and so it begins"`
* **Output**: `l1`

---

### Stage 2: Repeating String XOR (`0x31` – `0x73`)
* **Routine**:
  Pushes three DWORDs to the stack:
  * `push 0x00007375` (`"us\0\0"`)
  * `push 0x72756173` (`"saur"`)
  * `push 0x61706f6e` (`"nopa"`)
  
  This forms the 10-byte key `"nopasaurus"` on the stack. The loop then XOR-decrypts from offset `0x74` to `0x200` using this key, then jumps to `0xa5`.
* **Key**: `b"nopasaurus"` (10 bytes)
* **Range**: `0x74` to `0x200`
* **Revealed String (0x74..0xa4)**: `"get ready to get nop'ed so damn hard in the paint"`
* **Output**: `l2`

---

### Stage 3: DWORD XOR (`0xa5` – `0xc7`)
* **Routine**:
  Executes a DWORD-sized XOR loop (`xor dword ptr [esi], 0x476c4f62`) starting at offset `0xc8` for `0x138` bytes (up to `0x200`).
* **Key**: `0x476c4f62` (little-endian ASCII `"bOlG"`)
* **Range**: `0xc8` to `0x200`
* **Output**: `l3`

---

### Stage 4: Repeating String XOR & Flag Extraction (`0xd8` – `0x146`)
* **Routine**:
  Pushes 6 DWORDs onto the stack:
  * `0x3f213f72` (`"r?!?"`)
  * `0x65766f20` (`" ove"`)
  * `0x74736f6d` (`"most"`)
  * `0x6c612074` (`"t al"`)
  * `0x69207369` (`"is i"`)
  * `0x20676d6f` (`"omg "`)
  
  Constructs the 24-byte key `"omg is it almost over?!?"`.
  Decrypts from offset `0x12a` to `0x200`. Right at offset `0x12a`, the decoded bytes reveal the challenge flag.
* **Key**: `b"omg is it almost over?!?"` (24 bytes)
* **Range**: `0x12a` to `0x200`
* **Output**: `l4`

---

### Stage 5 & Final Payload (`0x147` – `0x1ff`) *(Deep Dive)*
* Decrypts the remaining bytes using key `"aaaaaand i'm spent"`.
* The resulting shellcode:
  1. Traverses the PEB via `fs:[0x30]` -> `PEB_LDR_DATA` -> `InInitializationOrderModuleList`.
  2. Finds `kernel32.dll` by scanning for `'3'` in `[esi + 0x0c]`.
  3. Traverses the Export Directory to locate `FatalAppExitA`.
  4. Calls `FatalAppExitA(0, " BrokenByte")` to display an error dialog and exit.

---

## 🛠️ The Solver Pipeline

### `decode.py`
Automates the multi-layer progressive decryption and extracts the flag from `raw_bytes`:

```python
import struct

def layer1():
    data = open("raw_bytes", "rb").read()
    prefix = data[:0x21]
    decoded_bytes = bytes(b ^ 0x66 for b in data[0x21:0x21+0x1df])
    suffix = data[0x21+0x1df:]
    final = prefix + decoded_bytes + suffix
    open("l1", "wb").write(final)

def layer2():
    data = open("l1", "rb").read()
    key = b"nopasaurus"
    decoded_array = bytearray(data)
    for i in range(0x74, 0x200):
        decoded_array[i] ^= key[(i - 0x74) % len(key)]
    open("l2", "wb").write(decoded_array)

def layer3():
    data = open("l2", "rb").read()
    key = struct.pack('<I', 0x476c4f62)
    decoded_array = bytearray(data)
    for i in range(0xc8, 0x200, 4):
        for j in range(4):
            if i + j < 0x200:
                decoded_array[i+j] ^= key[j]
    open("l3", "wb").write(decoded_array)

def layer4():
    data = open("l3", "rb").read()
    key = struct.pack('<6I', 0x20676d6f, 0x69207369, 0x6c612074, 0x74736f6d, 0x65766f20, 0x3f213f72)
    decoded_array = bytearray(data)
    for i in range(0x12a, 0x200):
        decoded_array[i] ^= key[(i - 0x12a) % len(key)]
    open("l4", "wb").write(decoded_array)
    flag = decoded_array[0x12a:0x12a+0x1d]
    return bytes(flag)

if __name__ == "__main__":
    layer1()
    layer2()
    layer3()
    flag = layer4()
    print(f"FLAG: {flag.decode('utf-8')}")
```

---

## 🚀 Execution & Result

```bash
# 1. Extract raw shellcode from memory using GDB
gdb -x script.py

# 2. Run the multi-layer decoder
python3 decode.py
```

---

## 💡 Key Takeaways

1. **Dynamic Memory Extraction over Static Deobfuscation**: When an executable unpacks or builds code dynamically in memory, setting a debugger breakpoint right before execution (`0x402495`) allows dumping the clean payload directly, bypassing initial packer routines.
2. **Identifying Position-Independent Code (PIC)**: Standard x86 shellcodes calculate delta offsets relative to the instruction pointer using `call $+5; pop reg` or `call $+5; mov reg, [esp]`.
3. **Multi-Stage Self-Modifying Encodings**: Decryptors that unpack themselves in cascading layers ("Matryoshka" style) often embed strings or markers between the decryptor loop and the jump target.
