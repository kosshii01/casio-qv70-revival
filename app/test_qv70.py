"""Offline tests; no camera or personal photos required."""
import io
import struct
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from qv70_studio import QV, ProtocolError, reconstruct, save_picture, make_batch, read_local


class SerialFake:
    def __init__(self, response):
        self.input = io.BytesIO(response)
        self.written = bytearray()
        self.closed = False
    def read(self, n):
        return self.input.read(n)
    def write(self, b):
        self.written.extend(b)
        return len(b)
    def close(self):
        self.closed = True


def packet(data, end=0x17):
    info = len(data).to_bytes(2, 'big') + data + bytes([end])
    return b'\x02' + info + bytes([(~sum(info)) & 255])


class TestQV(unittest.TestCase):
    def test_read(self):
        original = bytes(range(256)) * 2 + b'last'
        response = b'\x06\x62\x03\x06\x79\x06\x6f\x06\x6b'
        response += b''.join(packet(original[i:i+128]) for i in range(0, len(original), 128))
        response += packet(b'', 3)
        fake = SerialFake(response)
        with QV(serial_obj=fake) as camera:
            self.assertEqual(camera.count(), 3)
            self.assertEqual(camera.picture(1), original)
        self.assertEqual(fake.written, bytes.fromhex('054d5006054441010605444c06054d470612') + b'\x06'*6)
        self.assertTrue(fake.closed)
    def test_bad_checksum(self):
        fake = SerialFake(bytes.fromhex('0679066f066b') + packet(b'abc')[:-1] + b'\x00')
        with QV(serial_obj=fake) as camera:
            with self.assertRaises(ProtocolError):
                camera.picture(1)
        self.assertEqual(fake.written[-1], 0x12)
    def test_timeout(self):
        with QV(serial_obj=SerialFake(b'\x06')) as camera:
            with self.assertRaises(ProtocolError):
                camera.count()
    def test_read_only(self):
        fake = SerialFake(b'')
        with QV(serial_obj=fake) as camera:
            with self.assertRaises(ValueError):
                camera.command(b'DF')
        self.assertEqual(fake.written, b'')
    def test_invalid_raw(self):
        with self.assertRaises(ValueError):
            reconstruct(b'')
        with self.assertRaises(ValueError):
            reconstruct(b'\x00'*137)
    def test_batch_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertNotEqual(make_batch(d), make_batch(d))
    def test_raw_preserved_on_invalid_image(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                save_picture(d, "bad", b'bad')
            self.assertEqual((Path(d)/'bad.bin').read_bytes(), b'bad')

if __name__ == '__main__':
    unittest.main()
