# Maintenance

Public source: `IgneousRed/nix-deps`. Private planning: the independent
`.private/` repository at `IgneousRed/nix-deps-private` (never a build input).

Run `python3 -B -m unittest discover -s test`, `sh -n tool/dev`, and
`python3 -B tool/check-publication --staged` before committing. Evaluate
`test/toolchains.nix` when changing Nix recipes; compare exact toolchain
identities before realizing large dependencies. Keep optional tools lazy.

Consumers may track the two first-party bootstrap files `tool/dev` and
`tool/environment-exec.py`, pinned by `nix-project-dev.lock.json` through
`tool/sync`. This is a narrow bootstrap exception, not permission to vendor
third-party dependencies. Shared maintenance commands come from the flake.

`push` includes release: bump root `VERSION`, commit on `main`, push both
approved repositories, create an annotated `vVERSION` tag and publish its
GitHub Release. Do not rewrite existing release history for public verification
gaps moved from `notes/` to `doc/`.
