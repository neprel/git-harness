"""Small fixture-only WebSocket client for pinned native UDS metadata probes."""
import base64
import hashlib
import json
import os
import socket
import struct
import time
from pathlib import Path


class NativeRPC:
    def __init__(self, path):
        self.socket = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.socket.settimeout(5)
        self.socket.connect(str(path))
        self.peer = struct.unpack('3i', self.socket.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))
        key = base64.b64encode(os.urandom(16)).decode()
        self.socket.sendall(('GET /rpc HTTP/1.1\r\nHost: localhost\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: ' + key + '\r\nSec-WebSocket-Version: 13\r\n\r\n').encode())
        raw = bytearray()
        while not raw.endswith(b'\r\n\r\n'):
            raw.extend(self.socket.recv(1))
            if len(raw) > 16384:
                raise ValueError('oversized native handshake')
        lines = raw.decode().split('\r\n')
        assert lines[0].split()[1] == '101', lines
        headers = dict(line.lower().split(': ', 1) for line in lines[1:] if ': ' in line)
        expected = base64.b64encode(hashlib.sha1((key + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').encode()).digest()).decode().lower()
        assert headers['sec-websocket-accept'] == expected
        self.sequence = 0

    def send(self, value, opcode=1):
        data = value if isinstance(value, bytes) else json.dumps(value).encode()
        mask = os.urandom(4)
        length = len(data)
        size = bytes([128 | length]) if length < 126 else b'\xfe' + struct.pack('>H', length) if length < 65536 else b'\xff' + struct.pack('>Q', length)
        self.socket.sendall(bytes([128 | opcode]) + size + mask + bytes(value ^ mask[index % 4] for index, value in enumerate(data)))

    def exact(self, count):
        result = bytearray()
        while len(result) < count:
            data = self.socket.recv(count - len(result))
            if not data:
                raise ConnectionError('native socket closed')
            result.extend(data)
        return bytes(result)

    def receive(self):
        content = bytearray()
        while True:
            first, second = self.exact(2)
            assert not second & 128 and not first & 112
            length = second & 127
            if length == 126:
                length = struct.unpack('>H', self.exact(2))[0]
            elif length == 127:
                length = struct.unpack('>Q', self.exact(8))[0]
            assert length <= 8 * 1024**2
            data = self.exact(length)
            opcode = first & 15
            if opcode == 9:
                self.send(data, opcode=10)
                continue
            if opcode == 8:
                raise ConnectionError('native server sent close')
            assert opcode in {0, 1}
            content.extend(data)
            if first & 128:
                return json.loads(content)

    def request(self, method, params):
        self.sequence += 1
        sequence = self.sequence
        self.send({'id': sequence, 'method': method, 'params': params})
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            value = self.receive()
            if value.get('id') == sequence:
                return value
        raise TimeoutError('native RPC request budget')

    def close(self):
        self.socket.close()
