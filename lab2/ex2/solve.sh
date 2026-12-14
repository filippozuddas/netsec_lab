#!/bin/bash
tshark -r "$1" -Y "tls.handshake.type==1" -T fields -e frame.number -e tls.handshake.extensions_server_name -e tls.handshake.ja4 >ch.tsv
JA4=$(grep syncbridge.example ch.tsv | cut -f3)
echo "netsec{$(grep "$JA4" ch.tsv | sort -n | cut -f2 | cut -d. -f1 | tr -d '\n')}"
