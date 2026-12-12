{ pkgs, python3 ? pkgs.python315, perl ? pkgs.perl,
  zstd ? pkgs.zstd, cctools ? pkgs.cctools, sigtool ? pkgs.darwin.sigtool }:
assert pkgs.lib.assertMsg (pkgs.stdenv.hostPlatform.system == "aarch64-darwin")
  "The LLVM 23 bottles support Apple Silicon macOS 26 or later";
let
  inherit (pkgs) lib;
  version = "23.1.7";
  # The original pair uses Z3 5.4.1. LLVM 23.1.7_1 expects Z3 5.5.0.
  fetch = name: digest: hash: pkgs.fetchurl {
    name = name + "-${version}-arm64-tahoe.bottle.tar.gz";
    url = "https://ghcr.io/v2/homebrew/core/${name}/blobs/sha256:${digest}";
    inherit hash;
    curlOptsList = [ "--header" "Authorization: Bearer QQ==" ];
  };
  llvmArchive = fetch "llvm" "18db9b8efac1f1b49a88753718257f9652c0423c8c89025c1beb545359555a40" "sha256-GNubjvrB8bSaiHU3GCV/llLAQjyMiQJcG+tUU1lVWkA=";
  lldArchive = fetch "lld" "e4ea9414f5016fa815661cdedc81f248c53718342842f41f32ae64cf47fcce9d" "sha256-5OqUFPUBb6gVZhze3IHySMU3GDQoQvQfMq5kz0f8zp0=";
  unpackScript = builtins.path { path = ./unpack-llvm.py; name = "unpack-llvm.py"; };
  relocateScript = builtins.path { path = ./relocate-llvm.py; name = "relocate-llvm.py"; };
  auxiliary = pkgs.runCommand "llvm-auxiliary-${version}" { nativeBuildInputs = [ pkgs.makeWrapper ]; } ''
    mkdir -p "$out/bin"
    for program in ${native}/bin/*; do
      if head -c 2 "$program" | grep -q '^#!'; then
        case "$(basename "$program")" in set-xcode-analyzer) continue ;; esac
        case "$(head -n 1 "$program")" in
          *perl*) interpreter=${perl}/bin/perl ;;
          *python*) interpreter=${python3}/bin/python3 ;;
          *) echo "Unsupported auxiliary interpreter: $program" >&2; exit 1 ;;
        esac
        makeWrapper "$interpreter" "$out/bin/$(basename "$program")" \
          --prefix PATH : ${lib.makeBinPath [ python3 perl ]}:${native}/libexec --add-flags "$program"
      fi
    done
  '';
  native = pkgs.stdenvNoCC.mkDerivation {
  pname = "llvm-native";
  inherit version;
  nativeBuildInputs = [ pkgs.python315 cctools sigtool ];
  dontUnpack = true;
  dontConfigure = true;
  dontBuild = true;
  dontFixup = true;
  installPhase = ''
    python3 ${unpackScript} "$out" ${version} ${llvmArchive} ${lldArchive}
    python3 ${relocateScript} "$out" ${version} ${lib.getLib pkgs.z3} ${lib.getLib zstd}
    for program in "$out"/bin/*; do
      if head -c 2 "$program" | grep -q '^#!'; then chmod a-x "$program"; fi
    done
    "$out/bin/clang" --version
    "$out/bin/llvm-config" --version
    "$out/bin/ld64.lld" --version
    "$out/bin/wasm-ld" --version
  '';
  passthru = {
    isClang = true; langC = true; langCC = true; libllvm = native;
    hardeningUnsupportedFlagsByTargetPlatform = pkgs.llvmPackages_23.clang-unwrapped.hardeningUnsupportedFlagsByTargetPlatform; inherit llvmArchive lldArchive auxiliary;
    unsupportedAuxiliary = [ "set-xcode-analyzer (requires Xcode and PyObjC)" ];
  };
  meta = {
    description = "LLVM, Clang and LLD ${version} native tools; auxiliary interpreters are a separate package";
    priority = 20;
    platforms = [ "aarch64-darwin" ];
    license = lib.licenses.asl20;
  };
};
in native
