# Maintainer: 675076143 <675076143@qq.com>
pkgname=xpad-beitong-dkms
pkgver=1.4
pkgrel=5
pkgdesc='Source-only Beitong xpad DKMS candidate with stock xpad checks for CachyOS 7.4'
arch=('any')
url='https://github.com/675076143/xpad-beitong-dkms'
license=('GPL-2.0-or-later')
depends=('dkms')
makedepends=('patch')
optdepends=('clang: for Clang-built target kernels'
            'llvm: for Clang-built target kernels'
            'lld: for Clang-built target kernels')
# Exact official stable snapshots; byte-identical to matching CachyOS tags.
# See SOURCES.md. All inputs are local: no network in package or DKMS builds.
source=('xpad-linux-7.3.3.c'
        'xpad-linux-7.3.4.c'
        'xpad-linux-7.4.0.c'
        'xpad-linux-6.18.60.c'
        'beitong-linux-7.3.3.patch'
        'beitong-linux-7.3.4.patch'
        'beitong-linux-7.4.0.patch'
        'beitong-linux-6.18.60.patch'
        'Makefile'
        'check-stock.sh'
        'Kbuild'
        'dkms.conf'
        'SOURCES.md')
sha256sums=('b47281151829fc382c4bcb5f466865f476a6f4ebfacd617ee49393f99c1e3950'
            'd3d9500cac4a59aad0a6bfe1d064e5a4c16cfc18d928f4bf6f69f6fd51511176'
            '5f213bd28dfdcae9bd8ebe82ce35c5047f32bdad7807511723d599786512c8de'
            'a82cdcd930f7e9528ca645d68ade181531d2ac4de1e3e8395e7935945a3bb92e'
            '985def323765e0839a64a3ac7251c2cc2362bee3566522fe57b5f3bd8ed4b260'
            '1e7db24552f5eeb6f3d0d09c65708726dca36e5032c9e30af94be8db0de274ce'
            '063b594c449e8de0a0cb21fb24a715d12ceac6ade0de05b67c1b0bfffe56bc6e'
            '89066afcc16dfed2d03b9b9e36b449eeb72ec17c8abfe5d72f15b6f1440bb870'
            '1517b54c9c6a653ab1dc19dfef8116ac8a5eaf4bd83e675217958330d13bfeeb'
            'e266128e23bf64b1c181a2f2d9a137210e4d4a5f6528a5d7cb2df7e5d555215e'
            '03181e10ba96fe4da2946fde4f1246e0fe8b24caa7e4955a18a7b230cb6ab720'
            '433f4764b294c1d43d27cc18cb1b38b997172d6682e724e7607599822943e234'
            'ad82d965aa316744584545d42eee6048e08e8d4f7178027c11f321a994134bb3')

prepare() {
  rm -rf -- "${srcdir}/module"
  mkdir -p -- "${srcdir}/module/sources"
  local version
  for version in 7.3.3 7.3.4 7.4.0 6.18.60; do
    mkdir -- "${srcdir}/module/work-${version}"
    cp -- "${srcdir}/xpad-linux-${version}.c" "${srcdir}/module/work-${version}/xpad.c"
    (
      cd "${srcdir}/module/work-${version}"
      patch --batch --fuzz=0 -Np0 -i "${srcdir}/beitong-linux-${version}.patch"
    )
    mv -- "${srcdir}/module/work-${version}/xpad.c" "${srcdir}/module/sources/xpad-linux-${version}.c"
    rmdir -- "${srcdir}/module/work-${version}"
  done
}

# DKMS selects the matching local source and compiler for each allowed target.
package() {
  local dst="${pkgdir}/usr/src/xpad-beitong-${pkgver}"
  install -Dm644 "${srcdir}/xpad-linux-7.4.0.c" "${dst}/stock/xpad.c"
  install -m644 "${srcdir}/Kbuild" "${dst}/stock/"
  install -m644 "${srcdir}/check-stock.sh" "${dst}/"
  install -Dm644 "${srcdir}/module/sources/xpad-linux-7.3.3.c" "${dst}/sources/xpad-linux-7.3.3.c"
  install -m644 "${srcdir}/module/sources/xpad-linux-6.18.60.c" "${srcdir}/module/sources/xpad-linux-7.3.4.c" "${srcdir}/module/sources/xpad-linux-7.4.0.c" "${dst}/sources/"
  install -m644 "${srcdir}/Makefile" "${srcdir}/Kbuild" "${dst}/"
  sed "s/@PKGVER@/${pkgver}/g" "${srcdir}/dkms.conf" > "${dst}/dkms.conf"
  chmod 644 "${dst}/dkms.conf"
  install -m644 "${srcdir}/SOURCES.md" "${dst}/SOURCES.md"
}
