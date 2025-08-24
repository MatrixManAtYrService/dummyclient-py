{
  description = "Python client application for dummyserver generated from OpenAPI spec";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };

  outputs = { self, nixpkgs, flake-utils }:
    flake-utils.lib.eachDefaultSystem (system:
      let
        pkgs = import nixpkgs {
          inherit system;
          config.allowUnfree = true;
        };

        python = pkgs.python3.withPackages (ps: with ps; [
          requests
          urllib3
          python-dateutil
          pydantic
          typing-extensions
        ]);

        generateScript = pkgs.writeScriptBin "generate" ''
          #!${pkgs.bash}/bin/bash
          set -e
          
          echo "🔧 Generating Python client from OpenAPI specification..."
          
          # Clean up any existing generated code
          if [ -d "generated" ]; then
            rm -rf generated
          fi
          
          # Generate Python client using openapi-generator-cli
          ${pkgs.openapi-generator-cli}/bin/openapi-generator-cli generate \
            -i dummy.openapi.json \
            -g python \
            -o generated \
            --package-name dummy_server_client \
            --additional-properties=packageName="dummy_server_client",packageVersion="1.0.0"
          
          echo "✅ Python client generated in ./generated/"
          echo ""
          echo "💡 Next steps:"
          echo "  - nix run .#client  # Run the Python client demo"
          echo "  - ls generated/     # Explore the generated code"
        '';

        clientScript = pkgs.writeScriptBin "client" ''
          #!${pkgs.bash}/bin/bash
          set -e
          
          # Check if generated code exists
          if [ ! -d "generated" ]; then
            echo "❌ Generated code not found. Run 'nix run .#generate' first."
            exit 1
          fi
          
          # Set PYTHONPATH to include the generated client
          export PYTHONPATH="$(pwd)/generated:$(pwd)/src:$PYTHONPATH"
          
          echo "🚀 Running Python client demo..."
          echo "Using PYTHONPATH: $PYTHONPATH"
          echo ""
          
          # Run the Python client
          ${python}/bin/python src/main.py
        '';

      in
      {
        apps = {
          generate = {
            type = "app";
            program = "${generateScript}/bin/generate";
          };

          client = {
            type = "app"; 
            program = "${clientScript}/bin/client";
          };

          default = {
            type = "app";
            program = "${clientScript}/bin/client";
          };
        };

        devShells.default = pkgs.mkShell {
          buildInputs = with pkgs; [
            # Tools for development/debugging
            openapi-generator-cli
            python
            
            # JSON tools for debugging
            jq
          ];
          
          shellHook = ''
            echo "🚀 Dummy Client Python Development Environment"
            echo "============================================="
            echo ""
            echo "📋 Available commands:"
            echo "  - nix run .#generate   : Generate Python client from OpenAPI spec"
            echo "  - nix run .#client     : Run the Python client demo"  
            echo "  - nix run              : Run the Python client demo (default)"
            echo ""
            echo "🔧 Development workflow:"
            echo "  1. nix run .#generate  # Generate the client code"
            echo "  2. nix run .#client    # Test the client"
            echo ""
            echo "🌐 Make sure the server is running:"
            echo "  cd ../dummyserver && nix run"
            echo ""
            echo "🎯 This project tests if the C client patches are needed"
            echo "   by using the Python generator on the same OpenAPI spec."
          '';
        };
      }
    );
}