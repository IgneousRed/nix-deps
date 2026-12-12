# LLVM 23 native toolchain

This bundle packages the fixed LLVM/Clang/LLD 23.1.7 Apple Silicon macOS bottles in Nix, builds Odin at `9a6991685ddf663956d9836602eb421e141fc443`, and supplies Raylib 6.2 and Python 3.15.2 from the shared locked nixpkgs catalog. The native bottles require macOS 26 or later. Linux and Intel macOS have not been verified by this candidate.

Use nixpkgs revision `9de57ddbd4f8f6001f08020a2db0187e2e499888` with NAR hash `sha256-8omOVUM/+vAkYC4l6/ahB3tEN8S4+nAvGnVrnP8Dw+Q=`. Use this repository’s pinned flake input. The bundle imports are relative and require no sibling checkout or local artifact paths.

```nix
toolchain = import ./nix/llvm23/llvm23-toolchain.nix { inherit pkgs; };
```

The result exports:

1. `odin`: exact source/stamp, immutable libraries, matching Clang/LLD, and pinned SDK context. It can run outside the source checkout or development shell. Existing compiler/vet/style flags and explicit Odin linker choices remain authoritative.
2. `llvmPackages.{clang,llvm,bintools,lld,stdenv}`: wrapped Clang, LLVM tools, Darwin binutils aliases, LLD and the compiler environment. `llvm.dev` supplies `llvm-config` and headers; `llvm.lib` supplies the LLVM shared library.
3. `raylib`, `raylibStatic`: unchanged 6.2 ABI/configurations, rebuilt using the selected compiler and SDK. Native Odin binding slots use these outputs; the existing source binding branches remain intact.
4. `python`: Python 3.15.2 rebuilt with this compiler environment using full LTO, retaining native extension build support.
5. `git`: the unmodified, binary-cached catalog `pkgs.git` 2.56.1, retaining its full feature flags, outputs and helper runtimes. It does not build the optional custom Rust/LLVM scope.
6. `nodejs`: optional Node 26.13.1 with the common updated native libraries. This is an explicit binding; importing the unit does not change a consumer’s outer `pkgs.nodejs_26`.
7. `dependencies`: the common library/source scope, including the selected Perl package set.
8. `sdk`, `native`, `rawBintools`: explicit lower-level components for consumers that need them.

For a merged environment, select `odin`, `llvmPackages.clang`, `llvmPackages.llvm` and `python`. Omit redundant `bintools` from `buildEnv.paths`; use it on a tool wrapper's PATH when needed. LLVM's tool view excludes raw Clang driver aliases so the wrapped compiler wins. Shared file normalization makes identical consumer copies use identical derivations.

`git` is exactly `pkgs.git` from the same pinned catalog on both platforms.
The former custom `git-package.nix` wrapper is retired. Git no longer selects
the rebuilt Python/Perl/Rust scope or its source LLVM provider. Its own helpers
retain catalog Python 3.14.10, Perl 5.42.3 and library outputs, rather than the
shared Python 3.15.2 and Perl 5.44.0 scope. This approved runtime duplication
avoids a second source-built LLVM/Rust/Cargo cohort without removing Git
features. The Git selection is independent of the native compiler and SDK refresh.

`verify-git.py` remains an optional feature-comparison utility for explicit
runtime/provider work. Supply the selected Git's actual Python and Perl
identities, not the shared toolchain's interpreter identities. Its historical
custom-Git proof is not a runtime proof for a different package. The default
selection is checked directly against the catalog derivation in
`test/toolchains.nix`.

### Shared dependency selection

`native-sources.nix` records the fixed releases missing from the common lock;
`perl-sources.nix` records the updated CPAN runtime/build/test releases. Their
hashes are public source definitions, not a second resolver. Recipes retain
catalog build features, outputs and check policies, with only the compatibility
adaptations needed by the selected releases. The flake carries the complete unit, including
these files, compatibility patches and the `upstream/` manifest. The lower-level
`dependencies` scope remains available on explicit demand; selecting `git` does
not select that scope.

The common selection updates Zstd, Zlib, SQLite, Expat, Readline, Git, Perl and
its modules, sigtool, Libplist, Libedit, GLFW, Kerberos, the Unicode/HTTP libraries,
Libarchive, CMake, Tcl 8.6 and the public suffix database. ICU 79.1 uses the
existing catalog recipe rather than a new provider. Node stays lazy. The Node configure interpreter is the catalog's
`pythonOnBuildForHost`, distinct from the rebuilt runtime `python` selected by
SDK wrappers. Compare both actual store identities when sharing builds.

