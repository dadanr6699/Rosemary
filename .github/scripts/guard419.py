#!/usr/bin/env python3
"""Pengaman kernel 4.19: bungkus field file_operations yang baru ada di 4.20+.

Kasus nyata: KernelSU-Next tag rilis menulis `p->ops.remap_file_range = ...;`
tanpa guard, padahal field itu baru ada di kernel >= 4.20 sehingga gagal
compile di kernel rosemary (4.19 / MT6785). Skrip ini menambahkan
`#if LINUX_VERSION_CODE >= KERNEL_VERSION(4, 20, 0) ... #endif` di sekeliling
statement tersebut.

Jalankan dari root tree kernel (setelah integrasi KernelSU):
    python3 .github/scripts/guard419.py
"""
import pathlib
import sys

# (field, versi minimum, path relatif terhadap root kernel)
GUARDS = [
    ("remap_file_range", "(4, 20, 0)", "drivers/kernelsu/infra/file_wrapper.c"),
]

changed = []


def guard_file(path, field, ver):
    text = path.read_text(errors="ignore")
    if "KERNEL_VERSION%s" % ver in text:
        print("  %s: guard %s sudah ada, dilewati" % (path, ver))
        return False
    if "p->ops.%s" % field not in text:
        print("  %s: field %s tidak dipakai, dilewati" % (path, field))
        return False

    lines = text.splitlines(True)
    out, i, patched = [], 0, 0
    while i < len(lines):
        if ("p->ops.%s" % field) in lines[i] and "#if" not in lines[i]:
            out.append("#if LINUX_VERSION_CODE >= KERNEL_VERSION%s\n" % ver)
            while i < len(lines):
                out.append(lines[i])
                if lines[i].rstrip().endswith(";"):
                    break
                i += 1
            out.append("#endif\n")
            patched += 1
        else:
            out.append(lines[i])
        i += 1

    if patched:
        path.write_text("".join(out))
        print("  %s: %d guard %s %s ditambahkan" % (path, patched, field, ver))
        return True
    return False


def main():
    base = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(".")
    for field, ver, rel in GUARDS:
        p = base / rel
        if not p.is_file():
            print("  %s tidak ditemukan (dilewati)" % rel)
            continue
        if guard_file(p, field, ver):
            changed.append(rel)
        for n, line in enumerate(p.read_text(errors="ignore").splitlines(), 1):
            if "remap_file_range" in line:
                print("  %s:%d: %s" % (rel, n, line.strip()[:70]))

    print("selesai:", "tidak ada perubahan" if not changed else "%d file diperbaiki" % len(changed))
    return 0


if __name__ == "__main__":
    sys.exit(main())
