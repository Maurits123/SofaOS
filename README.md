# LonghornSofaOS

A Linux home screen for an x86-64 computer connected to a Samsung TV over HDMI. The TV keeps its firmware, Smart Hub and native streaming apps. LonghornSofaOS runs on NixOS and KDE Plasma Bigscreen.

![LonghornSofaOS Home with Texas football artwork and eight tiles](docs/launcher.png)

## Try it on Windows

Install Python 3.13 and double-click **preview.cmd**. It creates a virtual environment and installs PySide6 Essentials and pywebview on first use. The preview simulates the store in memory. The store preview simulates app launches and installation. Open **App Store** and try **Jellyfin → Install → Right → Confirm**. Back returns to Home. Exiting the preview resets the store.

Use **Settings ? TV apps ? Import folder** to copy a trusted web app project with a local HTML entry specified by `config.xml` or `index.html`. Choose **Open** to run it. The importer adapts the standard Tizen exit call and reports detected Samsung APIs that require manual porting. Preview imports last until exit. Persistent Linux installations save imports for the viewer.

| Control | Action |
| --- | --- |
| Arrows | Move focus |
| Enter, Space or OK | Select the focused tile or button |
| Escape, Backspace or Back | Cancel, return, or show the exit confirmation |
| R in App Store | Refresh the installed app list |
| F11 | Toggle full screen |

On Linux, Home starts at graphical login for **viewer**. **KDE → Return to KDE** closes Home. Reopen it from **LonghornSofaOS Home** or press Alt+F2 and run `sofa-home`. The standalone App Store is still available as `sofa-store`.

## Watch Netflix or YouTube TV

For picture quality, try the TV's own app first. The two Samsung TV tiles display instructions. They do not control the television.

1. On the Samsung remote press **Home** and open the service in Smart Hub if available.
2. To return, use **Source** or **Home → Connected Devices** and select the HDMI port connected to the LonghornSofaOS computer. Labels vary across models.
3. For the web fallback, select a service in LonghornSofaOS, then **Right → Open in Firefox**. Close that window with Alt+F4 to return. You may need a keyboard and pointer.

Subscription playback needs a signed-in test on your equipment. Browser support, DRM, service plan and device capabilities can affect playback. Firefox shortcuts carry no guarantee of playback, 4K, HDR, surround sound or remote control. See [Samsung input selection](https://www.samsung.com/us/support/answer/ANS10003978/), [Netflix browser support](https://help.netflix.com/en/node/30081), [YouTube TV devices](https://support.google.com/youtubetv/answer/7129767) and [4K Plus](https://support.google.com/youtubetv/answer/10383365).

## Boot a live image on Windows

[Build 52156749589](https://github.com/Maurits123/SofaOS/actions/runs/52156749589) reached the Longhorn home screen in diskless QEMU with networking disabled. The [ISO artifact](https://github.com/Maurits123/SofaOS/actions/runs/52156749589/artifacts/17994848924) expires on January 3, 2027. Rebuild the ISO from this branch to include the new branding, football artwork and TV app importer.

![Longhorn home screen captured in the booted live guest](docs/live-longhorn.png)

**Earlier Longhorn build** — With Ubuntu WSLg and KVM configured as below, double-click **boot-longhorn.cmd**. An authenticated GitHub CLI can download the reviewed build automatically. Alternatively, extract the artifact into `longhorn-52156749589` beside the launcher. The launcher checks the extracted ISO against the included checksum, then opens a new diskless guest. Your previous image and any running guest stay in place. For later reviewed builds update the run number at the top of the launcher.

1. Install WSL 2 with Ubuntu, WSLg and nested virtualization. In Ubuntu run the commands below, start a new login session and confirm your account can read and write `/dev/kvm`.

   ```sh
   sudo apt update
   sudo apt install qemu-system-x86 qemu-system-gui
   sudo usermod -aG kvm "$USER"
   ```

2. Extract the artifact to a new folder. Compare the SHA-256 of `result/iso/sofaos-live-x86_64.iso` with the included `SHA256SUMS` using PowerShell's `Get-FileHash`. Keep a separate copy of the known-good image. Put the verified ISO beside **boot-tv.cmd** in a separate checkout to test without touching your working image.
3. Double-click **boot-tv.cmd**. The launcher starts a diskless QEMU guest with two CPUs, 2304 MiB RAM and virtual networking. There is no audio, HDMI-CEC or shared host folder. Shutdown discards changes. Automatic app setup is absent from the live profile. Test downloads on a persistent machine.

For a fresh image, choose **Actions → Check SofaOS → Run workflow → Build the live ISO**. Download the ISO and boot-review artifacts within seven days. Inspect the screenshots before using the image. A successful capture only confirms QEMU produced frames.

## Persistent deployment

Use an x86-64 Linux builder with Nix, KVM and enough free storage for the build and Flatpak runtimes. The VM and ISO share a [pinned Nixpkgs revision](https://github.com/NixOS/nixpkgs/tree/6aa7b2cef3e53e8098d6f01a7dc8f54b350f4957).

```sh
# Run from this checkout on a graphical Linux host
nix-build -A vm -o result-vm
./result-vm/bin/run-sofaos-vm

# Build the diskless image separately
nix-build -A iso
ls result/iso/
```

Start the persistent VM from the same directory each time to reuse its disk. Use a new directory for a clean first-boot test. For a dedicated PC with an existing NixOS installation, see [deployment and recovery](docs/deployment.md). The live image has no disk installer.

The launcher, artwork and store are bundled. On a persistent viewer login, **Settings → App setup** shows progress as Firefox, Jellyfin Desktop and VLC install from Flathub. An interrupted setup retries automatically. Successful installs stay recorded, so removing an app later is permanent until you reinstall it in App Store.

## Linux desktop and tests

Use a normal desktop account with Python 3.13, Qt runtime libraries, Flatpak and GnuPG. Run the following from the repository.

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python store/home.py --preview
.venv/bin/python -m unittest discover -s tests -v
SOFA_TEST_FLATHUB=1 .venv/bin/python -m unittest discover -s tests -p test_setup.py -v
```

Omit `--preview` on Linux to use real per-user Flatpaks. The optional network test uses a temporary remote and verifies metadata without installing apps. Store installs and updates use the application's default permissions and dependencies. Removal retains user data. Some apps need a pointer or keyboard.

See [research and hardware qualification](docs/plan.md).
