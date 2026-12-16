"""Bridge structured Peet extensions to the legacy ABI 1 importer."""

import json
import re
import struct

from .exceptions import InvalidRequestError


def _suite_id(label):
    if not isinstance(label, str):
        raise ValueError
    if label.endswith(")") and "(" in label:
        label = label.rsplit("(", 1)[1][:-1]
    match = re.fullmatch(r"([0-9]+|0x[0-9a-fA-F]+)", label)
    if not match:
        raise ValueError
    value = int(match[1], 16 if match[1].startswith("0x") else 10)
    if not 1 <= value <= 3:
        raise ValueError
    return value


def _ech(ext):
    if set(ext) != {"name", "type", "kdf", "aead", "config_id", "enc", "payload_length"}:
        raise ValueError
    length, config = ext["payload_length"], ext["config_id"]
    if (
        ext["type"] != "outer (0)"
        or type(config) is not int or not 0 <= config <= 255
        or type(length) is not int or not 16 < length <= 65016
        or not re.fullmatch(r"[0-9a-fA-F]{64}", ext["enc"])
    ):
        raise ValueError
    # Only the shape is imported. Use zero placeholders for all dynamic bytes.
    header = struct.pack(">BHHBH32xH", 0, _suite_id(ext["kdf"]), _suite_id(ext["aead"]), 0, 32, length)
    return header.hex() + "00" * length


def _anchors(ext):
    if set(ext) != {"name", "trust_anchors"} or not isinstance(ext["trust_anchors"], list):
        raise ValueError
    data = bytearray()
    for oid in ext["trust_anchors"]:
        if not isinstance(oid, str) or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)*", oid):
            raise ValueError
        encoded = bytearray()
        for component in oid.split("."):
            value = int(component)
            if value.bit_length() > 64:
                raise ValueError
            digits = bytearray([value & 127])
            value >>= 7
            while value:
                digits.append(128 | (value & 127))
                value >>= 7
            encoded.extend(reversed(digits))
            if len(encoded) > 255:
                raise ValueError
        data.append(len(encoded))
        data.extend(encoded)
        if len(data) > 65533:
            raise ValueError
    return len(data).to_bytes(2, "big").hex() + data.hex()


def legacy_capture(data, allow_opaque):
    capture = json.loads(data)
    tls = capture.get("tls")
    if not isinstance(tls, dict) or not isinstance(tls.get("extensions"), list):
        return None
    extensions = tls["extensions"]
    changed = False
    for index, ext in enumerate(extensions):
        if not isinstance(ext, dict) or not isinstance(ext.get("name"), str):
            continue
        name = ext["name"]
        try:
            if name.endswith("(65037)") and "type" in ext:
                payload = _ech(ext)
            elif name.endswith("(51764)") and "trust_anchors" in ext:
                if not allow_opaque:
                    raise InvalidRequestError("peet import: trust_anchors (51764) requires allow_opaque=True")
                payload = _anchors(ext)
            else:
                continue
        except InvalidRequestError:
            raise
        except (ValueError, TypeError):
            raise InvalidRequestError(f"peet import: invalid structured tls.extensions[{index}]") from None
        extensions[index] = {"name": name, "data": payload}
        changed = True
    return json.dumps(capture, allow_nan=False).encode() if changed else None
