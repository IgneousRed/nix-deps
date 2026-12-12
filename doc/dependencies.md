# Shared dependency selection

## Version and source contract

The root `flake.lock` owns the catalog for every consumer. Consumers pin a full
`nix-deps` Git revision and follow `nix-deps/nixpkgs`; they must not replace this
input with another catalog while claiming identical toolchains. `lib.pkgs`
contains the unmodified package sets. `lib.toolchain` selects the reviewed
platform recipes. `lib.mkToolchain { system = ...; }` selects the same recipes
and package sets, not a configurable second provider.

The `0.3.1` release uses these selections.

| Component | Exact selection |
| --- | --- |
| Nixpkgs | `9de57ddbd4f8f6001f08020a2db0187e2e499888` |
| Nixpkgs NAR | `sha256-8omOVUM/+vAkYC4l6/ahB3tEN8S4+nAvGnVrnP8Dw+Q=` |
| Odin | `dev-2026-11a`, `9a6991685ddf663956d9836602eb421e141fc443` |
| Odin unpacked source | `sha256-LzvPcA6CA0p9DZi1cuFUizDPkVODMZ0OC9/y+NAO0Kc=` |
| Darwin native LLVM/Clang/LLD | `23.1.7`; immutable GHCR bottle digests/hashes in `nix/llvm23/llvm23-package.nix` |
| Linux LLVM/Clang/LLD | `22.1.8`, from the locked catalog |
| Python | `3.15.2`; Darwin full-LTO native compiler recipe, Linux catalog recipe |
| Raylib | `6.2`, native static and dynamic bindings preserved |
| Git | Unmodified binary-cached catalog `pkgs.git` `2.56.1` on both platforms |
| Node | `26.13.1` stable LTS, optional |
| Optional lower-level Rust/Cargo | `1.100.1`; unchanged upstream family and exact source/bootstrap hashes in the pinned fetched upstream recipe |
| Public suffix data | `c8a571a2926a4f3c2d414b901c65e97a4fa4ad15` (2026-12-11) |

The native source overrides and their hashes live in
`nix/llvm23/native-sources.nix`; CPAN runtime/build/test sources and licenses live
in `nix/llvm23/perl-sources.nix`. The locked catalog owns all other transitive
source pins and hashes. `nix/llvm23/SHA256SUMS` covers the portable recipe unit;
the upstream manifest records the exact fetched Nixpkgs recipe provenance; third-party source copies are not tracked.

## Native dependency review for 0.3.0 and 0.3.1

The 2026-12-12 review selected SQLite 3.55.0, curl 8.24.0 (full and
minimal), libffi 3.8.3, gtk-doc 1.37.1, simdjson 5.4.1, simdutf 9.5.1,
llhttp 9.5.0, merve 1.2.3 and the public suffix revision above. Mozilla-CA
20261204 and TimeDate 2.36 were the two newer stable releases among the
31 pinned CPAN distributions. Both upstream archive checksums and license
identifiers were checked. SQLite's source and documentation matched the
upstream SHA3-256 values.

Use 0.3.1 for the Darwin migration. The 0.3.0 SQLite build failed during
patching because 3.55.0 already contains the catalog's correction for
`fts3corrupt4.test`. The patch applies in reverse to the verified source.
The 0.3.1 recipe filters out that backport by name. It preserves the other
catalog adaptations and the existing test policy. This changes the Darwin
SQLite, Python and maintenance command identities. LLVM and Odin retain
their 0.3.0 identities.

Darwin verification of the correction covered SQLite full-text search and
database integrity, Python 3.15.2 with full LTO and Clang 23.1.7, compression
round trips, a compiled Python extension, an authenticated dependency check
and the packaged publication checker. The catalog disables SQLite's standalone
test suite on this target. These checks exercise the installed binaries.
The same Apple Silicon build produced CMake 4.5.1 and Odin
`dev-2026-11a:9a6991685`. Both C and Odin programs linked and ran against
the static and dynamic Raylib 6.2 libraries. The tests round-tripped a color
without opening a window. The static macOS link requires QuartzCore, which
Odin's Raylib binding already includes.

The Nixpkgs snapshots reviewed (`67e84622`, `aa994752` and `270093f8`) select
Odin `dev-2026-12`. Consumers depend on the November parser and compiler
stamp. The 26.11 branch at `4d32be5e` retained that compiler, but diverged
from the shared input and changed all 42 sampled derivation/output pairs.
Switching catalog branches would require a coordinated migration. Keep the
current input and its Python 3.15.2, Node 26.13.1 and OpenSSL 3.5.9 providers
together. Python 3.15.3, Node 26.15.0 and OpenSSL 3.5.10 remain catalog
update candidates. In particular, Node 26.15.0 changes the required libuv,
GTest and histogram patches. Linux retains LLVM 22.1.8.

