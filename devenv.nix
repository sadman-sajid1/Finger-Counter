{ pkgs, lib, config, inputs, ... }:

{
  env.GREET = "devenv";

  packages = with pkgs; [
    cowsay
    python312Packages.opencv4
    python312Packages.numpy
  ];

  languages.python={
    enable = true;
    package = pkgs.python312;
    venv = {
      enable = true;
      requirements = ''
          opencv-contrib-python
          mediapipe
          numpy
        '';
    };
    uv = {
      enable = true;
    };
    };

  scripts.hello.exec = ''
    echo hello from $GREET
  '';

  enterShell = ''
    hello         # Run scripts directly
    git --version # Use packages
  '';

  # https://devenv.sh/tasks/
  # tasks = {
  #   "myproj:setup".exec = "mytool build";
  #   "devenv:enterShell".after = [ "myproj:setup" ];
  # };

  enterTest = ''
    echo "Running tests"
    git --version | grep --color=auto "${pkgs.git.version}"
  '';
}
