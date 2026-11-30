{
  description = "karu-- curly hair detector";
  inputs = {
    nixpkgs.url = "github:nixos/nixpkgs/02f754064dce1a8c2b4b301f25c43b44fe2bbfd";
    flake-parts.url = "github:hercules-ci/flake-parts/ea2630b7470978622c7689a1ff75d2b389175399";
    flake-parts.inputs.nixpkgs-lib.follows = "nixpkgs";
  };
  outputs = inputs@{ flake-parts, ... }:
    flake-parts.lib.mkFlake { inherit inputs; } {
      systems = [ "x86_64-linux" ];
      perSystem = { pkgs, ... }: 
        let 
          mkPythonEnv = { extraPackages ? (_: []) }:
            pkgs.python314.withPackages (ps: with ps; [
              numpy torch torchvision pillow
            ] ++ extraPackages ps);
        in {
        devShells.default = pkgs.mkShell {
          packages = [ (mkPythonEnv {
            extraPackages = (ps: with ps; [
              ipython matplotlib
            ]);
          }) ];
        };
      };
    };
}
