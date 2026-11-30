# 1.5-1 candidate for two CachyOS kernels

On December 1, 2026, the 1.5-1 package was built and exercised in an isolated pacman root with headers for all three kernels in the table. The tested archive had SHA-256 `699b829865907e2266cc311f239929db929594cfbda80f8d97e8e0c8a47d175f`. The published 1.4-2 comparison archive had SHA-256 `d573b6caed4b1ae44638480cc849836b78eb57105ed6ce93f78e3ab345146fc8`.

| Kernel | Build toolchain | Stock `srcversion` | Patched `srcversion` |
|---|---|---|---|
| `7.3.6-3-cachyos` | Clang 23.1.5, LLD | `D9A1BEC2BB96F1366283ED0` | `01E6177868900E25C41CFFB` |
| `6.18.65-1-cachyos-lts` | GCC 16.2.1, BFD | `E9F89B30A40E7B5D62C4656` | `49240BEB854C461A121A603` |
| `7.4.0-rc4-1-cachyos-rc` | Clang 23.1.5, LLD | `CEF3544432751C0DE21DA13` | `139438746CF18BA1F7EFB80` |

## Rebuild

From this checkout on an Arch system with the three matching header trees, run the following with a new evidence directory.

```sh
python tests/validate_local.py /path/to/new-evidence \
  7.3.6-3-cachyos 6.18.65-1-cachyos-lts 7.4.0-rc4-1-cachyos-rc
```

All three offline tests passed. The package contained five prepatched C files, `Makefile`, `Kbuild`, `dkms.conf` and `SOURCES.md` under `/usr/src/xpad-beitong-1.5/`. The three pre-existing C files matched 1.4-2 byte for byte. The two new C files matched the separately built experimental sources. Each compiled module had the expected `vermagic` release. DKMS returned 77 for `unsupported-test-kernel`. The original source commits and archive signature checks are in the [source record](SOURCES.md).

## Upgrade and rollback

The fixture started with an indexed stock module for each kernel, read-only header trees and a separate pacman database, DKMS tree and install tree. It ran Arch's packaged DKMS and depmod hooks. At each step, `modinfo -k KERNEL -n xpad` had to resolve to a real file with the expected identity. Each restored stock file also had to match its original SHA-256.

| Pacman operation | Regular kernel selects | LTS and RC select |
|---|---|---|
| Install released 1.4-2 | Patched | Stock |
| Upgrade 1.4-2 to 1.5-1 | Patched | Patched |
| Downgrade 1.5-1 to 1.4-2 | Patched | Stock |
| Remove 1.4-2 | Stock | Stock |
| Fresh install of 1.5-1 | Patched | Patched |
| Remove 1.5-1 | Stock | Stock |

An earlier unreleased 1.4-3 prototype reused the `/usr/src/xpad-beitong-1.4` directory. On downgrade, the DKMS upgrade hook removed the LTS and RC modules with `--no-depmod`. The incoming 1.4-2 package rebuilt only the regular kernel. LTS and RC had their original module files back, but their indexes still pointed to deleted files. With a distinct DKMS version (`1.5`), pacman runs the removal hook for the outgoing sources. It refreshed all three module indexes, and the complete rollback passed without a manual `depmod`.

The fixture used unsigned test modules and recorded zero live module-loader calls. Boot, signing-policy acceptance and physical controller operation on the added kernels remain untested. Existing KP40A physical rumble evidence applies to the published 1.4-2 package on the regular kernel. [KP40A field report](https://github.com/675076143/xpad-beitong-dkms/issues/7#issuecomment-7285379987)
