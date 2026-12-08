# repo kernel rosemary (LineageOS 24.0 + KernelSU-Next)

Repo ini hanya berisi satu file: `.github/workflows/kernel.yml`.
Tujuannya: **membangun kernel rosemary dengan KernelSU-Next di GitHub Actions**
(tanpa kompilasi di HP), lalu flash hasilnya.

## Cara pakai

1. Buat repo baru di GitHub (boleh private), mis. `rosemary-kernel`.
2. Push folder ini apa adanya:
   ```sh
   cd ~/rosemary-aosp/repo
   git init && git add . && git commit -m "kernel workflow"
   git branch -M main
   git remote add origin https://github.com/<USER>/rosemary-kernel.git
   git push -u origin main
   ```
3. Buka **Actions → "Rosemary Kernel (LineageOS 24.0 + KernelSU-Next)" → Run workflow**
   - `kernel_branch`: `lineage-24.0`
   - `android_version`: `17`
4. Tunggu ±25–40 menit. Unduh artifact:
   - `rosemary-kernelsunext-anykernel3` → `rosemary-lineage-17-kernelsunext-AnyKernel3.zip`
   - `rosemary-kernelsunext-images` → `Image.gz-dtb`, `dtbo.img`, `vendor_boot.img` (cadangan)

## Flash hasilnya (tanpa root, dari Lineage Recovery)

1. Di rosemary: matikan → **Vol Up + Power** → Lineage Recovery
2. Pilih **Apply update → Apply from ADB**
3. Di host:
   ```sh
   adb sideload rosemary-lineage-17-kernelsunext-AnyKernel3.zip
   ```
   (AnyKernel3 membongkar boot yang sedang terpasang, mengganti kernel, lalu
   mem-packing ulang — jadi tidak perlu tahu offset/header boot manual.)
4. Reboot ke system.

## Setelah kernel ber-KernelSU-Next terpasang

1. Pasang manager (APK resmi):
   ```sh
   curl -LO https://github.com/KernelSU-Next/KernelSU-Next/releases/download/v3.4.2/KernelSU_Next_v3.4.2_33355-release.apk
   adb install KernelSU_Next_v3.4.2_33355-release.apk
   ```
2. Buka app → status kernel harus “Working / Built-in” → `su` aktif.
3. Verifikasi: `adb shell su -c id` → `uid=0(root) context=u:r:ksu:s0`

## Catatan
- Workflow memakai sumber resmi `LineageOS/android_kernel_xiaomi_mt6785` branch
  `lineage-24.0` → cocok dengan ROM yang terpasang (`24.0-20261202-NIGHTLY-rosemary`).
- Integrasi root: `KernelSU-Next/KernelSU-Next` branch `next` (`kernel/setup.sh`) +
  `CONFIG_KPROBES/CONFIG_KSU=y`.
- Setelah memakai kernel sendiri, OTA resmi LineageOS jangan dipasang (kernel akan
  tertimpa). Untuk server ini tidak masalah — update manual saja.
- Kalau AK3 zip ditolak recovery, pakai artifact `images` lalu repack boot sendiri
  dengan `mkbootimg` (parameter: header v2, pagesize 2048, base 0x40000000,
  kernel_offset 0x80000, ramdisk_offset 0x7c80000, tags 0xbc80000, dtb 0xbc80000,
  cmdline `bootopt=64S3,32N2,64N2 buildvariant=userdebug`).
