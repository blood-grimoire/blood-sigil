# Blood Sigil — the spell

**Status:** Cast

## Purpose

The spell validates one XRPL account address per line. The spell checks the full form: the character set, the base58check checksum, the payload shape, and the X-address flag rules. The spell prints the parsed parts for a valid address. The spell prints a named failure reason for an invalid address. The spell never looks an address up. A valid verdict means the address is well-formed. A valid verdict does not mean the account exists.

## Why this spell exists

Blood Census checks an account's shape only. Census says so in its own chapter. A checksum-invalid address passes the Census shape check and earns the node's `actMalformed` answer. Sigil runs the check Census confessed it does not run. Sigil is the validation floor for addresses, as Blood Vessel is the validation floor for URLs.

## The law of this spell

Sigil never signs. Sigil never submits. The spell holds no keys. A seed string earns a refusal here, on purpose: the payload of a seed is key material, and an address spell that nods at a seed has failed its one job. The spell names that refusal `bad_shape`, with every other non-address payload.

## Stance

- **Stance:** Jailed.
- **Declared capabilities:** `std.sys.Stdio` only.
- **Enforced restriction:** the Blood compiler enforces the capability jail. The spell declares no Fs, Env, or Net service, and `main` provides none, so the compiled binary cannot read files, read the environment, or open a socket. No other mechanism restricts this spell, and none is claimed.

## Protocol

The spell reads standard input as lines. The spell tolerates one trailing carriage return per line. The spell skips empty lines. The spell prints one verdict line per input line. The spell prints one summary line last.

- `SIGIL ok=<n> invalid=<m>`
- The exit code is 0 when `invalid` is 0. The exit code is 1 otherwise.

## Formats

A valid classic address earns this line:

```
OK kind=classic address=<the line as given>
```

A valid X-address earns this line:

```
OK kind=x address=<the line as given> classic=<classic address> network=<mainnet|testnet> tag=<n|->
```

- The tag prints as a decimal integer. An absent tag prints `-`. Tag 0 is a tag: it prints `0` and stays distinct from an absent tag.
- The network comes from the X version bytes: `0x05 0x44` is mainnet, `0x04 0x93` is testnet.

An invalid address earns this line:

```
INVALID record=<n> reason=<reason>
```

The record number counts the judged lines from 1, in input order. The rejected content never prints. A valid address is public text and prints itself. A rejected line may be key material handed to the spell by accident, and key material never rides an output line, a log, or a transcript. The rule is Scent of Blood's: name the record and the reason, never the content. The SOL audit named the old echo as finding BG-04. The fix landed the same day as the audit adoption.

The checks run in this order. The first failure names the verdict.

1. `control_char` — a byte below 0x21 or equal to 0x7F anywhere in the line.
2. `bad_char` — a character outside the XRPL base58 alphabet. The alphabet is XRPL's own. A Bitcoin-alphabet string fails here or at the checksum, never silently.
3. `bad_checksum` — base58check decoding fails: a bad checksum, or an input too short to hold one. Every single-character corruption of a valid address lands here in practice; the cross-check corpus proves 196 of 196 refused.
4. `bad_x_flag` — the payload opens with an X version pair and its flag byte is 2 or more.
5. `bad_x_shape` — the payload opens with an X version pair and breaks the flag's own rule: flag 1 with fewer than 27 payload bytes, or flag 0 with fewer than 31 payload bytes, or flag 0 with a nonzero byte in the 8-byte tag field.
6. `bad_shape` — the checksum verifies and the payload is no address form: a wrong length, a wrong version byte, a seed payload, an unknown form.

## The decode path

The spell embeds the decode path of `blood-xrpl`'s `keys.blood`: base58 and base58check in the XRPL alphabet, and the X-address parts reader with the oracle's acceptance rules. The embedding follows the house pattern (Blood Gate embeds the Blood Vessel parser) so the chapter stands alone. The cross-check pins the embedded path to xrpl-py, the same oracle the package used, over a wider corpus. Flag 1 reads the tag from the low 4 bytes of the tag field and ignores every byte past them, as the oracle does. Flag 0 requires the whole tag field to stand zero.

## Limits

The spell holds the whole input in memory. The spell imposes no line-count or byte limit of its own. A caller that needs a limit runs Blood Measure over the stream first.

## Failure modes

- A malformed address is a verdict, not a crash. Every input line earns exactly one verdict line.
- The spell does no network lookup and no account-existence check. Existence is a read spell's question (Blood Census), never this spell's.
- The spell validates the two address forms the ledger uses today: classic and X. A future form earns a `bad_shape` here until this spell learns it, and the chapter will say so when it does.

## Communion battery

This spell speaks to COM-03 (destination policy) as support: an address is a destination, and this spell is the court's complete check on one. This chapter marks no COM gate passed. The battery stands 0/12 until a dedicated qualification run.
