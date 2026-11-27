import struct

def layer1():
    data = open("raw_bytes", "rb").read()
    prefix = data[:0x21]
    #print(prefix)
    #encoded = data[0x21:0x21+0x1df]
    decoded_bytes = bytes(b ^ 0x66 for b in data[0x21:0x21+0x1df])
    suffix = data[0x21+0x1df:]
    final = prefix + decoded_bytes + suffix
    open("l1", "wb").write(final)

def layer2():
    data = open("l1","rb").read()
    prefix = data[:0x74]
    key = b"nopasaurus"
    encoded = data[0x74:0x74+0x18c]
    #encoded_array = bytearray(encoded)
    decoded_array = bytearray(data)
    for i in range(0x74, 0x200):
        decoded_array[i] ^= key[(i-0x74)%len(key)]
    #print(decoded_array)
    open("l2","wb").write(decoded_array)

def layer3():
    data = open("l2","rb").read()
    key = struct.pack('<I', 0x476c4f62)
    #key=b"bOlG"
    decoded_array = bytearray(data)
    for i in range(0xc8, 0x200, 4):
        for j in range(4):
            if i + j < 0x200:
                #print(f"{i}+{j}={i+j}")
                decoded_array[i+j] ^= key[j]
    open("l3", "wb").write(decoded_array)

def layer4():
    data = open("l3","rb").read()
    key=struct.pack('<6I', 0x20676d6f, 0x69207369, 0x6c612074, 0x74736f6d, 0x65766f20, 0x3f213f72)
    decoded_array = bytearray(data)
    for i in range(0x12A, 0x200):
        decoded_array[i] ^= key[(i-0x12A)%len(key)]
    open("l4", "wb").write(decoded_array)
    flag = decoded_array[0x12a:0x12a+0x20]
    return bytes(flag)

if __name__ == "__main__":
    layer1()
    layer2()
    layer3()
    flag = layer4()
    print(f"FLAG: {flag.decode('utf-8')}")
