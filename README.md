# nix-deps

This repository maintains a pinned shared Nix toolchain and the `nix-project-dev` launcher. Consumer launcher locks keep that source name; they do not depend on the repository's folder name.

Two vendored files give a project a single entry point: `./scripts/dev` for its shell, `./scripts/dev COMMAND` for a command, and `./scripts/dev --profile NAME` for optional tools. The launcher filters evaluation inputs, holds a Nix root while the command runs, and releases disposable staging afterward. Ambiguous orphan stages are preserved rather than deleting a possibly live root. Each consumer owns its flake, profiles, source allowlist and any language setup. Consumers do not need this repository, Git, a system Python or a separate launcher installation to activate.

## Develop and test

Use Python 3.9 or newer and Git from your own environment. From this repository, run:

```sh
python3 -B -m unittest discover -s tests
```

The tests use a fixture in place of Nix and local Git repositories; they do not need a Nix installation or a network download. The root flake exposes only lazy library attributes, not a development environment. Run `./scripts/dev` in a consumer checkout to activate the dependencies selected by **that consumer's** flake and lock. Native Linux verification is TODO. The runtime sources and common launcher fixtures were extracted from Odin UI under its existing license.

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

Inspecting the root flake or importing `lib` does not build or download compilers. Selecting a derivation's identity evaluates its recipe; building that component or a consumer environment realizes its dependency closure. Optional Git, Node, Rust and SDK components stay lazy. The standard-library Python tests and `scripts/sync` never invoke Nix or fetch anything. The vendored launcher remains unchanged and uses each consumer's reviewed lock and existing Nix cache.

Git uses the unmodified binary-cached catalog package, retaining its own helper runtimes rather than selecting the optional source-built Rust/LLVM scope. The shared Odin, Python and native LLVM outputs remain unchanged from `v0.1.0`.

With Nix installed, verify the root shape and all declared component identities without building them:

```sh
nix --extra-experimental-features 'nix-command flakes' flake show --no-update-lock-file --all-systems
nix --extra-experimental-features 'nix-command flakes' eval --impure --no-update-lock-file --json \
  --expr 'import ./tests/toolchains.nix { flake = builtins.getFlake ("git+file://" + toString ./.); }'
```

See [the native toolchain](nix/llvm23/README.md) for compatibility holds and [the dependency selection](docs/dependencies.md) for update checks, migration costs and verification limits. The shared recipes were extracted from Odin Lint; its old copies and working roots must remain until that consumer completes adoption and verification.

## Maintain a consumer

From this repository, use `scripts/sync` with Python 3.9+ and Git. The example uses the current source commit; an update may instead select any reviewed full commit ID present in this repository.

```sh
revision=$(git rev-parse HEAD)
./scripts/sync update ../consumer --revision "$revision" --output ../consumer-launcher-update
./scripts/sync check ../consumer-launcher-update
git -C ../consumer-launcher-update status --short
```

The new detached worktree starts at the consumer's committed HEAD. Local edits to either launcher file or its lock stop the update. Unrelated uncommitted work stays in the original checkout. On first adoption, both files must already match the selected revision byte-for-byte. A legacy nonexecutable Python helper is made executable in the draft; the launcher itself must already be executable. After adoption both executable modes are checked. Later updates verify the previous lock and contents before preparing replacements. No update is downloaded or committed automatically. Review the diff, run the consumer's checks, and commit/integrate through its normal workflow. Remove the review worktree after integration.

The tracked lock is `nix-project-dev.lock.json`: logical source name, version, full revision and SHA-256 for each executable. It contains no filesystem paths to the maintainer's checkout. `scripts/sync check PROJECT` compares it and both executables with the **committed** source, offline. Activation never reads the lock. Consumer tests can independently check the vendored bytes against the lock without the owner repository.

Updates are assembled outside the active checkout. The requested output appears only after both files and the lock verify. If the updater is killed before handoff, the active checkout stays unchanged; an unfinished detached worktree in a temporary sibling may be removed with ordinary Git worktree cleanup after confirming it is unused. A maintainer needs the selected source commit in a local clone; sync never fetches it automatically. Flake pins and launcher-lock revisions are separate and may select the same release commit.
