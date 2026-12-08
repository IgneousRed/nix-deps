{
  description = "Pinned, lazy shared Nix toolchains and the nix-project-dev launcher";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/9de57ddbd4f8f6001f08020a2db0187e2e499888";

  outputs = { nixpkgs, ... }:
    let
      systems = [ "aarch64-darwin" "x86_64-linux" ];
      maintenanceSystems = systems ++ [ "aarch64-linux" ];
      packageSets = builtins.listToAttrs (map (system: {
        name = system;
        value = import nixpkgs { inherit system; };
      }) maintenanceSystems);
      mkToolchain = { system }:
        assert builtins.elem system systems;
        let pkgs = packageSets.${system};
        in if system == "aarch64-darwin" then
          import ./nix/llvm23/llvm23-toolchain.nix { inherit pkgs; }
        else (import ./nix/toolchain.nix { inherit pkgs; }) // {
          python = pkgs.python315;
          git = pkgs.git;
          nodejs = pkgs.nodejs_26;
        };
    in {
      packages = builtins.listToAttrs (map (system: {
        name = system;
        value = let
          pkgs = packageSets.${system};
          # ARM Linux is maintenance-only, not a supported native Odin toolchain.
          toolchain = if builtins.elem system systems then mkToolchain { inherit system; }
            else { python = pkgs.python315; git = pkgs.git; };
          command = name: script: pkgs.writeShellScriptBin name ''
            export PATH=${toolchain.git}/bin:$PATH
            exec ${toolchain.python}/bin/python3 -I ${script} "$@"
          '';
        in {
          check-publication = command "check-publication" ./tool/check-publication;
          check-deps = command "check-deps" ./tool/check-deps;
        };
      }) maintenanceSystems);
      # Maintenance packages are lazy; root inspection realizes no tools.
      # Consumers select components explicitly and share this exact package set.
      lib = {
        inherit systems mkToolchain;
        inherit nixpkgs;
        pkgs = packageSets;
        toolchain = builtins.listToAttrs (map (system: {
          name = system;
          value = mkToolchain { inherit system; };
        }) systems);
      };
    };
}