CMake 4.5.1 retains the provider's separate full and minimal variants, including
the full variant's TLS/system-library features and every unrelated patch. Its
build compiler remains the independent catalog compiler: it cannot depend on
the native LLVM view it helps package. LLVM packaging uses the independent
public Python 3.15 interpreter, not the custom interpreter built by that LLVM.
GTK-Doc likewise uses the public build interpreter. Tcl stays in the 8.6 ABI
family for SQLite and the existing Expect 5/DejaGNU test harness.

Rust 1.100.1 uses the upstream Nixpkgs family recipe fetched by exact
revision and SHA-256. The [manifest](upstream/manifest.json) records the
recipe and upstream license URLs and hashes. The adapter passes the
catalog's Rust builder function directly to the generated expression.
Interpolating the catalog path into that file would make Nix store a second
copy of the entire source tree.
The small owned adapter applies the upstream builder stack correction while
preserving fatal warnings, both upstream compatibility patches, native and Wasm
standard libraries, rustc development support and Cargo auditing. Its catalog
LLVM provider is distinct from the immutable native Odin/fuzzer compiler view;
neither a global rustup change nor a substitute binary provider is required.
That shared provider selects LLVM and TableGen 23.1.7, public Python 3.15 for
both packaging and lit's psutil environment, and the common CMake/library scope.
The existing independent catalog compiler still bootstraps those source builds.
Reuse matching realized outputs or trusted substitutes before building. This
source provider is optional lower-level tooling, not a default Git build input
or an Odin runtime compiler.
An official prebuilt Rust toolchain has a different component/target contract;
changing to it requires compatibility assessment, not an automatic provider
swap. Internal backend patch metadata alone does not justify another compiler
build or an Odin toolchain change.

Perl's extension configuration retains its compiler support headers/libraries
and SDK C++ stubs. These are not an older LLVM backend. Do not strip their
references or delete working roots to claim a smaller runtime. Output sizes and
recursive references must be measured for each finalized selection; old
interpreter/module proofs do not establish a new Perl ABI.

The Perl core suite stays enabled. Its Darwin file-discovery test searches the
real shared libperl built by the test tree rather than a nonexistent on-disk
libc (modern macOS supplies libc through the dyld cache). The result-count
assertion and all existing XS load/unload checks are retained.

CGI 5's new runtime prerequisite, URI, is propagated through the optional common
Perl scope. Default Gitweb instead uses the catalog's unchanged Perl/module
selection; the retired custom Gitweb path patch is not applied to it.

