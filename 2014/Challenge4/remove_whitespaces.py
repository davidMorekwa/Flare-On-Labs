with open("out.bin", "r", encoding='ascii') as f_in:
    cleaned = "".join(f_in.read().split())
with open("cleaned_out.bin","w", encoding='ascii') as f_out:
    f_out.write(cleaned)
