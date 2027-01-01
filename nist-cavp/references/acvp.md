# Live ACVTS sessions

- **Demo** is free practice. Data can disappear, and results give no certificate.
- **Production** is open only to accredited labs (NVLAP CST, or 17ACVT scope). See the [access procedure](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/how-to-access-acvts).

Both use protocol 1.0, described in the [base protocol](https://pages.nist.gov/ACVP/draft-fussell-acvp-spec.html). Despite its URL, the page is titled `draft-ietf-acvp-spec-01` and is a NIST-hosted work in progress, not an IETF standard. Protocol version, draft name and algorithm revision are three separate things.

## Exchange

1. Log in, and register only capabilities you implement, with their prerequisites.
2. Create a session and fetch each vector set: `GET /testSessions/{session}/vectorSets/{vectorSet}`.
3. Run every case with the local implementation. The server creates and grades vectors; it never runs your code.
4. Send one response per `vsId`, with the same ID hierarchy: `POST /testSessions/{session}/vectorSets/{vectorSet}/results`.
5. Read the session's disposition.

Response shapes differ per algorithm. MCT returns `resultsArray`, and DRBG and KAS use ordered steps, so do not assume `{tcId, result}`.

## Diagnostics for sample sessions only

With `isSample: true`, the vector-set URL also offers:

- `/expected`: the correct answers.
- `/results`: failing cases. Send `showExpected: true` with the submission to see expected and provided values.
- `/internalProjection`: the server's own definition, not the prompt.

These do not exist for a non-sample session. Do not build a client that needs them.

Client keys, certificates, JWTs and login seeds are secrets. Redact them, and remember that saved session files contain a JWT.
