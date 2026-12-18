# FIPS build, operation approval, and validation authority

v5.18.0 sources: [FIPS.md](https://github.com/aws/aws-lc/blob/v5.18.0/crypto/fipsmodule/FIPS.md), [VERSIONING.md](https://github.com/aws/aws-lc/blob/v5.18.0/VERSIONING.md), [CMake](https://github.com/aws/aws-lc/blob/v5.18.0/CMakeLists.txt), [service indicator header](https://github.com/aws/aws-lc/blob/v5.18.0/include/openssl/service_indicator.h). Validation-dependent deployment uses the module branch and applicable security policy, not mainline examples.

## 1. Match the authority before building

1. IDENTIFY whether the request means a development FIPS-enabled build, runtime approved-service enforcement, or deployment under a particular CMVP validation. Record separate evidence for each.
2. Validation-dependent -> select the exact module/version and static/dynamic form, retrieve its current [CMVP certificate](https://csrc.nist.gov/projects/cryptographic-module-validation-program/validated-modules/search) and security policy, and map requirements to source revision, operational environment, compiler/toolchain, installation, initialization, entropy, algorithms, parameters, and operating procedures.
3. AWS-LC 4 examples: [#5595 dynamic](https://csrc.nist.gov/projects/cryptographic-module-validation-program/certificate/5595) vs [#5596 static](https://csrc.nist.gov/projects/cryptographic-module-validation-program/certificate/5596); approved mode and policy §11.1 apply. AWS documents update-stream coverage on dedicated FIPS 2.x/3.x/4.x branches; verify the selected revision's coverage and policy with the deployment owner. A mainline 5.x build does not inherit these certificates.
4. Keep CAVP/ACVP algorithm test results, CMVP module validation, and formal-verification claims distinct. A successful mainline `-DFIPS=1` build or known-answer test does not establish any deployment's certification/compliance. Resolve unsupported deployment claims with the policy owner/compliance specialist rather than asserting a match.

DONE: the requested claim and, when needed, certificate/security-policy/source/environment correspondence are recorded. If the correspondence is missing, continue reachable development work but mark validation applicability unresolved.

## 2. Build a distinct FIPS artifact

Development example; use the source/toolchain/options mandated by the applicable policy for a validated deployment:

```bash
cmake -S aws-lc-src -B aws-lc-fips-build -GNinja \
  -DFIPS=1 -DBUILD_SHARED_LIBS=ON -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX="$AWSLC_FIPS_PREFIX" \
  -DCMAKE_INSTALL_LIBDIR=lib
cmake --build aws-lc-fips-build --parallel "$JOBS"
cmake --install aws-lc-fips-build
```

- v5.18.0 requires Go **and** Perl; rejects CPU-jitter entropy opt-out, static Windows/macOS FIPS, Windows Debug and Windows ARM64 RelWithDebInfo. Example = shared Release. Build support alone does not establish a validated platform.
- MinGW shared FIPS (v5.17.0+) -> 64-bit GCC, GNU ld (`ld -r` for COFF), target `objdump` (`CMAKE_OBJDUMP` if detection fails); preserve the integrity section checks and hash injection.
- Source-generated headers, library build mode, and runtime identity must agree. Keep separate source copies/build directories/prefixes from ordinary builds.
- ASan/MSan skip normal FIPS integrity processing at this baseline. Keep sanitizer and `BORINGSSL_FIPS_BREAK_TESTS` builds diagnostic-only; preserve integrity checks and self-tests in deployment.
- Run upstream FIPS-specific tests with `run_tests` when available and the consumer operation separately. A scoped smoke does not cover every self-test, entropy path, or policy requirement.

## 3. Verify successful approved operations at runtime

1. CHECK `FIPS_mode()==1`, runtime identity, and actual linkage. FIPS 5+ -> `FIPS_version()` identifies the module family independently of release version; FIPS 2.x/3.x/4.x -> it returns zero even in FIPS mode, so use `awslc_version_string()`. Neither identity nor mode proves certificate scope or operation approval.
2. CHECK both the operation's return value and approval. AWS-LC allows approved **and non-approved** algorithms/parameter combinations; mode alone does not reject all non-approved operations.
3. READ the installed `service_indicator.h`. The counter is per-thread; sample immediately around exactly the relevant service on that same thread. Keep other cryptographic operations out of the bracket. APIs return `uint64_t`; compare values for inequality, not a monotonic `after > before`, because rollover is possible.

```c
uint64_t before = FIPS_service_indicator_before_call();
int ok = EVP_Digest(input, input_len, output, &output_len, EVP_sha256(), NULL);
uint64_t after = FIPS_service_indicator_after_call();
int approved = ok && FIPS_mode() == 1 && before != after;
```

This illustrates a SHA-256 service, not blanket algorithm/parameter approval. Follow the applicable policy and selected headers for the completion point of multipart/other operations.

4. Upstream recommends `CALL_SERVICE_AND_CHECK_APPROVED`; inspect its exact implementation. In non-FIPS builds this baseline macro unconditionally assigns `AWSLC_APPROVED` for compatibility. Therefore its value cannot establish that the binary is a FIPS build. Gate enforcement on actual runtime FIPS identity as well; the bundled direct probe uses the public 64-bit counters and checks the operation result.
5. For production enforcement, withhold output/transition on a failed operation or non-approved service according to the application's required policy. Do not label plaintext, signatures, or derived keys approved merely because some neighboring call incremented the counter.

## 4. Provider FIPS is another layer

Require `fips=yes` on approved-only fetches; check the completed operation's `fips-indicator` and configured callback behavior. Verify linkage and algorithm/parameter-specific approval; provider status is not approval. [Provider FIPS behavior](https://github.com/aws/aws-lc/blob/v5.18.0/provider/README.md) does not replace a module/security-policy match.
