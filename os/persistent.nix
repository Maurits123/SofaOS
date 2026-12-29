# Import alongside sofa.nix only on machines with persistent viewer storage.
{ pkgs, ... }:
{
  environment.etc."sofaos/persistent".text = "viewer\n";
  systemd.user.services.sofa-setup = {
    description = "Install the viewer's initial LonghornSofaOS applications";
    wantedBy = [ "default.target" ];
    unitConfig.ConditionUser = "viewer";
    path = [ pkgs.flatpak pkgs.gnupg ];
    serviceConfig = {
      Type = "simple";
      ExecStart = "${pkgs.python3}/bin/python ${../store}/setup_apps.py";
      Restart = "on-failure";
      RestartSec = "5min";
      UMask = "0077";
    };
  };
}
