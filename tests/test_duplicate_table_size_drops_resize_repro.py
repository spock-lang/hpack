"""
Regression test: setting Encoder.header_table_size to the same value a second
time before encode() must not clear the pending dynamic table size update
(RFC 7541 Section 4.2).
"""
from __future__ import annotations

from hpack import Decoder, Encoder


def test_duplicate_header_table_size_does_not_drop_pending_update() -> None:
    enc = Encoder()
    dec = Decoder()

    # Peer shrinks SETTINGS_HEADER_TABLE_SIZE from 4096 to 128, then repeats 128
    # before the encoder sends its next header block.
    enc.header_table_size = 128
    enc.header_table_size = 128

    dec.max_allowed_table_size = 128

    headers = [
        (":status", "200"),
        ("x-test", "value"),
    ]
    block = enc.encode(headers)

    # Decoder must receive the dynamic table size update to 128; without it,
    # decoding fails with InvalidTableSizeError ("Encoder did not shrink table
    # size to within the max").
    decoded = dec.decode(block)
    assert decoded == headers
    assert dec.header_table_size == 128
