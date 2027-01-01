# Legacy CAVS files

## Download

Open the current CAVP page, follow its link, and keep the archive unchanged:

```bash
url='https://csrc.nist.gov/CSRC/media/Projects/Cryptographic-Algorithm-Validation-Program/documents/.../vectors.zip'
dest='tests/vectors/nist/vectors.zip'
mkdir -p "$(dirname "$dest")"
curl --fail --location --proto '=https' --tlsv1.2 --output "$dest.part" "$url"
unzip -t "$dest.part" && shasum -a 256 "$dest.part" && mv "$dest.part" "$dest"
```

Record both URLs, the date and the SHA-256. NIST publishes no signature, so the digest proves only that the file has not changed since. Archives can contain other archives; check member paths before extracting each one.

## Format

Read the README and the governing document in the archive first. The files look like INI but are not:

- `# comment` lines, `[header]` lines that set context for the following cases, and `name = value` lines.
- Values may be empty. Field names vary in case, and fields can repeat within a case.
- A word alone on a line, such as `FAIL`, carries meaning.
- `COUNT` restarts in each section, so it does not identify a case without its headers.
- Usually `.rsp` holds the cases. `.txt` can hold intermediate values or the actual vectors.

Keep the order, repeats and line numbers when parsing, and convert types afterwards. Run `scripts/check-rsp.py` with the field options that the governing document requires.

## Meaning

- Lengths are usually in bits. With `Len = 0`, the message is empty even if the file says `Msg = 00`.
- CFB1 and bit-oriented hash files need a bit-level API.
- Keep leading zeros in big-endian integers, and compare MACs at the truncated length.
- `FAIL` in an authenticated decryption case means reject and return no plaintext. In signature files `P` means accept and `F` means reject, sometimes followed by a reason.
- A DRBG case is a sequence: instantiate, optional reseed, generate, generate. Compare only the output of the **second** generate call, unless the README says otherwise.
- Tests of randomized operations supply the nonce or entropy. Inject it only through a test-only interface.