The Darwin LLVM 23.1.7 and LLD 23.1.7 archives use Z3 5.4.1. The LLVM
23.1.7_1 rebuild moved to a different Z3 ABI. New store paths are required for
Odin, both Raylib variants, the SDK wrappers and the full-LTO Python output.
The earlier native LLVM output alone had a NAR size of 1,871,510,264 bytes.
The new one measured 1,871,521,192 bytes and its recursive closure measured
1,906,460,520 bytes. Budget for overlapping closures until each consumer
verifies its new root.

For 0.3.0 and 0.3.1 the checkout and a Git-free export produced the same 64
identities per release from `test/toolchains.nix`. All ten Linux toolchain
pairs and Darwin Git matched 0.2.3. Native Linux execution and the optional
Darwin Node and Rust builds remain unverified. Keep existing consumer roots
until the corresponding builds and project checks pass.

The Rust adapter now passes the locked builder function to the fetched
family expression. This avoids a redundant 220,934,216-byte Nixpkgs source
NAR reference. The adapter change alone preserved all identities in
`test/toolchains.nix`. This is a logical archive size, not measured disk
space recovered.

## Earlier read-only review for 0.1.0

Reviewed on 2026-11-29 against upstream GitHub releases/tags, the official
kernel.org Git directory, CPAN and MetaCPAN release metadata, GNU source/patch
directories, SQLite, Python, Node, MIT Kerberos and GNOME release indexes.
GitHub's release flag alone is insufficient: Node's `v27.0.0-alpha.*` releases
were excluded by their version names even though their prerelease flag was
false. Perl's odd development branch was likewise excluded.

The reviewed changes from the imported unit are the newer Nixpkgs snapshot,
Rust/Cargo `1.100.1` and public suffix data. Odin, LLVM, Raylib, Python, Git,
Node and all 31 pinned CPAN modules were already at their compatible stable
selections. The native overrides retain Zstd 1.6.0, Zlib 1.4, Expat 2.11.0,
SQLite 3.54.1, Readline 8.3p6, Perl 5.44.0, libffi 3.8.2, GLFW 3.5.1,
CMake 4.5.1, libarchive 3.8.11, libplist 2.8.1, libedit 20260512-3.1,
libunistring 1.5, libiconv 1.19.1, Kerberos 1.22.3, ICU 79.1,
libgit2 1.9.7, curl 8.23.0, libpsl 0.23.3 and the recorded Node library releases.

The newer catalog already includes Zlib 1.4, Kerberos 1.22.3 and the Darwin
RPC support-link correction, and CMake's host `uname` root policy. The obsolete
override/patch transformations were removed rather than applied twice. Both new
catalog Perl backports apply to the selected 5.44.0 source, along with the
existing provider patches; they remain enabled. The native libgit2 correction
and its complete checkout/utility test policy remain unchanged.

The source archives' recorded hashes were checked for the CMake/Perl patch
checks, and every selected patch applied cleanly. Rust's source checksum and
all 17 bootstrap checksums match its official release metadata. Evaluation of
a Git-free source export produced the same component derivation/output
identities as the maintainer checkout on both platforms. The 28 offline Python
tests, shell syntax check, flake check without builds and full component
evaluation passed. These are source/evaluation proofs, not native build proofs.

Repeat the read-only release review before changing pins or committing a
dependency update. Compare upstream stable version names with the declared
selection and evaluate `test/toolchains.nix`; neither operation updates locks
or realizes tools. Review a Nixpkgs change as a recipe change, not merely a list
of version strings. Do not infer compatibility from a newer release's existence.

## Compatibility holds

1. Linux retains LLVM 22.1.8. The Apple Silicon LLVM bottle recipe cannot be
   reused on Linux, and native Linux verification remains outstanding. Updating
   this compiler boundary requires its own compatibility work.
2. OpenSSL stays on the supported 3.5.9 LTS ABI. The Python, Net::SSLeay and Node
   constraints described in the native README still apply; OpenSSL 4 is not a
   compatible automatic upgrade of this graph.
3. Tcl stays at 8.6.18 for the existing SQLite/Expect/DejaGNU interface. Tcl 9.1
   is a different ABI, not an interchangeable dependency update.
4. Cctools stays at 1010.6 to retain the recipe's assembler, prebinding and
   legacy support commands. The SDK retains its 14.4 headers/frameworks and
   SDK 27 C++ link stubs. Do not discard required tools/APIs to force reuse.
