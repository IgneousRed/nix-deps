# nix-deps

This repository maintains a pinned shared Nix toolchain and the `nix-project-dev` launcher. Consumer launcher locks keep that source name; they do not depend on the repository's folder name.

Two first-party bootstrap files give a project a single entry point: `./tool/dev` for its shell, `./tool/dev COMMAND` for a command, and `./tool/dev --profile NAME` for optional tools. The launcher filters evaluation inputs, holds a Nix root while the command runs, and releases disposable staging afterward. Ambiguous orphan stages are preserved rather than deleting a possibly live root. Each consumer owns its flake, profiles, source allowlist and any language setup. Consumers do not need this repository, Git, a system Python or a separate launcher installation to activate.

## Environment roots

The launcher keeps the last successful selection at `.local/nix/environment`
or `.local/nix/NAME-environment` for a named profile. Each live invocation
also has a separate `.local/nix/stage.*` directory so another selection or
scratch cleanup cannot unroot a running command. Both state directories
(`.local` and `.local/nix`) must be real directories.

After updating the bootstrap, activate each needed profile once to register
its new root. The launcher leaves previous roots alone. Keep them until
the new selections are verified and earlier commands have finished.
Evaluation alone does not register a persistent root.

## Optional cleanup after activation

On machines with a cleanup worker, opt in by creating the directory
`$HOME/.local/state/nix/gc-requests` ahead of time. With an absolute `HOME`,
`tool/dev` creates an empty `pending` directory there after the command or
evaluation finishes and its temporary stage is removed. This also applies to
failed runs and handled signals. Multiple completions share the same marker
until the worker takes it. A queue failure prints a warning to stderr and
preserves the original exit status.

The launcher leaves active and persistent environment roots in place. Garbage
collection is handled separately by the host worker. If the queue directory
is absent, the launcher skips the request. Use a temporary `HOME` in
launcher tests, including tests that replace Nix with a fixture.

## Develop and test

Use Python 3.9 or newer and Git from your own environment. From this repository, run:

```sh
python3 -B -m unittest discover -s test
```

The tests use a fixture in place of Nix and local Git repositories; they do not need a Nix installation or a network download. The root flake exposes lazy library attributes and optional maintenance packages, not a development environment. Run `./tool/dev` in a consumer checkout to activate the dependencies selected by **that consumer's** flake and lock. Native Linux verification is TODO. The runtime sources and common launcher fixtures were extracted from Odin UI under its existing license.

## Import the shared toolchain

Pin a reviewed full commit ID in each consumer and let every consumer use the same catalog:

```nix
inputs = {
  nix-deps.url = "github:IgneousRed/nix-deps/<full-commit-id>";
  nixpkgs.follows = "nix-deps/nixpkgs";
};

outputs = { nix-deps, nixpkgs, ... }:
  let
    system = "aarch64-darwin"; # or x86_64-linux
    pkgs = nix-deps.lib.pkgs.${system};
    toolchain = nix-deps.lib.toolchain.${system};
    # Equivalent: nix-deps.lib.mkToolchain { inherit system; }
  in { /* consumer-owned packages and environments */ };
```

`lib.nixpkgs` also exposes the pinned input; `lib.systems` lists the two supported evaluation targets. Select tools from `toolchain`, not copied recipes or independently overridden package sets, to reuse exact derivations. Darwin exports `odin`, `llvmPackages`, `raylib`, `raylibStatic`, `python`, `git`, `nodejs`, `dependencies`, `native`, `rawBintools`, and `sdk`. Linux exports the first seven attributes and retains its LLVM 22 platform boundary. The Darwin native tools require Apple Silicon macOS 26 or later. This is an evaluation interface, not a claim of native Linux runtime verification.

Inspecting the root flake or importing `lib` does not build or download compilers. Selecting a derivation's identity evaluates its recipe; building that component or a consumer environment realizes its dependency closure. Optional Git, Node, Rust, SDK and maintenance components stay lazy. The standard-library Python tests and `tool/sync` never invoke Nix or fetch anything. The bootstrap uses each consumer's reviewed lock and existing Nix cache.

Git uses the unmodified binary-cached catalog package, retaining its own helper runtimes rather than selecting the optional source-built Rust/LLVM scope. Use 0.3.1 or later for the Darwin refresh. Version 0.3.0 has a SQLite patch conflict. The refresh changes the LLVM, Odin, Python and Raylib store paths.
Keep earlier environments rooted during migration. Compare the old and new
derivations before building, then verify each consumer with its own checks.
The launcher files are unchanged from 0.2.2.

With Nix installed, verify the root shape and all declared component identities without building them:

```sh
nix --extra-experimental-features 'nix-command flakes' flake show --no-update-lock-file --all-systems
nix --extra-experimental-features 'nix-command flakes' eval --impure --no-update-lock-file --json \
  --expr 'import ./test/toolchains.nix { flake = builtins.getFlake ("git+file://" + toString ./.); }'
```

See [the native toolchain](nix/llvm23/README.md) for compatibility holds and [the dependency selection](doc/dependencies.md) for update checks, migration costs and verification limits. The shared recipes were extracted from Odin Lint; its old copies and working roots must remain until that consumer completes adoption and verification.

## Maintain a consumer

