from aioquic.asyncio import QuicConnectionProtocol, serve
from aioquic.h3.connection import H3_ALPN, H3Connection
from aioquic.h3.events import DataReceived, HeadersReceived, H3Event
from aioquic.quic.configuration import QuicConfiguration
from aioquic.quic.events import ProtocolNegotiated
from http.server import BaseHTTPRequestHandler, HTTPSServer
from urllib.parse import urlparse
import asyncio
import hashlib
import threading

PORT = 4433
HOST = "0.0.0.0"


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body=b"", content_type="text/html"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Alt-Svc", 'h3=":4433"')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlparse(self.path)

        if url.path == "/":
            self._send(200)

        elif url.path == "/proto":
            self._send(200, body=(self.request_version).encode(), content_type="text/plain")

        else:
            self._send(404)


class H3Protocol(QuicConnectionProtocol):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.http = None
        self.requests = {} 

    def quic_event_received(self, event):
        if isinstance(event, ProtocolNegotiated) and event.alpn_protocol in H3_ALPN:
            self.http = H3Connection(self._quic)

        if self.http is not None:
            for h3_event in self.http.handle_event(event):
                self.h3_event_received(h3_event)

    def h3_event_received(self, event: H3Event):
        if isinstance(event, HeadersReceived):
            headers = dict(event.headers)
            self.requests[event.stream_id] = {
                "method": headers[b":method"].decode(),
                "path": headers[b":path"].decode(),
                "body": b"",
            }

        elif isinstance(event, DataReceived):
            self.requests[event.stream_id]["body"] += event.data

        else:
            return

        if event.stream_ended:
            self.respond(event.stream_id)

    def respond(self, stream_id):
        req = self.requests.pop(stream_id)
        status = 200
        body = b""

        if req["path"] == "/":
            pass
        elif req["path"] == "/proto":
            body = b"HTTP/3"
        elif req["path"] == "/hash" and req["method"] == "POST":
            body = hashlib.sha256(req["body"]).hexdigest().encode()
        else:
            status = 404

        self.http.send_headers(stream_id, [
            (b":status", str(status).encode()),
            (b"content-type", b"text/plain"),
            (b"content-length", str(len(body)).encode()),
        ])
        self.http.send_data(stream_id, body, end_stream=True)
        self.transmit()


async def main():
    config = QuicConfiguration(is_client=False, alpn_protocols=H3_ALPN)
    config.load_cert_chain("server.crt", "server.key")
    await serve(HOST, PORT, configuration=config, create_protocol=H3Protocol)
    await asyncio.Future()  


if __name__ == "__main__":
    https_server = HTTPSServer((HOST, PORT), Handler, certfile="server.crt", keyfile="server.key")
    threading.Thread(target=https_server.serve_forever, daemon=True).start()
    asyncio.run(main())