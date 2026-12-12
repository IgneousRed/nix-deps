# Evaluation only: no compiler, environment or optional tool is realized.
{ flake }:
let
  identity = package: {
    version = package.version or "";
    derivation = package.drvPath;
    output = toString package;
  };
  selected = system:
    let
      toolchain = flake.lib.toolchain.${system};
      factory = flake.lib.mkToolchain { inherit system; };
      packages = {
        inherit (toolchain) odin python git nodejs raylib raylibStatic;
        inherit (toolchain.llvmPackages) clang llvm lld stdenv;
      };
    in assert toolchain.git.drvPath == flake.lib.pkgs.${system}.git.drvPath;
    assert builtins.all
      (name: packages.${name}.drvPath == (factory.${name} or factory.llvmPackages.${name}).drvPath)
      (builtins.attrNames packages);
    builtins.mapAttrs (_: identity) packages;
  # The output shape must remain inspectable even if nixpkgs cannot be fetched.
  lazy = (import ../flake.nix).outputs {
    nixpkgs = throw "Root flake inspection forced nixpkgs";
  };
  native = flake.lib.toolchain.aarch64-darwin;
  armPkgs = flake.lib.pkgs.aarch64-linux;
in
assert builtins.attrNames lazy == [ "lib" "packages" ];
assert builtins.attrNames lazy.lib.toolchain == [ "aarch64-darwin" "x86_64-linux" ];
assert builtins.attrNames lazy.packages == [ "aarch64-darwin" "aarch64-linux" "x86_64-linux" ];
assert !(builtins.tryEval (flake.lib.mkToolchain { system = "aarch64-linux"; })).success;
assert builtins.all (name: flake.packages.aarch64-linux.${name}.system == "aarch64-linux")
  [ "check-deps" "check-publication" ];
assert lazy.lib.systems == [ "aarch64-darwin" "x86_64-linux" ];
assert !(builtins.tryEval (flake.lib.mkToolchain { system = "x86_64-darwin"; })).success;
assert builtins.all (name:
  armPkgs.lib.hasInfix (builtins.unsafeDiscardStringContext "${armPkgs.python315}/bin/python3") flake.packages.aarch64-linux.${name}.text
  && armPkgs.lib.hasInfix (builtins.unsafeDiscardStringContext "${armPkgs.git}/bin") flake.packages.aarch64-linux.${name}.text)
  [ "check-deps" "check-publication" ];
assert native.odin.version == "dev-2026-11a";
assert native.native.version == "23.1.7";
assert flake.lib.pkgs.aarch64-darwin.z3.version == "5.4.1";
assert flake.lib.toolchain.x86_64-linux.llvmPackages.llvm.version == "22.1.8";
assert native.dependencies.sqlite.version == "3.55.0";
assert builtins.all (patch:
  !(flake.lib.pkgs.aarch64-darwin.lib.hasSuffix "-sqlite-3.53.3-fix-fts3corrupt4-test.patch" (toString patch)))
  native.dependencies.sqlite.patches;
assert native.dependencies.curl.version == "8.24.0";
assert native.dependencies.perlPackages.MozillaCA.version == "20261204";
assert native.dependencies.perlPackages.TimeDate.version == "2.36";
assert native.python.version == "3.15.2";
assert native.dependencies.rust.packages.stable.rustc.version == "1.100.1";
{
  # llvmPackages.llvm is the tool view, not the compiler bottle it links to.
  nativeLLVM = identity native.native;
  systems = builtins.listToAttrs (map (system: {
    name = system;
    value = selected system;
  }) flake.lib.systems);
  nativeDependencies = builtins.mapAttrs (_: identity)
    (builtins.removeAttrs native.dependencies [ "rust" "perlPackages" ]);
  rust = builtins.mapAttrs (_: identity) {
    inherit (native.dependencies.rust.packages.stable) rustc cargo;
  };
}
