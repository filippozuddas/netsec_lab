from scapy.all import rdpcap
from scapy.layers.bluetooth4LE import BTLE
from scapy.layers.bluetooth import ATT_Handle_Value_Notification

packets = rdpcap("capture-8.pcap")

values = set()

for p in packets:
    if p.haslayer(ATT_Handle_Value_Notification) and p[BTLE].access_addr == 0xE95FA455:
        att = p[ATT_Handle_Value_Notification]
            
        if att.gatt_handle == 0x30:
            values.add(att.value)

for value in sorted(values):
    print(value[2:].decode("ascii"), end="")
