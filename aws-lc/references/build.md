# Source build and target toolchains

Baseline: [v5.19.0 BUILDING.md](https://github.com/aws/aws-lc/blob/v5.19.0/BUILDING.md), [CMakeLists.txt](https://github.com/aws/aws-lc/blob/v5.19.0/CMakeLists.txt), [INCORPORATING.md](https://github.com/aws/aws-lc/blob/v5.19.0/INCORPORATING.md). Verify flags at the chosen revision.

## 1. Resolve prerequisites and pin

CMake 3.5 is the real minimum, although the prose says 3.0. Go must be 1.20 or later. With MSVC, prefer Ninja and NASM. Windows ARM64 assembly with a Visual Studio generator needs ClangCL. For MinGW FIPS builds, see [fips.md](fips.md). If detection misses an installed tool, set `GO_EXECUTABLE`, `PERL_EXECUTABLE` or `CMAKE_ASM_NASM_COMPILER`.

```bash
git clone --branch v5.19.0 --depth 1 https://github.com/aws/aws-lc.git aws-lc-src
git -C aws-lc-src rev-parse HEAD
# Reviewed release: 99ba05918ab9a80159d7404f8aefc2c21fb668ed
```

FIPS deployments choose their policy-matched module revision first, not this mainline example.

## 2. Configure, build, install

Set `AWSLC_PREFIX` to an absolute private directory and `JOBS` to the parallelism you want:

```bash
cmake -S aws-lc-src -B aws-lc-build -GNinja \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX="$AWSLC_PREFIX" \
  -DCMAKE_INSTALL_LIBDIR=lib
cmake --build aws-lc-build --parallel "$JOBS"
cmake --install aws-lc-build
```

The ordinary default is static. Shared -> add `-DBUILD_SHARED_LIBS=ON`. `CMAKE_INSTALL_LIBDIR=lib` avoids a distribution-dependent `lib64`. Use a fresh build directory and prefix when the compiler, architecture, revision, linkage or FIPS mode changes.

| Requirement | Current choice | Consequence |
|---|---|---|
| crypto only | `-DBUILD_LIBSSL=OFF` | no libssl or libssl pkg-config module |
| libraries without CLI | `-DBUILD_TOOL=OFF` | no bssl tool |
| production-only artifact | `-DBUILD_TESTING=OFF` | no upstream test targets; verify a separate test build |
| pre-generated inputs | `-DDISABLE_GO=ON` and/or `-DDISABLE_PERL=ON` | reduced generation/tests; not FIPS |
| size-sensitive | `-DOPENSSL_SMALL=1` | on x86_64 excludes AVX-512 but keeps ADX/AVX2 fast paths; measure linked binary |
| host cohabitation, Linux/BSD | `-DENABLE_DIST_PKG=ON` | suffixed libraries and `include/aws-lc/openssl` |
| OpenSSL-name consumers of dist build | `-DENABLE_DIST_PKG_OPENSSL_SHIM=ON` with dist mode | upstream unsuffixed symlinks/pkg-config interface; keep private |

`OPENSSL_free` uses plain `free` from v5.19.0. To use jemalloc's `sdallocx`, compile AWS-LC itself with `-DCMAKE_C_FLAGS="-DBORINGSSL_DETECT_SDALLOCX"` and make sure `malloc` and `sdallocx` come from the same allocator in every process. A mismatch corrupts the heap. Before v5.19.0 this detection was automatic.

From v5.19.0, the ML-KEM and ML-DSA AVX2 code needs POPCNT as well as AVX2. Earlier versions can hit an illegal instruction on a VM that hides POPCNT.

For x86_64 size/assembler constraints, `MY_ASSEMBLER_IS_TOO_OLD_FOR_ADX_AVX2=ON` excludes ADX assembly and bundled AVX2 code, not every AVX2/BMI1/BMI2 path; it implies `MY_ASSEMBLER_IS_TOO_OLD_FOR_512AVX`. `MY_ASSEMBLER_IS_TOO_OLD_FOR_AVX=ON` implies both tiers but needs Perl regeneration to remove all intended AVX/AVX2 code; without Perl it is only partially effective. The two narrower tiers work with pre-generated assembly.

Non-FIPS GCC/Clang builds other than clang-cl enable function/data sections. Static consumers can use `-Wl,--gc-sections` (GNU ld/LLD) or `-Wl,-dead_strip` (Apple ld64); measure the linked binary, not archive size. Prefer direct algorithm accessors when broad lookup tables would retain unused implementations.

ELF symbol versioning defaults to dist mode but can be selected independently with `-DBUILD_SHARED_LIBS=ON -DENABLE_PRE_SONAME_BUILD=OFF -DENABLE_SYMBOL_VERSIONING=ON`. This gives suffixed SONAMEs while leaving headers in `include/openssl` and the tool named `bssl`; the pre-SONAME deprecation warning is expected. Explicit versioning requires shared non-Apple UNIX builds. `SYMBOL_VERSION_NAMESPACE` is for private distributions, requires versioning, and does not interoperate with stock version nodes. `BORINGSSL_PREFIX` cannot combine with versioning; explicitly disable versioning even in dist mode if prefixing is required.

Source configuration updates version/FIPS-related public headers when `ENABLE_SOURCE_MODIFICATION=ON` (default). A disposable source copy preserves the original checkout while allowing the generated install headers to match. If you disable modification, check that the installed headers match the FIPS mode of the library.

## 3. Run the right upstream suite

```bash
cmake --build aws-lc-build --target run_tests --parallel "$JOBS"
```

This target invokes Go tests, native tests, and the TLS blackbox runner when libssl is enabled. It is not equivalent to CTest listing a few entries. From the source root, the native harness can be run separately:

```bash
go run util/all_tests.go -build-dir /absolute/path/to/aws-lc-build
```

Without Go, `run_minimal_tests` is available but omits the Go and TLS blackbox tests. Say so when reporting results.

## 4. Cross-compile

Go and Perl run on the host, not the target. For Android, use the NDK's toolchain file:

```bash
cmake -S aws-lc-src -B aws-lc-android-arm64 -GNinja \
  -DCMAKE_TOOLCHAIN_FILE="$ANDROID_NDK/build/cmake/android.toolchain.cmake" \
  -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-21 \
  -DCMAKE_BUILD_TYPE=Release
cmake --build aws-lc-android-arm64 --parallel "$JOBS"
```

arm64 needs API 21 or later. The NDK and debugger examples in the upstream document are outdated.

For iOS with Apple tooling, set `CMAKE_OSX_SYSROOT=iphoneos`, `CMAKE_OSX_ARCHITECTURES=arm64`, and the consuming deployment target. Build device and simulator slices separately; the normal assembly-enabled build rejects a multi-architecture CMake invocation. Building for iOS on Linux needs a real Apple-target toolchain and SDK. Run a linked operation on the target; a cross-build alone proves nothing about runtime.

## 5. Runtime and symbol traps

- Illegal instruction -> compare actual target CPU features with compile-time assumptions. `OPENSSL_STATIC_ARMCAP*`/`-march` may remove runtime fallbacks; compile for the supported deployment baseline.
- Multiple crypto implementations in one process -> inspect symbols and load boundaries. Custom `BORINGSSL_PREFIX` requires a maintained symbol list and generated headers; it cannot combine with symbol versioning. It is not a quick fix.
- Shared Windows consumer -> define `BORINGSSL_SHARED_LIBRARY` consistently.

