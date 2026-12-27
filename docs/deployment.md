# Persistent SofaOS deployment

## Dedicated PC

Use a separate x86-64 HDMI computer with a persistent home directory, a keyboard for recovery, internet access and enough storage for applications and runtimes. Start at 1080p. Leave the Samsung firmware intact. Verify the exact model and available inputs before buying a remote adapter.

1. Boot and verify a standard NixOS installation on the PC. Keep a working boot generation, a backup, a separate administrator account and the machine's existing hardware, bootloader and filesystem configuration. The project is tested against the Nixpkgs revision in `default.nix`. Review module compatibility on other revisions.
2. Place the reviewed project tree under `/etc/nixos/SofaOS`, including `os/` and `store/`. Keep secrets, private drafts and build output outside that tree. Check for conflicts with an existing `viewer` user, display manager, autologin, hostname, desktop or sound configuration. Retain the host's original `system.stateVersion` by removing the development default from the imported copy of `os/sofa.nix` if different.
3. Add these paths to the existing `imports` list in `/etc/nixos/configuration.nix`. Include each module once.

   ```nix
   ./SofaOS/os/sofa.nix
   ./SofaOS/os/persistent.nix
   ```

4. For a conventional channel-based system run `sudo nixos-rebuild build`. Inspect the result, then use `sudo nixos-rebuild boot` and reboot with the keyboard attached. Select the previous generation in the boot menu if login fails. Automatic viewer login exposes that account to anyone with physical access. Keep administrative access separate.
5. Open Settings in SofaOS and check app setup. The first login needs internet for Flathub downloads. The built-in home screen and store work offline. Verify app startup, return to the launcher, reboot and confirm the inventory. Sign into subscriptions only on trusted hardware. Never commit credentials, profile data, virtual disks or images.

## What the viewer service does

Only `os/persistent.nix` adds the user unit. It runs as **viewer** with a persistent home. Each app gets a marker under `$XDG_STATE_HOME/sofaos` (normally `~/.local/state/sofaos`) once installed or found in the user inventory. Existing installations count as complete. A later removal leaves its marker intact. Reinstall manually from App Store. Preserve this state when migrating the viewer home.

The setup log retains 40 lines. Settings shows the latest entries. For diagnostics run these commands as the logged-in viewer.

```sh
systemctl --user status sofa-setup.service
journalctl --user -u sofa-setup.service -b
flatpak remotes --user --show-details
flatpak list --user --app
```

Setup retries pending apps after 15 seconds, 60 seconds, 5 minutes and then every 15 minutes. A stopped service can be started with `systemctl --user start sofa-setup.service`. For an offline test, disconnect before the first login in a disposable VM. Observe a retry, reconnect and wait for completion. Reboot with the same disk, remove VLC from the store and reboot again. Verify VLC stays absent.

New installations use the [Flathub repository descriptor](https://dl.flathub.org/repo/flathub.flatpakrepo). SofaOS checks the user remote URL, GPG commit and summary verification settings and the primary signing key in the remote keyring before installing. See the [Flatpak reference](https://docs.flatpak.org/en/latest/flatpak-command-reference.html). On a mismatch, inspect the configuration and verify the official key independently before making changes. Never disable signature checks. A legitimate key rotation requires reviewing the pin in `store/flathub.py` and rerunning the isolated test.

## TV checks

Record TV model and firmware, GPU, HDMI input and audio destination. Test sound, sleep and wake, input switching, CEC navigation and Back separately. Check Netflix and YouTube TV in the native apps first, then separately with a signed-in Firefox session. Record actual playback resolution and audio output for each path. A QEMU boot cannot verify these features.
