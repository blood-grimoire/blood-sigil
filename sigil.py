#!/usr/bin/env python3
"""Blood Sigil — independent Python cross-check.

This is a second, separate implementation of the Sigil address rules,
written from the same written spec (see SPELL.md) — not a port of the
Blood source. The court's standard: both implementations run over the
same corpus and must produce byte-identical stdout and the same exit
code, or the spell does not count as verified.

The corpus has three layers:

1. The hand-listed cases in fixtures/addresses.txt — the court's known
   testnet addresses, the xrpl-py test vectors, pinned X-addresses,
   seed strings (refused as bad_shape, on purpose), checksum
   corruptions, alphabet violations, and crafted X payloads that break
   the flag rules.
2. A generated X-address grid: three classic addresses crossed with
   tags {none, 0, 1, 12345, 4294967295} and both networks, encoded by
   xrpl-py itself.
3. Generated single-character mutations: for five base addresses
   (three classic, two X), every position is replaced in turn by the
   next character of the XRPL alphabet. Every mutation must be
   refused by both implementations, and by the oracle.

A third check rides on top: for every non-empty corpus line, the
verdict kind (OK or INVALID) must agree with xrpl-py 5.2.0, the
ground-truth oracle — is_valid_classic_address or is_valid_xaddress.
One oracle quirk stands on the record: xrpl-py's is_valid_xaddress
raises IndexError on a short flag-1 payload instead of returning
False. The oracle layer treats a raise as a refusal, which is the
only reading the ledger itself would give. Needs xrpl-py on
PYTHONPATH (the user site-packages on this VM) for layers 2 and 3
and for the oracle check; judge mode needs nothing.

Usage:
    python3 sigil.py check [corpus-file]    # run both, compare, print AGREE
    python3 sigil.py judge                  # Python implementation alone (stdin)
"""

import hashlib
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BINARY = HERE / "blood_sigil"
FIXTURES = HERE / "fixtures" / "addresses.txt"

ALPHA = "rpshnaf39wBUDNEGHJKLM4PQRST7VWXYZ2bcdeCg65jkm8oFqi1tuvAxyz"
ALPHA_B = ALPHA.encode()
ALPHA_SET = set(ALPHA_B)


