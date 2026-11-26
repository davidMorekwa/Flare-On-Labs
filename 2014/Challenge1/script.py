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
