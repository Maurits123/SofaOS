# SofaOS

A living room Linux system for an x86-64 computer connected to a TV over HDMI. The first target is a Samsung TV. Its existing firmware and Smart Hub stay available when you leave that HDMI input.

![Windows preview of the SofaOS app store](docs/preview.png)

## Boot the live TV environment on Windows

![SofaOS booted into Plasma Bigscreen in QEMU](docs/home.png)

The [verified development build](https://github.com/Maurits123/SofaOS/actions/runs/52150695972) reached this screen in a diskless QEMU VM. An earlier image lacked the KDE Connect module and failed at startup. Use run **52150695972** or a newer tested build. The [ISO artifact](https://github.com/Maurits123/SofaOS/actions/runs/52150695972/artifacts/17991643828) expires after seven days. Rebuild with **Actions → Check SofaOS → Run workflow → Build the live ISO**.

1. Use Windows with WSL 2, Ubuntu, WSLg and nested virtualization. Verify that Ubuntu has a working `/dev/kvm`. On a new Ubuntu installation, run the following once, then start a new login session.

   ```sh
   sudo apt update
   sudo apt install qemu-system-x86 qemu-system-gui
   sudo usermod -aG kvm "$USER"
   ```

2. Extract `result/iso/sofaos-live-x86_64.iso` from the artifact and put the ISO beside `boot-tv.cmd`. Compare its SHA-256 with the archive's `SHA256SUMS` using `Get-FileHash .\sofaos-live-x86_64.iso` in PowerShell.
3. Double-click **boot-tv.cmd**. Let the default boot entry start. Search for **SofaOS App Store** in Bigscreen. Use arrows, Enter and Escape. Closing the VM discards all changes.

The launcher uses two virtual CPUs, 2304 MiB RAM, a virtual network adapter, and no disk or shared host folders. It is intended for navigation and basic testing. Larger Flatpak runtimes can exhaust writable memory. Use the persistent development VM for app installation tests. The launcher does not pass through audio or HDMI-CEC hardware.

## Try the app store on Windows

Install Python 3.13, then double-click **preview.cmd**. The launcher creates a local virtual environment and installs PySide6 Essentials on first run. Preview changes are in memory. No Linux apps are installed on Windows.

| Control | Action |
| --- | --- |
| Arrows | Move focus |
| Enter or OK | Select an app or an action |
| Backspace or Escape | Cancel, return, or close |
| R | Refresh installed apps |
| F11 | Toggle full screen |

Try **Jellyfin → Install → Right → Confirm**. Selecting the app again gives you Open, Update and Remove. Changes require explicit confirmation. In preview, Open explains that actual launches need Linux.

## Run on a Linux desktop

Use a normal desktop account with Python 3.13, a working Flatpak installation, Qt runtime libraries, and internet access. On a machine that already has PySide6 you can skip the virtual environment.

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python store/sofa.py --fullscreen
```

Use `--preview` for simulation. In live mode the first install adds [Flathub](https://flathub.org/) if absent. The store uses the per-user remote named `flathub`. Check its URL with `flatpak remotes --user --show-details` if you already use that name. The catalog covers eight apps. Installed status counts only these user-level apps. Updates and installations accept the package's default permissions and dependencies. Removal preserves local data. Some apps require a pointer or keyboard.

## Build the system

The pinned [NixOS](https://github.com/NixOS/nixpkgs/tree/6aa7b2cef3e53e8098d6f01a7dc8f54b350f4957) configuration combines a Plasma Bigscreen Wayland session, PipeWire, NetworkManager, Bluetooth, Flatpak and the SofaOS App Store. Use an x86-64 Linux builder with Nix and plenty of free disk space. No changes to the TV are required.

```sh
# Build and launch the persistent development VM on a graphical Linux host
nix-build -A vm -o result-vm
./result-vm/bin/run-sofaos-vm

# Or build a live image for a VM or a separate PC
nix-build -A iso
ls result/iso/
```

The live session signs in as **viewer**. Select **SofaOS App Store** in Bigscreen. The live ISO uses temporary storage. Test installs on the VM's persistent disk if you want to keep them after reboot. Treat both as development builds. The live image has no disk installer. Do not install the image on the TV.

## Verify

```sh
.venv/bin/python -m unittest discover -s tests -v
```

The suite drives the Qt interface and checks the commands issued to Flatpak. The Linux-only test reads the actual user inventory and CLI options. It does not install apps. GitHub Actions evaluates the ISO and VM on main. A manual run with **Build the live ISO** selected also uploads the image and checksum, boots QEMU, and saves screenshots for seven days. Review the screenshots to confirm the shell rendered. A successful capture alone cannot diagnose a broken desktop.

See [research, decisions and hardware test plan](docs/plan.md) for remaining work.