Libgit2 1.9.7's Darwin empty-parent cleanup normalizes the trailing separator
supplied by its path walker before calling `rmdir`. Otherwise a case-insensitive
directory alias to its parent returns `EINVAL` instead of the already-handled
`ENOTDIR`, failing the existing forced-checkout test. The correction retains the
provider's checkout suite and adds its utility suite with a regression proving
that parent cleanup preserves both the symlink and its target. This is a local
compatibility patch, not a newer upstream release. It follows libgit2's
[GPLv2 with linking exception](https://github.com/libgit2/libgit2/blob/v1.9.7/COPYING),
not the Nixpkgs MIT notice.

The native package exposes interpreter-based LLVM helper commands through
`native.auxiliary` on explicit demand, using the same selected Python and Perl.
`set-xcode-analyzer` is not exposed: it requires Xcode/PyObjC integration. The
original upstream script is retained as non-executable data.

### Compatibility holds

The Apple Silicon bottles are the original LLVM and LLD 23.1.7 pair for
macOS 26. Both record Z3 5.4.1 (Homebrew compatibility version 6). The later LLVM
23.1.7_1 bottle requires Z3 5.5.0 (compatibility version 7). Preserve the
matching pair when updating hashes or the catalog.

1. Cctools remains 1010.6. The 1035.1.102 source removes assembler, prebinding
   and legacy-support source targets installed by the current recipe. Dropping
   those commands or merging a second legacy source is not this upgrade.
2. OpenSSL remains the current supported 3.5.9 LTS shared ABI, not merely the
   catalog default. Python 3.15.2's OpenSSL 4 branch incorrectly marks TLS
   1.0–1.2 unavailable; the [upstream fix](https://github.com/python/cpython/commit/3e87c6315efb7593f97fc36a0fdf7a87e60ed90b)
   is newer than that release. Stable Net::SSLeay 1.96 lacks the OpenSSL 4
   compatibility introduced in the [development 1.97_01 release](https://metacpan.org/release/CHRISN/Net-SSLeay-1.97_01).
   Node 26 also retains the deprecated engine API; OpenSSL 4 removes that
   functionality. Retiring those features or adopting development providers is
   not implied by selecting the newest compatible shared libraries.
3. Preserve the SDK 14.4 header/framework cohort, including its CUPS headers
   and Apple-specific library interfaces, plus the SDK 27 C++ link stubs.
   Newer independent upstream library versions are not interchangeable with
   this platform API. The host macOS supplies their runtime implementation.
4. Linux retains its separate LLVM 22 toolchain. This Apple Silicon unit does
   not certify Linux, Intel macOS or the Emscripten LLVM 24 toolchain.

## Compatibility choices

1. Verified bottle hashes are fixed in `llvm23-package.nix`; acquisition uses anonymous public GHCR access. No installed Homebrew package or runtime Homebrew path is used. Archive paths/types and link targets are checked before extraction; the external Homebrew `etc/clang` configuration link is omitted. Mach-O dependencies/IDs are relocated and changed files signed.
2. The SDK preserves every header/framework file. Its six Xcode tool aliases use LLVM 23 rather than retaining cctools/LLVM 21. The SDK setup hook points to the new immutable output.
3. Clang uses LLVM 23 C++ headers with Apple system C++ link stubs. The stubs come from the locked catalog's SDK 27 package; they are text link descriptions, with runtime symbols supplied by macOS.
4. The Darwin linker dispatches to `ld64.lld`. The pinned Nix wrapper's hardening capability probe recognizes LLD's `unknown argument` wording as well as `unknown option`; supported checks remain enabled.
5. Clang uses Apple linker compatibility profile `957.1`, because the bottle's newer Apple linker assumption enables Objective-C class-selector stubs that LLD 23 does not implement. This is a capability profile, not an older installed linker. Regular selector stubs and modern platform-version linking remain enabled. See the [pinned Clang driver](https://raw.githubusercontent.com/llvm/llvm-project/llvmorg-23.1.7/clang/lib/Driver/ToolChains/Darwin.cpp).
6. Python uses its supported `--with-lto=full` mode. The default ThinLTO build failed when linking its bootstrap executable; full LTO built successfully and passed standard-library and native extension checks. The exact ThinLTO failure cause remains unconfirmed. LTO and validation checks remain enabled. See [CPython's LTO options](https://docs.python.org/3.15/using/configure.html#cmdoption-with-lto).
7. Nix's original catalog compiler/tools may still be needed as build-time bootstrap inputs. Runtime closure evidence must be checked for the selected consumer outputs. Existing installed packages and old roots must remain until consumer verification succeeds.

Emscripten and its coupled LLVM bundle are outside this native toolchain. Do not replace a consumer's web compiler with LLVM 23 without web-toolchain compatibility verification. Other upstream embedded toolchains require their owners' checks as well.

## Lean dependency checker

Keep the public binary-substitutable Python as the bootstrap API, and declare the preferred rebuilt interpreter separately:

```nix
lib.dependencyCheck.${system} =
  let interpreter = pkgs.python315;
  in {
    inherit interpreter;
    python = "${interpreter}/bin/python3";
    preferredPython = "${toolchain.python}/bin/python3";
    metadata = updates;
  };
```

The approved checker uses a preferred interpreter only when it is already executable and registered in Nix. Otherwise, it downloads only the public bootstrap closure with local/remote builds disabled. Each invocation retains its interpreter until exit. A completed report atomically retargets the project's checker cache root; failures preserve the existing cache. Keep bootstrap derivations out of the main runtime manifest, and migrate old checker roots before claiming their compiler references are removed.

Do not alter consumer source pins just to adopt this toolchain. Supply the exact existing linter source/revision to its canonical recipe and retain the consumer's real compiler gates before invoking the packaged CLI. Runtime evidence for this candidate is recorded separately; adding the bundle alone does not certify every application's targets or justify deleting old dependencies.

## Verification scope

The original pre-migration Apple Silicon selection had compiler/debug and C++/Objective-C execution,
static/dynamic Raylib non-window execution, Wasm object generation, SDK tool
aliases, Python TLS/native-extension and Perl/module checks. These are not
interactive graphics/audio tests or certification of other platforms. The
shared source-built LLVM ran its complete enabled test suite; Rust retains the
provider's original disabled full-suite policy rather than claiming that suite
ran. Git's separate feature check covers the packaged helpers and transport
boundaries described above. Optional Node is declared but has not been realized
or verified by this native consumer.

For 0.3.0 the native LLVM 23.1.7 package was built on Apple Silicon. Clang
and LLD produced a WebAssembly module. The packaged Clang wrapper and SDK
compiled, linked and ran C and C++20 programs using their standard libraries.
The relocated LLVM library resolves Z3 5.4.1 and Zstd 1.6.0 in the Nix store.
The full Rust and Cargo recipes were evaluated without building the optional
compiler stack. See the [root dependency review](../../doc/dependencies.md)
for the migration and verification scope.

Do not treat a different bundle's build or interpreter/module proofs as evidence
for this selection: compare exact derivations and recursive references. The
affected consumer's own compiler, lint, test, distribution and fuzz gates remain
separate obligations.
