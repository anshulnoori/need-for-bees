{lib, ...}: {
  perSystem = {pkgs, ...}: let
    # nixpkgs caches binary packages only for its default Python (3.14 today).
    python = pkgs.python3;
    src = lib.fileset.toSource {
      root = ../.;
      fileset = lib.fileset.unions [
        ../pyproject.toml
        ../data
        ../src
        ../tests
      ];
    };
    # The check uses nixpkgs' NumPy and SciPy so it builds without network access.
    # The tests do not import Matplotlib. Day-to-day work uses uv.lock's versions.
    testPython = python.withPackages (ps: [ps.numpy ps.scipy ps.pytest]);
  in {
    checks.beemodel-test = pkgs.stdenvNoCC.mkDerivation {
      name = "beemodel-test";
      inherit src;
      nativeBuildInputs = [testPython];
      buildPhase = ''
        export HOME=$TMPDIR PYTHONPATH=$PWD/src
        python -m pytest -p no:cacheprovider
      '';
      installPhase = "touch $out";
    };

    devShells.python = pkgs.mkShellNoCC {
      packages = [python pkgs.uv];
      # uv uses the Nix Python instead of downloading its own, and the PyPI
      # wheels for NumPy and SciPy find libstdc++ and zlib on NixOS.
      shellHook =
        ''
          export UV_PYTHON=${lib.getExe python}
          export UV_PYTHON_DOWNLOADS=never
        ''
        + lib.optionalString pkgs.stdenv.hostPlatform.isLinux ''
          export LD_LIBRARY_PATH=${lib.makeLibraryPath [pkgs.stdenv.cc.cc.lib pkgs.zlib]}''${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}
        '';
    };
  };
}