From this repository, use `tool/sync` with Python 3.9+ and Git. The example uses the current source commit; an update may instead select any reviewed full commit ID present in this repository.

```sh
revision=$(git rev-parse HEAD)
./tool/sync update ../consumer --revision "$revision" --output ../consumer-launcher-update
./tool/sync check ../consumer-launcher-update
git -C ../consumer-launcher-update status --short
```

The new detached worktree starts at the consumer's committed HEAD. Existing
locks pointing at `scripts/` releases are authenticated offline, then the two
files move to `tool/` in the draft and the lock keys change with them. Other
consumer-owned `scripts/` files are not moved or removed automatically. Local edits to either launcher file or its lock stop the update. Unrelated uncommitted work stays in the original checkout. On first adoption, both files must already match the selected revision byte-for-byte. A legacy nonexecutable Python helper is made executable in the draft; the launcher itself must already be executable. After adoption both executable modes are checked. Later updates verify the previous lock and contents before preparing replacements. No update is downloaded or committed automatically. Review the diff, run the consumer's checks, and commit/integrate through its normal workflow. Remove the review worktree after integration.

The tracked lock is `nix-project-dev.lock.json`: logical source name, version, full revision and SHA-256 for each executable. It contains no filesystem paths to the maintainer's checkout. `tool/sync check PROJECT` compares it and both executables with the **committed** source, offline. Activation never reads the lock. Consumer tests can independently check the vendored bytes against the lock without the owner repository.

Updates are assembled outside the active checkout. The requested output appears only after both files and the lock verify. If the updater is killed before handoff, the active checkout stays unchanged; an unfinished detached worktree in a temporary sibling may be removed with ordinary Git worktree cleanup after confirming it is unused. A maintainer needs the selected source commit in a local clone; sync never fetches it automatically. Flake pins and launcher-lock revisions are separate and may select the same release commit.

Finish active launches before integrating a bootstrap update. A shell can
read more of `tool/dev` after a long Nix build. Overwriting that file in
place can make the running shell execute part of the new script and skip
the requested command. If you must replace a live script, write the complete
executable beside it and rename it over the old file atomically.

## Shared maintenance and publication

Add the shared commands to the consumer's existing environment `paths` (or
`packages`) alongside its selected toolchain; keep the consumer's manifest,
source allowlist and other environment behavior unchanged:

```nix
nix-deps.packages.${system}.check-deps
nix-deps.packages.${system}.check-publication
```

Then run `./tool/dev check-deps` for read-only GitHub input update availability
(or `./tool/dev check-deps --offline` for pin validation only), and
`./tool/dev check-publication --staged` before publication. Neither changes
locks or source files. Availability is not a recommendation to upgrade without
compatibility review. An optional consumer-owned `tool/check-deps` entrypoint
can simply execute `"$(dirname "$0")/dev" check-deps "$@"`.

`check-publication [PROJECT]` inspects staged Git blobs by default; use
`--revision HEAD` to inspect a committed release tree. It requires public
`AGENTS.md`, `LICENSE`, root reserved ignore/export rules and inherited Git
email. Repository and worktree email overrides both fail the check. Git
evaluates the snapshot's ignore and export patterns in an isolated temporary
repository, so local settings and unstaged edits cannot change the result.
The checker rejects private/local/scratch and legacy reserved paths, legacy root
folders, gitlinks, escaping symlink chains and common secret signatures. It reports
paths/categories, not secret values. It is a guard against common mistakes, not
proof that all sensitive content has been found. A non-Nix public repository
may copy `tool/check-publication` unchanged and invoke it with Python 3.9+ and
Git 2.30 or newer. Nix consumers use the shared flake package on PATH.

For a locked legacy consumer, run the `tool/sync update` command above from a
clone containing both its old pinned source commit and this release. Review
and integrate the draft, update any consumer-owned references from `scripts/`
to `tool/`, and repin its flake to the same reviewed full revision. If there is
no launcher lock yet, first adopt the old exact pair with its matching old
release, commit that lock, then migrate. Sync never fetches source commits.

First-party bootstrap copying is the narrow exception documented in
`AGENTS.md`; third-party recipe sources are pinned Nix fetches. The independent
private companion contains only private planning and is never required for a
build. Public verification gaps live in [doc/verification.md](doc/verification.md).

### GitHub authentication and ARM Linux maintenance

`check-deps` sends `Authorization: Bearer` with the first non-empty runtime
variable `GH_TOKEN`, then `GITHUB_TOKEN`. With neither set it uses anonymous
GitHub API requests. The checker sends credentials only on the original
request and omits them on redirects. Tokens are not printed or written to locks. Supply them
through your runtime environment; never put them in a flake, source allowlist
or environment manifest. `tool/dev` inherits both variables for commands;
a consumer manifest may explicitly remove them through `unset`. This runtime
API authentication does not add tokens to Nix derivations or change build
sandbox inputs, nor does it configure Nix's separate input-fetch authentication.

Maintenance packages are available at `packages.aarch64-linux.check-deps` and
`packages.aarch64-linux.check-publication` too, using Python 3.15 and Git from
the same pinned catalog. Native toolchain support (`lib.systems` and
`lib.mkToolchain`) remains limited to Apple Silicon Darwin and x86_64 Linux;
ARM Linux maintenance exports are not a claim of native Odin/LLVM support.
