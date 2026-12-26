<p align="center"><img src="assets/logo.png" alt="Blood Sigil" width="280"></p>

# Blood Sigil

**Status:** ✅ CAST — built and verified 2026-12-25
**Stance:** Jailed — **Capabilities:** `std.sys.Stdio` only. The compiler proves this spell cannot read files, read the environment, or touch a network. The spell holds no keys and contains no signing code path.
**Writing:** Ledger (the third writing). Sigil speaks to COM-03 (destination policy) as support: an address is a destination, and this is the court's complete check on one. No COM gate is marked passed by this chapter; the battery stands 0/12.

An XRPL address validator — the full check, not the shape check. Blood Census validates an account's shape only and says so in its chapter; a checksum-invalid address passes Census and earns the node's `actMalformed`. Sigil closes that hole: the base58check checksum must verify, the payload must carry a known address form, and an X-address must obey the flag rules. A caller pipes one address per line; Sigil prints one verdict per line. A valid address earns its form and, for an X-address, its classic address, network, and tag. An invalid address earns the named reason it failed — bad checksum, bad character, bad flag, bad shape, and the rest of the court's list. Sigil validates text. Sigil looks nothing up. A seed string is refused as `bad_shape`, on purpose: this spell validates addresses, and it does not nod at key material.

## Protocol

```
$ blood_sigil < addresses.txt
OK kind=classic address=r4p5dvZ9qg4Uy5Ct8GZFDkqmvam52rvEML
OK kind=x address=TVZbjtaXqBjHhozwPqKomPZ5n2ZhYqU5q6fbYA2abkeq7cp classic=r4p5dvZ9qg4Uy5Ct8GZFDkqmvam52rvEML network=testnet tag=12345
INVALID record=3 reason=bad_shape
SIGIL ok=2 invalid=1        # exit 0 only when invalid=0
```

A rejected line prints its record number and its reason, never its content. The third line above refused a seed string. The seed itself does not appear here, and it does not appear in the spell's output either. The SOL audit named the old echo as finding BG-04. Scent of Blood set the principle: name the record and the reason, never the content.

Verdict grammar, the full check order, and the failure reasons are specified in [SPELL.md](SPELL.md). Tag 0 is a tag: it renders `0` and stays distinct from an absent tag, which renders `-`.

## Caller

`sigil.py` is an independent Python implementation of the same written spec, plus the corpus:

- `python3 sigil.py judge` — the Python validator alone (stdin)
- `python3 sigil.py check` — runs the full corpus through both implementations and compares stdout and exit code, byte for byte; then compares the verdict kind of every judged line against xrpl-py (needs xrpl-py on `PYTHONPATH`, the user site-packages on this VM)

The corpus has three layers: the hand-listed cases in `fixtures/addresses.txt` (the court's known testnet addresses, the xrpl-py test vectors, pinned X-addresses, seeds, corruptions, crafted flag violations), a generated X-address grid (three classics × five tag forms × both networks, encoded by xrpl-py), and generated single-character mutations of five valid addresses — every position, the next alphabet character in turn.

The decode path in `main.blood` is `blood-xrpl`'s `keys.blood`, embedded so this chapter stands alone (the Gate-embeds-Vessel pattern). The cross-check pins the embedded path to the same oracle the package used, over a wider corpus, so drift cannot hide.

## Receipts (2026-12-25)

- `blood check` ok · `blood lint` 0 findings · `blood test` **8/8**
- Binary: `blood_sigil`, 197,056 bytes, native ELF
- Cross-check: **AGREE** — stdout 21,976 bytes, exit 1, over the 266-line corpus; 214 refusals, 51 passes
- Mutations: **196 generated, 196 refused** — no single-character corruption of a valid address passes this spell
- Oracle layer: **AGREE on 265 judged lines** — the verdict kind matches xrpl-py 5.2.0 (`is_valid_classic_address`, `is_valid_xaddress`) on every line

## Repair — BG-04, the rejected-content echo (2026-12-25)

The SOL audit found that a rejection line carried the rejected input. A seed supplied by accident would have printed in full, into output, logs, and transcripts. The verdict line now reads `INVALID record=<n> reason=<reason>`. The record number and the reason stand. The content does not. A Blood test holds the line: a seed-shaped input and a corrupted address both stay out of the report, by assertion.

Post-repair receipts: `blood check` ok · `blood lint` 0 findings · `blood test` **9/9** (one test added) · binary 197,376 bytes · cross-check **AGREE** — stdout 13,918 bytes over the same 266-line corpus (the echo is gone, so the output shrank), 214 refusals, 51 passes · mutations **196 generated, 196 refused** · oracle layer **AGREE on 265 judged lines**.
- One oracle quirk stands on the record: xrpl-py's `is_valid_xaddress` raises `IndexError` on a short flag-1 payload instead of returning False. The cross-check treats a raise as a refusal. Both of this spell's implementations refuse the same input cleanly and name it `bad_x_shape`.

## The law

Blood is early pre-alpha: no backward compatibility before 1.0, an ownership checker with known gaps, unaudited cryptography/TLS. Everything in this org is **laboratory work** — no keys, no payments, no production. Claims are only what the receipts show.
