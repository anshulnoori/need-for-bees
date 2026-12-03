{lib, ...}: {
  perSystem = {pkgs, ...}: let
    texlive = pkgs.texliveMedium.withPackages (ps: [
      ps.biblatex
      ps.biber
      ps.latexmk
      ps.pdfpages
      ps.tcolorbox
      ps.tikzfill
      ps.pdfcol
      ps.siunitx
      ps.zref
      ps.enumitem
      ps.cleveref
    ]);
    # The appendix lists code from src/, so the build sees both directories.
    src = lib.fileset.toSource {
      root = ../.;
      fileset = lib.fileset.unions [../report ../src];
    };
  in {
    # nix build .#report writes result/main.pdf and result/infographic.pdf.
    packages.report = pkgs.stdenvNoCC.mkDerivation {
      name = "need-for-bees-report";
      inherit src;
      nativeBuildInputs = [texlive];
      buildPhase = ''
        export HOME=$TMPDIR SOURCE_DATE_EPOCH=0
        cd report
        latexmk
        # Print the page-limit warnings from report/main.tex, if any.
        grep -A1 'Page limit' build/main.log || true
      '';
      installPhase = ''
        mkdir -p "$out"
        cp build/main.pdf build/infographic.pdf "$out/"
      '';
    };

    devShells.report = pkgs.mkShellNoCC {
      packages = [texlive];
    };
  };
}
