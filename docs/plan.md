# SofaOS implementation plan

## Goal

Use a Samsung TV as the display for an independently bootable computer. Let someone on the couch find, install, start, update and remove applications. Keep existing Samsung services available by switching inputs.

## Research decision

Grok researched alternative platforms using public sources. Its recommendation was a Linux HDMI mini PC, KDE Plasma Bigscreen and Flatpak. This project uses NixOS for the first image because it can define both a live image and a development VM from the same system module.

| Option | Where it fits | Decision |
| --- | --- | --- |
| [KDE Plasma Bigscreen](https://invent.kde.org/plasma/plasma-bigscreen) and [Flatpak](https://github.com/flatpak/flatpak) | Linux session with remote input, settings and installable apps | Primary. Keep the shell upstream and write a TV-friendly store. |
| [Samsung Tizen TV SDK](https://developer.samsung.com/smarttv/develop/getting-started/using-sdk/tv-device.html) | Signed apps on supported Samsung sets | Possible companion app. Samsung's developer path covers apps. We found no supported process to replace the retail TV OS. |
| [Android Open Source Project](https://source.android.com/docs/compatibility/overview) | Device makers shipping Android hardware | Revisit for an Android app requirement. Google Play licensing and device compatibility are separate work. |
| [LibreELEC](https://github.com/LibreELEC/LibreELEC.tv) | Kodi appliance | Good media center option. General desktop apps are a priority here. |
| [webOS Open Source Edition](https://github.com/webosose/build-webos) | Embedded development on supported boards | No established path from these images to a Samsung mainboard. |

[Bigscreen's installation page](https://plasma-bigscreen.org/get/) lists alternatives for testing the shell independently. The team reviewed [Bigscreen 6.8.4](https://github.com/KDE/plasma-bigscreen/tree/v6.8.4) and its Wayland session file. The build uses the [pinned Nixpkgs package](https://github.com/NixOS/nixpkgs/blob/6aa7b2cef3e53e8098d6f01a7dc8f54b350f4957/pkgs/kde/plasma/plasma-bigscreen/default.nix) with distribution integration. Upstream projects and apps retain their respective licenses. Audit package notices, source distribution obligations, artwork and branding before redistributing a system image.

## Milestones and acceptance checks

1. **Store prototype.** Run the Windows preview. Check all eight tiles, Back, confirmation defaults, refresh after failure, update and removal. The preview resets on exit. The production backend calls the Flatpak CLI.
2. **Linux integration.** Build the VM, boot into Bigscreen as viewer, launch the store, install Clock, start it, return to the shell and reboot. Verify the app survived, then remove it. Disconnect the network during an install and test recovery. Check runtime permissions and displayed error messages. Use the live ISO to repeat boot tests on an independent PC.
3. **Samsung hardware.** Start with an x86-64 mini PC with 8 GB or more RAM, HDMI, an SSD and a USB keyboard. Record the TV model, firmware, GPU, audio destination and remote adapter. Test 1080p first. Verify sound over HDMI, cold boot, sleep, wake, and switching back to Smart Hub. Then test 4K at a supported refresh rate.
4. **Remote qualification.** Enable [Samsung Anynet+](https://www.samsung.com/ca/support/tv-audio-video/anynet-hdmi-cec-on-your-samsung-tv/). Confirm the PC offers CEC or use a compatible [USB-CEC adapter](https://github.com/Pulse-Eight/libcec). Check device permissions, navigation, Back, long presses and reconnects. Keep a gamepad or keyboard available. Qualify individual apps separately and label those that need a pointer.
5. **Before a daily-use release.** Provide a persistent disk installation path, recovery environment, OS update and rollback tests, app permission review, download progress and cancellation, accessibility checks, and a tested hardware matrix. Require a recovery test before any appliance rollout.

Commercial streaming certification is separate. [Widevine](https://developers.google.com/widevine/drm/overview) has licensing requirements. Use supported Samsung apps for protected streaming until individual providers validate other devices. No UHD streaming guarantee is made.
