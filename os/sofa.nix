{ pkgs, ... }:
let
  screen = pkgs.kdePackages.plasma-bigscreen;
  python = pkgs.python3.withPackages (p: [ p.pyside6 ]);
  store = pkgs.writeShellScriptBin "sofa-store" ''
    export QT_PLUGIN_PATH="${pkgs.qt6.qtbase}/${pkgs.qt6.qtbase.qtPluginPrefix}:${pkgs.qt6.qtwayland}/${pkgs.qt6.qtbase.qtPluginPrefix}''${QT_PLUGIN_PATH:+:$QT_PLUGIN_PATH}"
    exec ${python}/bin/python ${../store}/sofa.py --fullscreen "$@"
  '';
  entry = pkgs.makeDesktopItem {
    name = "sofa-store";
    desktopName = "SofaOS App Store";
    exec = "${store}/bin/sofa-store";
    icon = "system-software-install";
    categories = [ "System" "PackageManager" ];
  };
in {
  networking.hostName = "sofaos";
  networking.networkmanager.enable = true;
  services.xserver.enable = true;
  services.desktopManager.plasma6.enable = true;
  services.displayManager = {
    sddm.enable = true;
    defaultSession = "plasma-bigscreen-wayland";
    sessionPackages = [ screen ];
    autoLogin = { enable = true; user = "viewer"; };
  };

  users.users.viewer = {
    isNormalUser = true;
    extraGroups = [ "networkmanager" ];
  };
  # The Bigscreen header imports org.kde.kdeconnect even without a paired phone.
  programs.kdeconnect = { enable = true; openFirewall = false; };
  environment.sessionVariables.QML_IMPORT_PATH = [
    "${pkgs.kdePackages.kdeconnect-kde}/${pkgs.qt6.qtbase.qtQmlPrefix}"
    "${pkgs.kdePackages.kirigami-addons}/${pkgs.qt6.qtbase.qtQmlPrefix}"
  ];
  services.flatpak.enable = true;
  services.pipewire = { enable = true; pulse.enable = true; };
  hardware.graphics.enable = true;
  hardware.bluetooth.enable = true;
  services.udev.packages = [ screen ];
  environment.systemPackages = [ screen pkgs.libcec store entry ];
  fonts.packages = [ pkgs.noto-fonts ];
  system.stateVersion = "26.11";
}
