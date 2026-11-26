# 🚩 CTF Reverse Engineering Writeup: `rev_challenge_1.exe`

A complete walkthrough and solution for the **`rev_challenge_1.exe`** reverse engineering challenge. 

---

## 📋 Overview

| Attribute | Details |
| :--- | :--- |
| **Category** | Reverse Engineering (CrackMe / CTF) |
| **Target Binary** | `rev_challenge_1.exe` |
| **Architecture** | x86 / PE32 GUI Executable (.NET Framework CLR Assembly) |
| **Runtime** | Windows Forms (`System.Windows.Forms`) |
| **Tools Used** | Ghidra, ILSpy, Python 3 |
| **Technique** | .NET Decompilation, Resource Extraction, Nibble Swapping, Single-Byte XOR |

---

## 🔍 Initial Triage & Static Analysis

### 1. File & Header Inspection
Initial inspection in PE analyzers and Ghidra revealed:
* **Entry Point (`0x0041EDEE`)**: Immediately transfers execution via an indirect jump (`JMP dword ptr [0x00402000]`) to `mscoree.dll!_CorExeMain`.
* **CLI Headers & Metadata Streams**: Present at `0x0041D924` containing standard .NET metadata streams:
  * `#~` (Metadata tables)
  * `#Strings` (Type, method, and field names)
  * `#US` (User-defined string literals)
  * `#Blob` / `#GUID`

Because this is a compiled **Common Intermediate Language (CIL/MSIL)** .NET assembly rather than native x86 machine code, native decompilers produce convoluted pseudo-code. The optimal tool for reversing this binary is a specialized .NET decompiler such as **ILSpy** or **dnSpy**.

---

## 🔬 Decompilation via ILSpy

Opening `rev_challenge_1.exe` in **ILSpy** reconstituted the high-level C# Windows Forms codebase:

### Target Form & Entry
* The main entry point instantiates `Form1`.
* `Form1` contains UI components including an input button wired to `btnDecode_Click(object sender, EventArgs e)`.

### Embedded Resources
The assembly embeds multiple compiled resources:
* `bob_ross` & `bob_roge`: Standard JPEG image assets.
* `dat_secret`: A raw binary blob containing the encrypted payload.

### The Decoding Scheme
Inspecting `btnDecode_Click` revealed that the program loads the raw bytes from the embedded resource `dat_secret` and passes each byte through an arithmetic/logical transformation:

1. **Nibble Swap (4-bit bitwise rotation)**:
   $$\text{swapped} = (b \gg 4) \mid ((b \ll 4) \ \& \ \text{0xF0})$$
   The upper 4 bits and lower 4 bits of each byte are swapped.
2. **Single-Byte XOR Decryption**:
   $$\text{decoded} = \text{swapped} \oplus \text{0x29}$$
   The nibble-swapped byte is XORed with the constant key `0x29` (`41` decimal).

---

## 🛠️ The Solver Script

To recover the flag without relying on the GUI application, we extract `dat_secret` and reverse the transformation with a clean Python decoder.

### `solve.py`

```python
#!/usr/bin/env python3
"""
Solver for rev_challenge_1.exe
Reverses the 4-bit nibble swap and 0x29 XOR scheme applied to 'dat_secret'.
"""

```python
f = open("dat_secret", "rb")
output = open("solution.txt", "w")
#print(f)
bytes = f.read()
for byte in bytes:
    #print(f"{byte:02x}")
    decoded = ((byte >> 4) | ((byte << 4) & 0xf0)) ^ 0x29
    #print(hex(decoded))
    #print(chr(decoded))
    output.write(chr(decoded))
f.close()
output.close()
```

---

## 🚀 Execution & Result

```bash
# 1. Place the extracted 'dat_secret' in the directory
# 2. Run the decoder
python3 solve.py

# Flag is saved in solution.txt file
```

---

## 💡 Key Takeaways

1. **Spotting .NET PE Binaries Quickly**: Look for imports of `mscoree.dll!_CorExeMain` and presence of the `IMAGE_COR20_HEADER` in PE directory entry 14.
2. **Use the Right Tooling**: While Ghidra is great for native reverse engineering, managed assemblies (.NET / Java / Android DEX) decompile cleanly back to near-original source code using ILSpy, dnSpy, or Jadx.
3. **Common Bitwise Cryptography**: Nibble rotation (`rol 4` / nibble swap) combined with single-byte XOR is a common lightweight obfuscation technique in crackmes.
