import re
import sys
from scapy.all import rdpcap, IP, TCP, Raw

packets = rdpcap("capture-8.pcap")

# source ports of the SYNs with the same signature as the admin's
sig = ["MSS", "NOP", "WScale", "NOP", "NOP", "Timestamp", "SAckOK", "EOL"]
ports = set()
for p in packets:
    if TCP in p and p[TCP].flags == "S":
        opts = p[TCP].options
        if (p[IP].ttl == 63 and p[TCP].window == 65535
                and ("MSS", 1400) in opts and ("WScale", 2) in opts
                and [o[0] for o in opts] == sig):
            ports.add(p[TCP].sport)

# X-Trace pieces sent from those ports
pieces = set()
for p in packets:
    if TCP in p and Raw in p and p[TCP].sport in ports:
        pieces.update(re.findall(rb"X-Trace: (\d-[0-9a-f]{6})", p[Raw].load))

print("netsec{" + "".join(x.decode()[2:] for x in sorted(pieces)) + "}")