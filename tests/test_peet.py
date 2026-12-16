import json

import pytest

from requests_utls import InvalidRequestError, Profile, _native


@pytest.fixture
def capture():
    return {"tls": {"extensions": [
        {
            "name": "extensionEncryptedClientHello (boringssl) (65037)",
            "type": "outer (0)",
            "kdf": "HKDF-SHA256 (1)",
            "aead": "AES-128-GCM (1)",
            "config_id": 12,
            "enc": "ab" * 32,
            "payload_length": 144,
        },
        {"name": "trust_anchors (51764)", "trust_anchors": ["44947.2.1", "52580.200109.1.7"]},
    ]}}


@pytest.fixture
def calls(monkeypatch):
    calls = []

    class LegacyEngine:
        def call(self, symbol, data, size, opaque):
            assert symbol == "ruts_profile_import" and size == len(data)
            calls.append((json.loads(data), opaque))
            if len(calls) == 1:
                return 3, 0, json.dumps({"message": 'peet import: tls.extensions[0]: json: unknown field "type"'})
            return 0, 0, b'{"tls":{"extensions":[{"type":"grease_ech","payload_lengths":[128]}]}}'

    monkeypatch.setattr(_native, "get_native", lambda path: LegacyEngine())
    return calls


def test_structured_peet_legacy_engine(capture, calls):
    profile = Profile.from_peet(capture, allow_opaque=True).to_dict()
    assert profile["tls"]["extensions"][0]["payload_lengths"] == [128, 160, 192, 224]
    assert calls[0] == (capture, 1)
    retry, opaque = calls[1]
    assert opaque == 1
    ech, anchors = retry["tls"]["extensions"]
    assert ech["data"] == "0000010001000020" + "00" * 32 + "0090" + "00" * 144
    assert anchors["data"] == "000f0582df13020108839a648c9b2d0107"


@pytest.mark.parametrize("index,key,value", [
    (0, "type", "inner (1)"), (0, "payload_length", 16), (0, "enc", "aa"),
    (0, "data", "00"), (0, "config_id", 256), (0, "aead", "bad"),
    (1, "trust_anchors", ["1..2"]), (1, "trust_anchors", ["1." * 255 + "1"]),
    (1, "data", "0000"),
])
def test_malformed_extensions_are_rejected(capture, calls, index, key, value):
    capture["tls"]["extensions"][index][key] = value
    with pytest.raises(InvalidRequestError):
        Profile.from_peet(capture, allow_opaque=True)
    assert len(calls) == 1


def test_peet_direct_import_only(monkeypatch):
    original = {"tls": {"extensions": [
        {"type": "server_name"},
        {"type": "grease_ech", "payload_lengths": [224], "ech_cipher_suites": [{"kdf_id": 1, "aead_id": 3}]},
    ]}}

    class Engine:
        def call(self, *args):
            return 0, 0, json.dumps(original)

    monkeypatch.setattr(_native, "get_native", lambda path: Engine())
    imported = Profile.from_peet({}).to_dict()
    assert Profile.from_dict(original).to_dict() == original
    original["tls"]["extensions"][1]["payload_lengths"] = [128, 160, 192, 224]
    assert imported == original


def test_no_opaque_opt_in(capture, calls):
    capture["tls"]["extensions"].pop(0)
    with pytest.raises(InvalidRequestError):
        Profile.from_peet(capture)
    assert len(calls) == 1
