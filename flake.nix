{
  description = "Development environment for the shared project launcher";
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/619c39f6eac5d1ed6b8f073a9414baf7034b2356";
  inputs.toolchainSource = {
    url = "github:IgneousRed/odin-lint/6cca8868fa34b8ddd291e358ae640571a60c80e4";
    flake = false;
  };

  outputs = { nixpkgs, toolchainSource, ... }:
    let
      pkgs = import nixpkgs { system = "aarch64-darwin"; };
      tools = import (toolchainSource + "/nix/llvm23/llvm23-toolchain.nix") { inherit pkgs; };
      manifest = pkgs.writeTextDir "share/project-environment.json" (builtins.toJSON {
        schema = 1;
        variables = {};
        unset = [ "PYTHONHOME" "PYTHONPATH" "VIRTUAL_ENV" ];
      });
    in {
      packages.aarch64-darwin.dev-environment = pkgs.buildEnv {
        name = "nix-project-dev-environment";
        paths = [ tools.python tools.git manifest ];
      };
    };
}
