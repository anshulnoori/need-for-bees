{
  perSystem = {pkgs, ...}: let
    inherit (pkgs) rPackages fetchurl;
    # bcpa and aof were archived on CRAN in 2022, so they are built from the archive.
    bcpa = rPackages.buildRPackage {
      name = "bcpa-1.1";
      src = fetchurl {
        url = "https://cran.r-project.org/src/contrib/Archive/bcpa/bcpa_1.1.tar.gz";
        hash = "sha256-Wd0LMNoSgwZvqtzSQ98Pg0YeJeQ6i0htygrcr9Noi2c=";
      };
      propagatedBuildInputs = [rPackages.Rcpp rPackages.plyr];
    };
    aof = rPackages.buildRPackage {
      name = "aof-0.1.2";
      src = fetchurl {
        url = "https://cran.r-project.org/src/contrib/Archive/aof/aof_0.1.2.tar.gz";
        hash = "sha256-ESypur4tnNrx03UNdqbpiyWWrzajB48Uwo2AunmJohQ=";
      };
      propagatedBuildInputs = [bcpa];
    };
    R = pkgs.rWrapper.override {packages = [aof];};
  in {
    devShells.r = pkgs.mkShellNoCC {
      packages = [R];
    };
  };
}
