# nix-deps

This repository maintains the `nix-project-dev` launcher. Consumer locks keep that source name; they do not depend on the repository's folder name.

Two vendored files give a project a single entry point: `./scripts/dev` for its shell, `./scripts/dev COMMAND` for a command, and `./scripts/dev --profile NAME` for optional tools. The launcher filters evaluation inputs, holds a Nix root while the command runs, and releases disposable staging afterward. Ambiguous orphan stages are preserved rather than deleting a possibly live root. Each consumer owns its flake, profiles, source allowlist and any language setup. Consumers do not need this repository, Git, a system Python or a separate launcher installation to activate.

## Develop and test

Use Python 3.9 or newer and Git from your own environment. From this repository, run:

```sh
python3 -B -m unittest discover -s tests
```

The tests use a fixture in place of Nix and local Git repositories; they do not need a Nix installation or a network download. This repository supplies the launcher, not a development flake. Run `./scripts/dev` in a consumer checkout to activate the dependencies selected by **that consumer's** flake and lock. Native Linux verification is TODO. The runtime sources and common launcher fixtures were extracted from Odin UI under its existing license.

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

Updates are assembled outside the active checkout. The requested output appears only after both files and the lock verify. If the updater is killed before handoff, the active checkout stays unchanged; an unfinished detached worktree in a temporary sibling may be removed with ordinary Git worktree cleanup after confirming it is unused. The source project has no remote during the local rollout.
