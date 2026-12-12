{ pkgs, llvmPackages, cmake, zlib, sqlite, curl, libgit2 }:
let
  inherit (pkgs) lib;
  provider = builtins.readFile (builtins.fetchurl {
    url = "https://raw.githubusercontent.com/NixOS/nixpkgs/920ce8a5d3f6270a3aa75a88f17c2d6eb14c714c/pkgs/development/compilers/rust/1_100.nix";
    sha256 = "70c8a575fa4bd7f7f11db229c04d7f0651aa936d9be21be8a4b0a8a6f5eecee4";
  });
  anchor = "import ./default.nix";
  # Pass the locked function directly. Interpolating pkgs.path into the generated
  # file makes Nix copy the entire catalog into a second store path.
  family = import (builtins.toFile "rust-1_100.nix" (
    assert lib.assertMsg (builtins.length (lib.splitString anchor provider) == 2)
      "Review the Rust family provider import";
    "mkRust: " + lib.replaceStrings [ anchor ] [ "mkRust" ] provider
  )) (import (pkgs.path + "/pkgs/development/compilers/rust/default.nix"));
  selected = set: set // { rust_1_100 = rust; llvmPackages_23 = llvmPackages; };
  base = pkgs.callPackage family {
    llvmPackages_23 = llvmPackages;
    pkgsBuildBuild = selected pkgs.pkgsBuildBuild;
    pkgsBuildHost = selected pkgs.pkgsBuildHost;
    pkgsBuildTarget = selected pkgs.pkgsBuildTarget;
    pkgsHostTarget = selected pkgs.pkgsHostTarget;
    pkgsTargetTarget = selected pkgs.pkgsTargetTarget;
  };
  rust = base // {
    packages = base.packages // {
      stable = base.packages.stable.overrideScope (_final: previous: {
        rustc-unwrapped = (previous.rustc-unwrapped.override {
          inherit cmake zlib;
          python3 = pkgs.python315;
        }).overrideAttrs (old: {
          # Upstream provider correction for the unpatched 1.100 bootstrap.
          # Preserve fatal warnings, source patches, LLVM and all test flags.
          env = (old.env or { }) // { RUST_MIN_STACK = 17 * 1024 * 1024; };
        });
        cargo = previous.cargo.override {
          inherit cmake zlib sqlite curl libgit2;
          python3 = pkgs.python315;
          pkgsHostHost = pkgs.pkgsHostHost // { inherit curl; };
        };
      });
    };
  };
in
assert lib.assertMsg pkgs.stdenv.hostPlatform.isDarwin
  "This portable native Rust family has only been selected for Darwin";
rust
