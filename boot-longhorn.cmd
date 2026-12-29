@echo off
setlocal
cd /d "%~dp0" || exit /b 1
rem Set this to a reviewed Check SofaOS run when rebuilding the ISO.
set "run=52156749589"
set "build=longhorn-%run%"
set "iso=result\iso\sofaos-live-x86_64.iso"
if exist "%build%\%iso%" goto verify
if /i "%~1"=="--verify-only" exit /b 1
set "gh=gh.exe"
where gh.exe >nul 2>&1 || set "gh=%~dp0..\upstream\gh\bin\gh.exe"
if not exist "%~dp0..\upstream\gh\bin\gh.exe" where gh.exe >nul 2>&1 || goto manual
echo Downloading the SofaOS Longhorn test build to %build% ...
"%gh%" run download %run% --repo Maurits123/SofaOS --name sofaos-live-x86_64 --dir "%build%" || goto manual
:verify
cd /d "%build%" || goto failed
echo Checking the extracted ISO against SHA256SUMS ...
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; $line=Get-Content -Raw -LiteralPath 'SHA256SUMS'; if ($line -notmatch '\A([0-9a-f]{64})\s+\*?sofaos-live-x86_64\.iso\s*\z') {exit 1}; $expected=$Matches[1]; $stream=[IO.File]::OpenRead($env:iso); $sha=[Security.Cryptography.SHA256]::Create(); try {$actual=[BitConverter]::ToString($sha.ComputeHash($stream)).Replace('-','')} finally {$stream.Dispose(); $sha.Dispose()}; if ($actual -ne $expected) {exit 1}" || goto failed
if /i "%~1"=="--verify-only" exit /b 0
echo Starting a separate diskless VM. The original guest will stay open.
wsl.exe -d Ubuntu --exec qemu-system-x86_64 -name SofaOS-Longhorn -accel kvm -cpu host -smp 2 -m 2304 -boot d -cdrom result/iso/sofaos-live-x86_64.iso -vga virtio -device qemu-xhci -device usb-tablet -nic user,model=virtio-net-pci -display gtk,zoom-to-fit=on -no-reboot
if errorlevel 1 goto failed
exit /b 0
:manual
echo Sign into GitHub CLI or extract the following artifact under "%~dp0%build%" and retry.
echo https://github.com/Maurits123/SofaOS/actions/runs/%run%
pause
exit /b 1
:failed
if /i "%~1"=="--verify-only" exit /b 1
echo Verification or boot failed. Check the artifact files, Ubuntu WSLg and KVM.
pause
exit /b 1