5. Emscripten and consumer-specific Python/ML, Java or web environments are not
   replaced by this native toolchain. Their own platform/ABI checks still apply.

## Evaluation, realization and migration cost

The root exports `lib` and lazy maintenance `packages`. Its shape can be inspected without even forcing
the Nixpkgs input, and the evaluation test proves this with a deliberately
failing input. There are no eager package realizations, development shells or build checks.
Selecting a tool's derivation evaluates its recipe; entering a consumer
environment or building the selected component realizes the closure. A cold
evaluation can fetch Nixpkgs and small recipe inputs, not heavy compilers.

The refreshed catalog changes actual derivation/output identities even when
versions stay the same. The previous native LLVM output was
`kd20lq4w2nkywysxhqjd0mbid3hp1mwl-llvm-native-23.1.6`; the refreshed one is
`pzwknhhncjrcq086bjiipzsp60z7hgsm-llvm-native-23.1.6`. They are not the same
store object. The previous native output's NAR size was 1,871,510,264 bytes
(about 1.74 GiB); a refreshed native realization should be of similar size,
not counted as reused bytes. The old Python/Git runtime closures measured
about 2.29/2.46 GiB respectively and overlap heavily; do not add them together.

### Binary-cached Git in 0.1.1

`toolchain.git` is now the unmodified catalog `pkgs.git` on both platforms.
The custom `git-package.nix` wrapper was removed. It had selected the rebuilt
Python/Perl/Curl/Rust stack and an independent source LLVM provider merely to
build Git. The remaining lower-level recipes stay unchanged and lazy for
explicit consumers; default Git no longer requests them.

This is the same Git 2.56.1 CLI with the catalog's full feature and output set.
Its helper runtimes include catalog Python 3.14.10 and Perl 5.42.3, plus its
catalog Curl/library outputs. Those store objects are distinct from the shared
Python 3.15.2/Perl 5.44.0 scope. This runtime duplication is an explicit approved
exception, not a claim of complete interpreter/library deduplication. No Git
features were removed and no compiler/ABI boundary changed.

At the downstream decision point, the binary-cached selection required zero
builds, 39.9 MiB of downloads and 185 MiB unpacked. The custom selection needed
173 builds and 882 MiB of downloads/3.5 GiB unpacked substitutes, before new
outputs and source/build scratch. These are incremental host/cache-dependent
figures, not total closure sizes or measured reclaimed disk space. Earlier
cold-host counts were larger; no source LLVM/Rust build is needed just to
select the catalog Git now. No old consumer roots or installed packages were
removed by this change.

The Nixpkgs URL and lock remain byte-identical to 0.1.0. All non-Git toolchain
recipes are unchanged. Exact derivation/output comparison against 0.1.0 covers
Odin, Python, native LLVM, every `llvmPackages` member, the LLVM development and
library outputs, SDK, raw binutils, Raylib and Node. Both-platform evaluation
also checks that `toolchain.git` equals the catalog Git derivation. The warm
native output remains `pzwknhhncjrcq086bjiipzsp60z7hgsm-llvm-native-23.1.6`.
Changing the root revision alone therefore does not rebuild those components;
a consumer's own changed environment/package derivation is a separate matter.

Every adopting consumer must use the same exact root revision and compare
derivations before realization. Preserve old working environments until its
own tests succeed. Remove duplicated consumer recipes with that verified
migration, not before. The root's evaluation checks and unchanged-launcher
tests do not replace consumer compiler, test, lint, distribution or fuzz gates.
Fresh-source evaluation is covered; native runtime verification of the
refreshed graph and native Linux execution remain separate work.

## Layout and maintenance interface in 0.2.0

The public tree now uses `tool/`, `test/` and `doc/`. `AGENTS.md` is public;
reserved private/local/scratch roots are ignored and excluded from archives.
The three former public TODO items remain public in `doc/verification.md`;
old releases and consumer pins were not rewritten.

The optional upstream Rust family is now fetched by the same exact revision
and SHA-256 rather than tracked as a third-party source copy. Both-platform
component evaluation, including Rust/Cargo and native dependencies, produces
identical derivation/output identities before and after this migration and
from a Git-free archive. No compiler was rebuilt. The two new maintenance
command wrappers were built and executed using the existing shared Python/Git.

The working checkout and Git-free archive each passed 38 Python tests; shell
syntax, portable checksums, staged publication audit and both-platform flake
checks also passed. The read-only `check-deps` reported a newer upstream
catalog revision; availability alone is not compatibility approval, and the
catalog lock and all dependency versions remain unchanged. Native Linux and
consumer runtime checks remain the separate obligations in `verification.md`.
