import json
import struct

RECORD = struct.Struct("<Iq?")


def encode_binary(records):
    buffer = bytearray(len(records) * RECORD.size)
    for index, record in enumerate(records):
        RECORD.pack_into(buffer, index * RECORD.size, *record)
    return bytes(buffer)


def decode_binary(payload):
    return list(RECORD.iter_unpack(payload))


def measure(emit, variant):
    records = [(i, i * 1237 - 50_000, i % 2 == 0) for i in range(10_000)]

    def encode_json():
        return json.dumps(records, separators=(",", ":")).encode("utf-8")

    def decode_json():
        return [tuple(record) for record in json.loads(json_payload)]

    json_payload = encode_json()
    binary = encode_binary(records)
    assert decode_binary(binary) == decode_json() == records
    emit("python/10000/encode/json", encode_json, len(json_payload))
    emit("python/10000/encode/binary", lambda: encode_binary(records), len(binary))
    emit("python/10000/decode/json", decode_json, len(json_payload))
    emit("python/10000/decode/binary", lambda: decode_binary(binary), len(binary))
