"""
Optional tamper-evident logger adapted from SecureExperimentLogger (Elenore).
Only used if DETECTREPLICA_SECURE_LOG_DIR and DETECTREPLICA_SECURE_LOG_KEY are set.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterator, Optional

from cryptography.hazmat.primitives.ciphers.aead import AESGCM, ChaCha20Poly1305


class SecureLoggerInitializationError(RuntimeError):
    """Raised when the secure logger cannot be initialized."""


class SecureLoggerTamperDetected(RuntimeError):
    """Raised when tamper detection logic is triggered."""


@dataclass
class SecureExperimentLogger:
    """Defense-grade secure logger with chained integrity and optional dual cipher."""

    log_dir: Path
    master_key: bytes
    system_id: str
    fail_closed: bool = True
    use_dual_cipher: bool = True
    _state_file: Path = field(init=False)
    _aes: AESGCM = field(init=False)
    _chacha: Optional[ChaCha20Poly1305] = field(init=False, default=None)
    _hmac_key: bytes = field(init=False)
    _chain_hash: str = field(init=False)
    _sequence: int = field(init=False)

    LOG_VERSION = "2.0"
    NONCE_SIZE = 12

    def __post_init__(self) -> None:
        if not isinstance(self.master_key, (bytes, bytearray)) or len(self.master_key) < 32:
            raise SecureLoggerInitializationError("Master key must be at least 256 bits")
        self.log_dir = Path(self.log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self._state_file = self.log_dir / "logger_state.json"
        self._derive_material()
        self._load_state()

    def _derive_material(self) -> None:
        digest = hashlib.sha512(self.master_key).digest()
        aes_key = digest[:32]
        hmac_key = digest[32:]
        self._aes = AESGCM(aes_key)
        self._hmac_key = hmac_key
        if self.use_dual_cipher:
            self._chacha = ChaCha20Poly1305(hashlib.sha3_512(self.master_key).digest()[:32])

    def _load_state(self) -> None:
        if self._state_file.exists():
            data = json.loads(self._state_file.read_text(encoding="utf-8"))
            self._sequence = data.get("sequence", 0)
            self._chain_hash = data.get("chain_hash", "0" * 128)
        else:
            self._sequence = 0
            self._chain_hash = "0" * 128
            self._persist_state()

    def _persist_state(self) -> None:
        payload = {
            "sequence": self._sequence,
            "chain_hash": self._chain_hash,
            "version": self.LOG_VERSION,
            "system_id": self.system_id,
            "updated_at": time.time(),
        }
        tmp_path = self._state_file.with_suffix(".tmp")
        tmp_path.write_text(json.dumps(payload, sort_keys=True), encoding="utf-8")
        tmp_path.replace(self._state_file)

    def log_event(self, event: str, payload: Dict, *, severity: str = "INFO", metadata: Optional[Dict] = None) -> Path:
        metadata = metadata or {}
        timestamp = time.time()
        next_seq = self._sequence + 1
        entry = {
            "version": self.LOG_VERSION,
            "system_id": self.system_id,
            "sequence": next_seq,
            "timestamp": timestamp,
            "event": event,
            "severity": severity,
            "payload": payload,
            "metadata": metadata,
        }
        canonical = json.dumps(entry, separators=(",", ":"), sort_keys=True).encode("utf-8")
        sha512_hex = hashlib.sha512(canonical).hexdigest()
        sha3_hex = hashlib.sha3_512(canonical).hexdigest()
        mac = hmac.new(self._hmac_key, canonical + self._chain_hash.encode(), hashlib.sha512).hexdigest()
        record = {
            "entry": entry,
            "sha512": sha512_hex,
            "sha3_512": sha3_hex,
            "prev_chain": self._chain_hash,
            "hmac_sha512": mac,
        }
        blob = json.dumps(record, separators=(",", ":"), sort_keys=True).encode("utf-8")
        nonce = secrets.token_bytes(self.NONCE_SIZE)
        ciphertext = self._aes.encrypt(nonce, blob, associated_data=self._chain_hash.encode())
        if self._chacha is not None:
            extra_nonce = secrets.token_bytes(12)
            layered = self._chacha.encrypt(extra_nonce, ciphertext, nonce)
        else:
            extra_nonce = None
            layered = ciphertext
        payload_obj = {
            "nonce": base64.b64encode(nonce).decode(),
            "ciphertext": base64.b64encode(layered).decode(),
            "extra_nonce": base64.b64encode(extra_nonce).decode() if extra_nonce else None,
            "created_at": timestamp,
        }
        file_name = f"{int(timestamp)}_{next_seq:016d}.elog"
        path = self.log_dir / file_name
        tmp_path = path.with_suffix(".tmp")
        tmp_path.write_text(json.dumps(payload_obj, sort_keys=True), encoding="utf-8")
        tmp_path.replace(path)
        self._sequence = next_seq
        self._chain_hash = hashlib.sha512(ciphertext).hexdigest()
        self._persist_state()
        self._write_red_wax_manifest()
        return path

    def iter_decrypted(self) -> Iterator[Dict]:
        chain = "0" * 128
        for file in sorted(self.log_dir.glob("*.elog")):
            payload_obj = json.loads(file.read_text(encoding="utf-8"))
            nonce = base64.b64decode(payload_obj["nonce"])
            layered = base64.b64decode(payload_obj["ciphertext"])
            extra_nonce_b64 = payload_obj.get("extra_nonce")
            if extra_nonce_b64 and self._chacha is None:
                raise SecureLoggerTamperDetected("ChaCha layer expected but unavailable")
            if extra_nonce_b64:
                extra_nonce = base64.b64decode(extra_nonce_b64)
                ciphertext = self._chacha.decrypt(extra_nonce, layered, nonce)
            else:
                ciphertext = layered
            blob = self._aes.decrypt(nonce, ciphertext, associated_data=chain.encode())
            record = json.loads(blob.decode("utf-8"))
            canonical = json.dumps(record["entry"], separators=(",", ":"), sort_keys=True).encode()
            expected_mac = hmac.new(self._hmac_key, canonical + record["prev_chain"].encode(), hashlib.sha512).hexdigest()
            if not hmac.compare_digest(expected_mac, record["hmac_sha512"]):
                self._handle_tamper("HMAC mismatch during verification")
            if record["prev_chain"] != chain:
                self._handle_tamper("Chain hash mismatch")
            chain = hashlib.sha512(ciphertext).hexdigest()
            yield record

    def verify_integrity(self) -> bool:
        try:
            for _ in self.iter_decrypted():
                continue
            return True
        except SecureLoggerTamperDetected:
            if self.fail_closed:
                raise
            return False

    def _handle_tamper(self, reason: str) -> None:
        if self.fail_closed:
            self.trigger_kamikaze(reason)
            raise SecureLoggerTamperDetected(reason)
        raise SecureLoggerTamperDetected(reason)

    def trigger_kamikaze(self, reason: str) -> None:
        marker = self.log_dir / "KAMIKAZE.TRIPPED"
        marker.write_text(reason, encoding="utf-8")
        for file in self.log_dir.glob("*.elog"):
            self._secure_delete(file)
        if self._state_file.exists():
            self._secure_delete(self._state_file)
        manifest = self.log_dir / "RED_WAX.MANIFEST"
        manifest.unlink(missing_ok=True)

    @staticmethod
    def _secure_delete(path: Path) -> None:
        try:
            size = path.stat().st_size
        except FileNotFoundError:
            return
        with open(path, "r+b") as stream:
            stream.write(os.urandom(size))
            stream.flush()
            os.fsync(stream.fileno())
        path.unlink(missing_ok=True)

    def _write_red_wax_manifest(self) -> None:
        filenames = sorted(f.name for f in self.log_dir.glob("*.elog"))
        manifest_payload = {
            "version": self.LOG_VERSION,
            "system_id": self.system_id,
            "sequence": self._sequence,
            "chain_tip": self._chain_hash,
            "files": filenames,
            "updated_at": time.time(),
        }
        canonical = json.dumps(manifest_payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
        signature = hmac.new(self._hmac_key, canonical, hashlib.sha512).hexdigest()
        manifest_payload["hmac_sha512"] = signature
        manifest_path = self.log_dir / "RED_WAX.MANIFEST"
        tmp_path = manifest_path.with_suffix(".tmp")
        tmp_path.write_text(json.dumps(manifest_payload, sort_keys=True), encoding="utf-8")
        tmp_path.replace(manifest_path)


_secure_logger: Optional[SecureExperimentLogger] = None


def _decode_key(raw: str) -> bytes:
    try:
        return base64.b64decode(raw)
    except Exception:
        pass
    try:
        return bytes.fromhex(raw)
    except Exception:
        return raw.encode()


def get_secure_logger() -> Optional[SecureExperimentLogger]:
    global _secure_logger
    if _secure_logger is not None:
        return _secure_logger
    log_dir = os.environ.get("DETECTREPLICA_SECURE_LOG_DIR")
    key_raw = os.environ.get("DETECTREPLICA_SECURE_LOG_KEY")
    system_id = os.environ.get("DETECTREPLICA_SYSTEM_ID", "detectreplica")
    if not log_dir or not key_raw:
        return None
    key = _decode_key(key_raw)
    if len(key) < 32:
        raise SecureLoggerInitializationError("Secure log key must be at least 32 bytes")
    _secure_logger = SecureExperimentLogger(
        log_dir=Path(log_dir),
        master_key=key,
        system_id=system_id,
        fail_closed=False,
        use_dual_cipher=True,
    )
    return _secure_logger


__all__ = [
    "SecureExperimentLogger",
    "SecureLoggerInitializationError",
    "SecureLoggerTamperDetected",
    "get_secure_logger",
]
