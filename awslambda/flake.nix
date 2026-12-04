{
  description = "ONNX model on AWS Lambda, built with Nix";
  inputs.nixpkgs.url = "github:nixos/nixpkgs/02f754064dce1a8c2b4b301f25c43b44fe2bbfd";
  outputs = { self, nixpkgs }:
    let
      system = "x86_64-linux";
      pkgs = import nixpkgs { inherit system; };
      python = pkgs.python314;
      pythonEnv = python.withPackages (ps: [
        ps.onnxruntime
        ps.numpy
        ps.pillow
        ps.awslambdaric
      ]);
      rie = pkgs.aws-lambda-rie;
      app = pkgs.runCommand "lambda-app" {} ''
        mkdir -p $out/var/task
        cp ${./lambda.py}           $out/var/task/lambda.py
        cp ${./hair_classifier_v1.onnx}          $out/var/task/hair_classifier_v1.onnx
        cp ${./hair_classifier_v1.onnx.data}     $out/var/task/hair_classifier_v1.onnx.data
      '';
      entrypoint = pkgs.writeShellScriptBin "entrypoint" ''
        if [ -z "$AWS_LAMBDA_RUNTIME_API" ]; then
          exec ${rie}/bin/aws-lambda-rie ${pythonEnv}/bin/python -m awslambdaric "$@"
        else 
          exec ${pythonEnv}/bin/python -m awslambdaric "$@"
        fi
      '';
    in {
      packages.${system} = {
        image = pkgs.dockerTools.buildLayeredImage {
          name = "onnx-lambda";
          tag = "latest";
          maxLayers = 120;
          contents = [ pythonEnv rie entrypoint app pkgs.cacert ];
          extraCommands = ''
            mkdir -m 1777 tmp
          '';
          config = {
            Entrypoint = [ "${entrypoint}/bin/entrypoint" ];
            Cmd = [ "lambda.handler" ];
            WorkingDir = "/var/task";
            Env = [
              "LAMBDA_TASK_ROOT=/var/task"
              "AWS_LAMBDA_LOG_FORMAT=JSON"
              "SSL_CERT_FILE=${pkgs.cacert}/etc/ssl/certs/ca-bundle.crt"
              "NIX_SSL_CERT_FILE=${pkgs.cacert}/etc/ssl/certs/ca-bundle.crt"
            ];
          };
        };
        default = self.packages.${system}.image; 
      };
      devShells.${system}.default = pkgs.mkShell {
        packages = [ pythonEnv rie pkgs.dive pkgs.nix-tree ];
        shellHook = ''
          echo "python: $(python --version)" 
        '';
      };
    };
      
}
