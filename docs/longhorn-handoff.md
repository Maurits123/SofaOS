# SofaOS handoff · Longhorn Home

## Resume here

Start from the `sofa-home` branch. Check local Git status, branch and uncommitted changes before syncing. Keep the existing guest open and preserve its ISO. Compare any local `store/provision.py` draft with the integrated `store/setup_apps.py` before deciding what to keep. The local checkout could not be inspected or updated in this session. Use a separate checkout if the local tree is dirty.

**First task** — Boot the reviewed ISO in a second Windows WSLg guest using [boot-longhorn.cmd](../boot-longhorn.cmd). With GitHub CLI authenticated, it downloads [the image artifact](https://github.com/Maurits123/SofaOS/actions/runs/52156749589/artifacts/17994848924) to a separate directory, checks SHA-256 and starts QEMU. The artifact expires January 3, 2027. See [README](../README.md) for manual extraction or a rebuild. Confirm Home, Settings, Back, App Store, KDE and return to Home locally. Test preview.cmd. Use Python files for multi-step WSL probes.

## What passed

- [Review build 52156749589](https://github.com/Maurits123/SofaOS/actions/runs/52156749589) built the live image from 471d17b via a temporary branch trigger on Check SofaOS. The ISO job succeeded. Four QEMU captures were inspected. [Longhorn Home](live-longhorn.png) appeared by 40 seconds and remained visible at 80 seconds without networking. Automatic app setup is excluded from the ISO.
- Real isolated per-user Flathub verification and remote metadata lookup passed for Firefox, Jellyfin Desktop and VLC. The setup script records individual completions and retries pending apps. Simulated interruption, reboot and deliberate removal tests passed.
- [Windows and Linux checks](https://github.com/Maurits123/SofaOS/actions/runs/52157792952) passed with 16 applicable Windows tests and 17 Linux tests, including offscreen Qt navigation. Windows accepted a matching checksum and rejected a modified file. No local Windows or WSL launch was verified.

## Remaining verification before merge

The [persistent VM diagnostic](https://github.com/Maurits123/SofaOS/actions/runs/52159249529/job/161288046679) reached the serial login prompt and printed `SOFATEST start offline`, then timed out. No viewer setup results were captured. The cause remains unknown. The temporary CI probe and workflow are available at commit 0654c37. Use a disposable disk only. The probe removes VLC and shuts down its test guest.

1. Capture probe output separately from the serial login service, for example on ttyS1 with a second serial device. Inspect `journalctl -b -u sofa-check`, `loginctl`, the viewer session and the viewer's `sofa-setup.service` journal. Use an absolute path for the host log because the Nix runner changes directories.
2. Verify offline startup, reconnect, real installs, launches, second boot and deliberate removal using the same VM disk. Follow [deployment notes](deployment.md). Keep images, credentials and user data out of Git.
3. Keep the NixOS and KDE Plasma Bigscreen base on a separate HDMI computer. Preserve Samsung firmware. Verify native streaming first, then HDMI switching, sound, CEC, remote navigation and signed-in browser playback on the actual TV. Its model is unknown. No direct app switching or browser quality guarantees.
