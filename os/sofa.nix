{ pkgs, ... }:
let
  screen = pkgs.kdePackages.plasma-bigscreen;
  python = pkgs.python3.withPackages (p: [ p.pyside6 ]);
  launcher = name: script: pkgs.writeShellScriptBin name ''
    export PATH="${pkgs.gnupg}/bin:${pkgs.flatpak}/bin:$PATH"
    export QT_PLUGIN_PATH="${pkgs.qt6.qtbase}/${pkgs.qt6.qtbase.qtPluginPrefix}:${pkgs.qt6.qtwayland}/${pkgs.qt6.qtbase.qtPluginPrefix}''${QT_PLUGIN_PATH:+:$QT_PLUGIN_PATH}"
    exec ${python}/bin/python ${../store}/${script} --fullscreen "$@"
  '';
  store = launcher "sofa-store" "sofa.py";
  home = launcher "sofa-home" "home.py";
  homeEntry = pkgs.makeDesktopItem {
    name = "sofa-home";
    desktopName = "LonghornSofaOS Home";
    exec = "${home}/bin/sofa-home";
    icon = "go-home";
    categories = [ "AudioVideo" ];
  };
  entry = pkgs.makeDesktopItem {
    name = "sofa-store";
    desktopName = "LonghornSofaOS App Store";
    exec = "${store}/bin/sofa-store";
    icon = "system-software-install";
    categories = [ "System" "PackageManager" ];
  };
in {
  environment.etc."xdg/autostart/sofa-home.desktop".text = ''
    [Desktop Entry]
    Type=Application
    Name=LonghornSofaOS Home
    Exec=${home}/bin/sofa-home --autostart
    Terminal=false
  '';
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
  environment.systemPackages = [ screen pkgs.libcec store entry home homeEntry ];
  fonts.packages = [ pkgs.noto-fonts ];
  system.stateVersion = "26.11";
}
