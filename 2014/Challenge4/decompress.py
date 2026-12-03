import zlib
with open("obj6.bin", "rb") as f:
    compressed_data = f.read()
decompressed_data = zlib.decompress(compressed_data)
with open("out.bin", "wb") as out_f:
    out_f.write(decompressed_data)
