# Hash & Crypto

Computes checksums and HMACs, and performs base64 / symmetric-cipher (AES) encode-decode helpers without external key management.

## What it does

A single `hash_crypto` tool with seven actions:

- **hash** — digest a value with md5, sha1, or sha256.
- **hmac** — keyed HMAC of a value.
- **checksum** — file checksum.
- **encrypt / decrypt** — AES symmetric encrypt/decrypt.
- **base64_encode / base64_decode** — base64 encode/decode helpers.

It provides lightweight, in-process helpers for integrity checks and simple ciphering, with no external key-management dependency.

## How to use

The agent calls `hash_crypto` with `action`, the input value/file, and the algorithm or key as needed. Use it for integrity verification, checksumming downloads, or one-off symmetric ciphering.

## Configuration

Optional dependency: `pycryptodome>=3.19` (for AES).

## Requirements

Bundled with Encre Agent; stdlib `hashlib`/`hmac`/`base64`, with `pycryptodome` installed on demand for AES.
