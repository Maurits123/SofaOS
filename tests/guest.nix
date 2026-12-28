# Temporary probe for the disposable GitHub Actions guest only.
{ pkgs, ... }:
{
  systemd.services.sofa-check = {
    wantedBy = [ "multi-user.target" ];
    path = [ pkgs.util-linux pkgs.flatpak pkgs.systemd pkgs.gnugrep pkgs.coreutils ];
    script = ''
      exec > /dev/ttyS1 2>&1
      state=/home/viewer/.local/state/sofaos
      log=$state/setup.log
      phase=$(cat /var/lib/boot-phase || echo offline)
      echo SOFATEST start "$phase"
      trap 'echo SOFATEST diagnostic; tail -15 "$log" || true; journalctl -b --user-unit=sofa-setup.service -n 15 --no-pager || true; systemctl poweroff --no-block' EXIT
      for i in $(seq 1 105); do
        echo SOFATEST poll "$i"
        if [ "$i" = 3 ]; then
          systemctl --failed --no-pager || true
          loginctl list-sessions --no-pager || true
          journalctl -b -u display-manager -u user@1000 -n 25 --no-pager || true
          journalctl -b --user-unit=sofa-setup.service -n 15 --no-pager || true
        fi
        if [ "$phase" = offline ] && [ "$i" -gt 22 ]; then exit 1; fi
        if [ -f "$log" ]; then
          echo SOFATEST "$(tail -1 "$log")"
          if [ "$phase" = offline ]; then
            if grep -q 'Retry in' "$log"; then break; fi
          elif grep -q 'Initial setup complete' "$log"; then
            break
          fi
        fi
        sleep 5
      done
      as_viewer() {
        runuser -u viewer -- env HOME=/home/viewer XDG_RUNTIME_DIR=/run/user/$(id -u viewer) "$@"
      }
      case $phase in
        offline)
          grep -q 'Retry in' "$log"
          echo online > /var/lib/boot-phase
          ;;
        online)
          grep -q 'Initial setup complete' "$log"
          echo reboot > /var/lib/boot-phase
          ;;
        reboot|removed)
          sleep 15
          as_viewer systemctl --user show sofa-setup -p Result | grep -x Result=success
          ;;
      esac
      as_viewer flatpak list --user --app --columns=application > /tmp/list
      cat /tmp/list
      if [ "$phase" != offline ]; then
        grep -Fx org.mozilla.firefox /tmp/list
        grep -Fx org.jellyfin.JellyfinDesktop /tmp/list
        if [ "$phase" = removed ]; then
          if grep -Fx org.videolan.VLC /tmp/list; then exit 1; fi
        else
          grep -Fx org.videolan.VLC /tmp/list
        fi
      fi
      if [ "$phase" = reboot ]; then
        as_viewer flatpak uninstall --user -y --noninteractive --app org.videolan.VLC
        echo removed > /var/lib/boot-phase
      fi
      echo SOFATEST PASS "$phase"
    '';
  };
}