def _b58decode(s: bytes):
    """Plain base58 decode in the XRPL alphabet; None outside it."""
    zeros = 0
    while zeros < len(s) and s[zeros] == ALPHA_B[0]:
        zeros += 1
    n = 0
    for b in s[zeros:]:
        if b not in ALPHA_SET:
            return None
        n = n * 58 + ALPHA.index(chr(b))
    body = n.to_bytes((n.bit_length() + 7) // 8, "big") if n else b""
    return b"\x00" * zeros + body


def _b58check_encode(payload: bytes) -> bytes:
    chk = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    full = payload + chk
    zeros = 0
    while zeros < len(full) and full[zeros] == 0:
        zeros += 1
    n = int.from_bytes(full, "big")
    out = ""
    while n:
        out = ALPHA[n % 58] + out
        n //= 58
    return (ALPHA[0] * zeros + out).encode()


def _b58check_decode(s: bytes):
    full = _b58decode(s)
    if full is None or len(full) < 5:
        return None
    payload, chk = full[:-4], full[-4:]
    want = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    if chk != want:
        return None
    return payload


def verdict(line: bytes) -> bytes:
    def invalid(reason: bytes) -> bytes:
        # BG-04: a rejected line never echoes its content. The
        # run() wrapper adds the record number; the verdict itself
        # carries the reason only.
        return b"INVALID reason=" + reason

    for b in line:
        if b < 0x21 or b == 0x7F:
            return invalid(b"control_char")
    for b in line:
        if b not in ALPHA_SET:
            return invalid(b"bad_char")
    payload = _b58check_decode(line)
    if payload is None:
        return invalid(b"bad_checksum")
    if len(payload) == 21 and payload[0] == 0:
        return b"OK kind=classic address=" + line
    if len(payload) >= 23 and payload[:2] in (b"\x05\x44", b"\x04\x93"):
        flag = payload[22]
        if flag >= 2:
            return invalid(b"bad_x_flag")
        if flag == 1 and len(payload) < 27:
            return invalid(b"bad_x_shape")
        if flag == 0 and (len(payload) < 31 or any(payload[23:31])):
            return invalid(b"bad_x_shape")
        testnet = payload[:2] == b"\x04\x93"
        classic = _b58check_encode(b"\x00" + payload[2:22])
        if flag == 1:
            tag_out = str(int.from_bytes(payload[23:27], "little")).encode()
        else:
            tag_out = b"-"
        return (
            b"OK kind=x address=" + line
            + b" classic=" + classic
            + b" network=" + (b"testnet" if testnet else b"mainnet")
            + b" tag=" + tag_out
        )
    return invalid(b"bad_shape")


def run(data: bytes) -> tuple[bytes, int]:
    out = []
    ok = 0
    invalid = 0
    record = 0
    for raw in data.split(b"\n"):
        line = raw[:-1] if raw.endswith(b"\r") else raw
        if len(line) == 0:
            continue
        record += 1
        v = verdict(line)
        if v.startswith(b"OK"):
            ok += 1
            out.append(v)
        else:
            invalid += 1
            # v reads "INVALID reason=<reason>"; the report line
            # names the record and the reason, never the content.
            out.append(b"INVALID record=%d " % record + v[len(b"INVALID "):])
    out.append(b"SIGIL ok=%d invalid=%d" % (ok, invalid))
    return b"\n".join(out) + b"\n", (0 if invalid == 0 else 1)


# Cases that live only in this script: byte-level cases a text fixture
# cannot carry, plus one empty line to prove the skip.
SCRIPT_CASES = [
    b"r4p5dvZ9qg4Uy5Ct8GZFDkqmvam52rvE\x7fML",   # DEL byte -> control_char
    "r4p5dvZ9qg4Uy5Ct8GZFDkqmvam52rvEMé".encode("utf-8"),  # non-ASCII -> bad_char
    b"",
]

GRID_CLASSICS = [
    "r4p5dvZ9qg4Uy5Ct8GZFDkqmvam52rvEML",
    "rGMTQpyhaDwWTqmw4dcYHj5NPJhtWNhtRW",
    "rPieNRwRwQafVf6ctcrh4ByxskXU2NT17o",
]
GRID_TAGS = [None, 0, 1, 12345, 4294967295]

MUTATION_BASES = [
    "r4p5dvZ9qg4Uy5Ct8GZFDkqmvam52rvEML",
    "rPieNRwRwQafVf6ctcrh4ByxskXU2NT17o",
    "rGMTQpyhaDwWTqmw4dcYHj5NPJhtWNhtRW",
    "XVK2QZwgpmxgWPnuExsA1CF7cWJ4DjmNf81x2f1EuYdEqJy",
    "TVZbjtaXqBjHhozwPqKomPZ5n2ZhYqU5q6fbYA2abkeq7cp",
]


def build_corpus():
    """Returns (corpus_lines, mutation_lines). Needs xrpl-py."""
    from xrpl.core import addresscodec as ac

    lines = []
    for raw in FIXTURES.read_bytes().split(b"\n"):
        line = raw[:-1] if raw.endswith(b"\r") else raw
        if line:
            lines.append(line)
    lines.extend(SCRIPT_CASES)
    for classic in GRID_CLASSICS:
        for tag in GRID_TAGS:
            for testnet in (False, True):
                x = ac.classic_address_to_xaddress(classic, tag, testnet)
                lines.append(x.encode())
    mutation_lines = []
    for base in MUTATION_BASES:
        for i, ch in enumerate(base):
            nxt = ALPHA[(ALPHA.index(ch) + 1) % 58]
            mutation_lines.append((base[:i] + nxt + base[i + 1:]).encode())
    lines.extend(mutation_lines)
    return lines, mutation_lines


def oracle_agrees(lines) -> tuple[int, list]:
    """Every non-empty line's verdict kind must match xrpl-py's word."""
    from xrpl.core import addresscodec as ac

    def oracle_ok(s: str) -> bool:
        try:
            if ac.is_valid_classic_address(s):
                return True
        except Exception:
            pass
        try:
            if ac.is_valid_xaddress(s):
                return True
        except Exception:
            pass
        return False

    checked = 0
    failures = []
    for line in lines:
        if not line:
            continue
        mine_ok = verdict(line).startswith(b"OK")
        theirs = oracle_ok(line.decode("ascii", errors="replace"))
        checked += 1
        if mine_ok != theirs:
            failures.append((line, mine_ok, theirs))
    return checked, failures


def main() -> int:
    if len(sys.argv) >= 2 and sys.argv[1] == "judge":
        data = sys.stdin.buffer.read()
        out, code = run(data)
        sys.stdout.buffer.write(out)
        return code
    if len(sys.argv) >= 2 and sys.argv[1] == "check":
        if len(sys.argv) > 2:
            data = Path(sys.argv[2]).read_bytes()
            lines = [ln for ln in data.split(b"\n") if ln]
            mutation_lines = []
        else:
            try:
                lines, mutation_lines = build_corpus()
            except ImportError:
                print("ORACLE MISSING: xrpl-py is required for the full corpus")
                print("run with PYTHONPATH=<user site-packages> python3 sigil.py check")
                return 2
            data = b"\n".join(lines) + b"\n"
        proc = subprocess.run([str(BINARY)], input=data, capture_output=True)
        mine, my_code = run(data)
        if proc.stdout != mine or proc.returncode != my_code:
            print("DISAGREE")
            print("--- blood stdout ---")
            sys.stdout.buffer.write(proc.stdout)
            print("--- python stdout ---")
            sys.stdout.buffer.write(mine)
            print(f"--- exits: blood={proc.returncode} python={my_code}")
            return 1
        refused = sum(
            1 for ln in lines if ln and verdict(ln).startswith(b"INVALID")
        )
        nl = bytes([10])
        msg = (
            f"AGREE stdout={len(mine)}B exit={my_code} lines={mine.count(nl)}"
            f" corpus={len(lines)} refused={refused}"
        )
        if mutation_lines:
            m_refused = sum(
                1 for m in mutation_lines if verdict(m).startswith(b"INVALID")
            )
            msg += f" mutations={len(mutation_lines)} mutations_refused={m_refused}"
            print(msg)
            if m_refused != len(mutation_lines):
                print("MUTATION ACCEPTED: a corrupted address passed the check")
                return 1
        else:
            print(msg)
        if len(sys.argv) <= 2:
            checked, failures = oracle_agrees(lines)
            if failures:
                print(f"ORACLE DISAGREE on {len(failures)} of {checked} lines:")
                for line, mine_ok, theirs in failures[:10]:
                    print(f"  {line!r} mine_ok={mine_ok} oracle_ok={theirs}")
                return 1
            print(f"ORACLE AGREE on {checked} lines (xrpl-py 5.2.0)")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
