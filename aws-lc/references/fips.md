# FIPS build, operation approval, and validation authority

v5.19.0 sources: [FIPS.md](https://github.com/aws/aws-lc/blob/v5.19.0/crypto/fipsmodule/FIPS.md), [VERSIONING.md](https://github.com/aws/aws-lc/blob/v5.19.0/VERSIONING.md), [CMake](https://github.com/aws/aws-lc/blob/v5.19.0/CMakeLists.txt), [service indicator header](https://github.com/aws/aws-lc/blob/v5.19.0/include/openssl/service_indicator.h). Validation-dependent deployment uses the module branch and applicable security policy, not mainline examples.

## 1. Match the authority before building

1. Establish what is being asked for: a FIPS-enabled development build, runtime enforcement of approved services, or deployment under a CMVP validation. Each needs its own evidence.
2. For a validated deployment, select the exact module/version and static/dynamic form, retrieve its current [CMVP certificate](https://csrc.nist.gov/projects/cryptographic-module-validation-program/validated-modules/search) and security policy, and map requirements to source revision, operational environment, compiler/toolchain, installation, initialization, entropy, algorithms, parameters, and operating procedures.
3. Certificates differ for static and dynamic builds (from FIPS.md on `main`, 2027-01-01; confirm status with CMVP):

   | Module | Dynamic | Static |
   |---|---|---|
   | AWS-LC-FIPS 4.0 | [#5595](https://csrc.nist.gov/projects/cryptographic-module-validation-program/certificate/5595) | [#5596](https://csrc.nist.gov/projects/cryptographic-module-validation-program/certificate/5596) |
   | AWS-LC-FIPS 3.1 | [#5298](https://csrc.nist.gov/projects/cryptographic-module-validation-program/certificate/5298) | [#5314](https://csrc.nist.gov/projects/cryptographic-module-validation-program/certificate/5314) |
   | AWS-LC-FIPS 2.0 | [#5429](https://csrc.nist.gov/projects/cryptographic-module-validation-program/certificate/5429) | [#4816](https://csrc.nist.gov/projects/cryptographic-module-validation-program/certificate/4816) |

   AWS says later releases on a 2.x, 3.x or 4.x branch stay covered by that branch's certificates, and recommends its latest commit for security patches. On 4.x that is [v4.4.0](https://github.com/aws/aws-lc/releases/tag/v4.4.0). Have the deployment owner confirm that reading. The policy's approved-mode rules, including §11.1 for 4.x, still apply.

   The AWS-LC 5 module is in process, not validated. A mainline 5.x build inherits none of these certificates. FIPS 1.x branches are no longer maintained.
4. Keep CAVP/ACVP algorithm test results, CMVP module validation, and formal-verification claims distinct. A successful mainline `-DFIPS=1` build or known-answer test does not establish any deployment's certification/compliance. If the match is missing, continue development work and report validation as unresolved.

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

- v5.19.0 requires Go **and** Perl. It rejects CPU-jitter entropy opt-out, static Windows/macOS FIPS, Windows Debug and Windows ARM64 RelWithDebInfo. A platform that builds is not necessarily a validated one.
- MinGW shared FIPS (v5.17.0+) -> 64-bit GCC, GNU ld (`ld -r` for COFF), target `objdump` (`CMAKE_OBJDUMP` if detection fails); preserve the integrity section checks and hash injection.
- Keep the source copy, build directory and prefix separate from ordinary builds, because configuration rewrites public headers.
- ASan/MSan skip normal FIPS integrity processing at this baseline. Keep sanitizer and `BORINGSSL_FIPS_BREAK_TESTS` builds diagnostic-only; preserve integrity checks and self-tests in deployment.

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

Require `fips=yes` on approved-only fetches; check the completed operation's `fips-indicator` and configured callback behavior. Verify linkage and algorithm/parameter-specific approval; provider status is not approval. [Provider FIPS behavior](https://github.com/aws/aws-lc/blob/v5.19.0/provider/README.md) does not replace a module/security-policy match.
