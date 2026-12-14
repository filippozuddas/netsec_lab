import socket, struct, binascii

KEY = bytes.fromhex("8433dc89c21679e9d9b532")   # identified analyzing the pcap
PORT = 9101
CMD_HANDLE = 0x25
OPCODE = 0x01


def build_frame(counter, challenge):
    body = bytes([OPCODE]) + struct.pack("<H", counter) + challenge
    crc = struct.pack("<I", binascii.crc32(body) & 0xFFFFFFFF)
    return bytes(b ^ k for b, k in zip(body + crc, KEY))


srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind(("0.0.0.0", PORT))
srv.listen(1)

counter = 10000
while True:
    conn, addr = srv.accept()
    f = conn.makefile("rw")
    _, _, chall_hex = f.readline().split()  
    frame = build_frame(counter, bytes.fromhex(chall_hex))
    f.write(f"WRITE 0x{CMD_HANDLE:04x} {frame.hex()}\n")
    f.flush()
    print(f.readline().strip())  
    conn.close()
    counter += 1

