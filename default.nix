# Build with nix-build -A iso on an x86_64 Linux machine.
let
  revision = "6aa7b2cef3e53e8098d6f01a7dc8f54b350f4957";
  nixpkgs = builtins.fetchTarball "https://codeload.github.com/NixOS/nixpkgs/tar.gz/${revision}";
  system = "x86_64-linux";
  build = module: (import (nixpkgs + "/nixos") {
    inherit system;
    configuration = { imports = [ ./os/sofa.nix module ]; };
  }).config.system.build;
in {
  iso = (build ({ modulesPath, lib, ... }: {
    imports = [ (modulesPath + "/installer/cd-dvd/iso-image.nix") ];
    isoImage.makeEfiBootable = true;
    isoImage.makeUsbBootable = true;
    isoImage.squashfsCompression = "zstd -Xcompression-level 5";
    image.baseName = lib.mkForce "sofaos-live-x86_64";
  })).isoImage;
  vm = (build {
    imports = [ ./os/persistent.nix ];
    virtualisation.vmVariant.virtualisation = {
      memorySize = 6144;
      cores = 4;
      diskSize = 24576;
      resolution = { x = 1280; y = 720; };
    };
  }).vm;
}
