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
# 00 00 00 00 8b 34 24 83 c6 1c b9 df 01 00 00 83 f9 00 74 07 80 36 66 46 49 eb f4 e9 10 00 00 00 07 08 02 46 15 09 46 0f 12 46 04 03 01 0f 08 15 0e 13 15 66 66 0e 15 07 13 14 0e 08 09 16 07 ef 85 8e 66 66 66 66 ed 52 42 e5 a0 4b ef 97 e7 a7 ea 67 66 66 ef be e5 a6 6c 5f be 13 63 ef 85 e5 a5 62 5f a8 12 6e ec 75 56 70 25 20 8d 8d 8f 57 66 66 66 6f 6c 62 27 67 62 72 70 6a 35 7c 66 36 60 70 73 33 7a 7c 65 2f 6c 72 27 66 68 33 70 72 78 66 29 7e 66 67 63 33 7d 7d 35 7c 61 73 27 65 66 7a 7a 67 fd 08 09 16 07 9e 33 37 97 d5 0b b1 31 17 07 15 84 ea 14 6d 1b 89 3f 74 48 79 40 90 d2 17 96 e1 0d fd ea fa c8 7f 53 71 5a e9 ce 74 48 79 40 e1 cb ef c2 02 34 45 61 48 20 5f 3c 07 3f 0c 23 1b 3b 0d 28 05 7b 1e 3e 02 2f 09 60 1e 20 10 3e 16 7a ed ad 9c 48 79 40 71 d0 4b 76 e9 80 57 c9 86 c9 be 85 71 5a 64 c7 ac cb b9 58 48 83 0a 57 e3 a5 f9 83 73 71 b1 27 79 d0 77 7e 62 0b 3f ab 9a b2 62 52 6a 46 66 58 73 00 38 15 39 00 21 5f 25 15 24 1e 32 1e 1f 5b 70 42 7a 1a 7b 18 7e 10 75 15 60 55 3a 55 0d 60 78 17 61 4d 7c 5a 7a 46 26 40 65 0d 31 0b 6f 4b 72 09 71 52 d8 d1 e3 72 0b 2a 17 a4 30 18 dc fa 2f b6 e7 f0 94 06 16 2d 16 f2 ce a2 8a 3d 37 b8 63 21 9b df 81 ed 40 18 cc 59 03 f5 43 54 06 7c 4b 8d f8 63 e4 f2 5a 76 fa 4a e6 53 62 90 66 13 ff 0c 60 88 4d 38 ff 5e f1 77 7b 7d 40 e1 f0 8e 7b 7c 5b d4 30 39 2a 9e f6 38 49 1f f0 28 99 95 4b f2 61 db 62 d0 56 48 05 22 12 29 8a d2 45 49 20 75 0d 3f 48 ac f3 29 52 07 a3 34 bb 7f 05 98 10 58 72 c8 e6 67 9d e0 75 88 1b 66 55 73 76 24 1c 7f 19 0d 46 2f 25 35 14 8d 80 b2 2e 4b 01 80 32 1c 95 c9 00