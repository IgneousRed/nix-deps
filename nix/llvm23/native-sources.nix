# Published native dependency releases absent from the locked catalog.
# Hashes cover the fetched source, recursively unpacked for GitHub sources and
# flat release archives for Git/Perl. Keep the common lock and recipe features.
{
  zstd = {
    version = "1.6.0";
    tag = "v1.6.0";
    hash = "sha256-bzIcrgp7uYeJ+LEv6Nb9Nd41jGfJvUvDZ0nxQBu5Tvo=";
  };
  git = {
    version = "2.56.1";
    url = "https://www.kernel.org/pub/software/scm/git/git-2.56.1.tar.xz";
    hash = "sha256-8LC/iSZLm9LhxkA2PnUpZDmJ2nYoFgBHPFB0XNNKYH8=";
  };
  perl = {
    version = "5.44.0";
    url = "https://www.cpan.org/src/5.0/perl-5.44.0.tar.gz";
    hash = "sha256-O4VQZrkkkctA6Gr/scpX0aOIqkPlG5HHgGoywvZflsM=";
  };
  sigtool = {
    version = "0.2.3";
    tag = "v0.2.3";
    hash = "sha256-bybUgdGArOPkhjIby58TGtwv1kOGgWi9MEL+Bb7SV8A=";
  };
  sqlite = {
    version = "3.55.0";
    url = "https://sqlite.org/2026/sqlite-src-3550000.zip";
    hash = "sha256-JTKYszC7XHgDXbMzRhC3qtPwP5L2B5pmerItWOPJGo8=";
  };
  sqlite_doc = {
    version = "3.55.0";
    url = "https://sqlite.org/2026/sqlite-doc-3550000.zip";
    hash = "sha256-9FwzSyqjdXdpQg1qAUTNysuEo9MK/PsRsR/0TGqHuFg=";
  };
  expat = {
    version = "2.11.0";
    url = "https://github.com/libexpat/libexpat/releases/download/R_2_11_0/expat-2.11.0.tar.xz";
    hash = "sha256-YedhS2AiAcKKGJ2v7nj1vOruGSu95GqTB1L/Cc9VQvo=";
  };
  zlib = {
    version = "1.4";
    url = "https://github.com/madler/zlib/releases/download/v1.4/zlib-1.4.tar.gz";
    hash = "sha256-At0Vl4NnenScBK290CtVuKK8x+BU9Rt2tUkZmpFq1YQ=";
  };
  libffiReal = {
    version = "3.8.3";
    url = "https://github.com/libffi/libffi/releases/download/v3.8.3/libffi-3.8.3.tar.gz";
    hash = "sha256-7E7O1JYZFlxaGKZrAKClASUOdOsbDntlR8i+q/lamOI=";
  };
  simdjson = {
    version = "5.4.1";
    hash = "sha256-Z147rvuVhUnmnSUegib+3bVK4ph+JN4R5dv69MU1hlo=";
    owner = "simdjson";
    repo = "simdjson";
    tag = "v5.4.1";
  };
  simdutf = {
    version = "9.5.1";
    hash = "sha256-QaTfw5jnsgM+0r8j2vvkH6jyyceMCOFmNhlWgk938Kw=";
    owner = "simdutf";
    repo = "simdutf";
    tag = "v9.5.1";
  };
  llhttp = {
    version = "9.5.0";
    hash = "sha256-5wLmxEb7Ow+Se02Y3RHegQMhOSsMfpHGoH0XwqJaJRk=";
    owner = "nodejs";
    repo = "llhttp";
    tag = "release/v9.5.0";
  };
  ada = {
    version = "4.1.1";
    hash = "sha256-Rwn8bKG6PEVUMCj0Oz6/BGFRH25IoyGf1iMWvGXm4r4=";
    owner = "ada-url";
    repo = "ada";
    tag = "v4.1.1";
  };
  merve = {
    version = "1.2.3";
    owner = "nodejs";
    repo = "merve";
    tag = "v1.2.3";
    hash = "sha256-M8GDrUp4kPepX9VR8VdMmJusKKQl7sGx2L64IFtv5nM=";
  };
  nbytes = {
    version = "0.1.5";
    hash = "sha256-D0RLpE/UWhqFVy7dR5UOy5O5K6kP5Al0P7NaoP5aIOM=";
    owner = "nodejs";
    repo = "nbytes";
    tag = "v0.1.5";
  };
  curl = {
    version = "8.24.0";
    url = "https://curl.se/download/curl-8.24.0.tar.xz";
    hash = "sha256-/CGGgXo5ZsyZVn2l1yhLzV7QU41lSmNPZm6+7uvksXQ=";
  };
  nghttp2 = {
    version = "1.71.0";
    hash = "sha256-IlVe1/HKgLfNdmWe0tuqBBJC0dv7LBX4jv5Nk66VNTc=";
    url = "https://github.com/nghttp2/nghttp2/releases/download/v1.71.0/nghttp2-1.71.0.tar.bz2";
  };
  nghttp3 = {
    version = "1.19.0";
    hash = "sha256-4RVyQwioub5Ooe7kmoZH9vJicbZh+r9Y2BQ78UII4LI=";
    url = "https://github.com/ngtcp2/nghttp3/releases/download/v1.19.0/nghttp3-1.19.0.tar.bz2";
  };
  ngtcp2 = {
    version = "1.26.0";
    hash = "sha256-991AnizQ8a9Lx5C+Xjf2BsDoa19pkp0S4hUiCuFPINk=";
    url = "https://github.com/ngtcp2/ngtcp2/releases/download/v1.26.0/ngtcp2-1.26.0.tar.bz2";
  };
  gtest = {
    version = "1.18.0";
    hash = "sha256-rXsn2L0xeWvfxTjMAoWEu0UFZ7xOSfYmhbKgRF5J9co=";
    owner = "google";
    repo = "googletest";
    tag = "v1.18.0";
  };
  hdrhistogram_c = {
    version = "0.12.1";
    hash = "sha256-g21W1XHP/GxTI5Ifsj49SjLQdaXh0SFKzQiAnMZmv10=";
    owner = "HdrHistogram";
    repo = "HdrHistogram_c";
    tag = "0.12.1";
  };
  readline = {
    version = "8.3p6";
    patches = [
      { url = "https://ftp.gnu.org/gnu/readline/readline-8.3-patches/readline83-004"; hash = "sha256-HxicRWaqNZUJZGR7nsO+GoIeQrhgSBKcY+t/nU0vWnQ="; }
      { url = "https://ftp.gnu.org/gnu/readline/readline-8.3-patches/readline83-005"; hash = "sha256-VIGtvhYcn2upcsdNueGMeqNR098wNcxKZzoaoGJH0cY="; }
      { url = "https://ftp.gnu.org/gnu/readline/readline-8.3-patches/readline83-006"; hash = "sha256-Tr0mGmCCh3luFxrw6pr1oeMSLkZnKszaJIS2aYxHwaQ="; }
    ];
  };
  libunistring = {
    version = "1.5";
    url = "https://ftp.gnu.org/gnu/libunistring/libunistring-1.5.tar.xz";
    hash = "sha256-/okAeopBSuR5C4FrhoWeh306sTXbPDfwZUH/foWsNEs=";
  };
  libiconvReal = {
    version = "1.19.1";
    url = "https://ftp.gnu.org/gnu/libiconv/libiconv-1.19.1.tar.gz";
    hash = "sha256-mgaESEbWZNcSIWFwDBCmRIDXx7zq0wkZJaeFs4yR7as=";
  };
  publicsuffix-list = {
    version = "0-unstable-2026-12-11";
    rev = "c8a571a2926a4f3c2d414b901c65e97a4fa4ad15";
    hash = "sha256-4lqTdOBISNj6odGjYcFKAYoI+IW5KExVGj3lmU08j/k=";
  };
  glfw = {
    version = "3.5.1";
    hash = "sha256-Vwi7MbzrQmcsENez987/Ju7H0pz0tSV6YC0DqwGeQ+w=";
    owner = "glfw";
    repo = "glfw";
    tag = "3.5.1";
  };
  krb5 = {
    version = "1.22.3";
    hash = "sha256-/pCvhEGtn6mwZLjlMHfO+3gqlvimgnawMdxUrxeJ/ws=";
    url = "https://kerberos.org/dist/krb5/1.22/krb5-1.22.3.tar.gz";
  };
  cmake = {
    version = "4.5.1";
    url = "https://github.com/Kitware/CMake/releases/download/v4.5.1/cmake-4.5.1.tar.gz";
    hash = "sha256-p5vzPL4FaG/fecK7vP5ejmKtFtPVQPpzfL7f7tQftp4=";
  };
  libarchive = {
    version = "3.8.11";
    owner = "libarchive";
    repo = "libarchive";
    tag = "v3.8.11";
    hash = "sha256-jkcTcc5w2mENlQIjgpcM1fJ7r9yGEJY7X6129nVuypQ=";
  };
  gbenchmark = {
    version = "1.10.0";
    owner = "google";
    repo = "benchmark";
    tag = "v1.10.0";
    hash = "sha256-yJzrkJxJUtCXmBJK474mu4MHJTT6ZnNnBRNwuCkRHEo=";
  };
  rustLLVM = {
    version = "23.1.7";
    hash = "sha256-ludWHa9zIF44LOKUfviLpsiYQ19V+EUH9Q2qDhD4KXk=";
  };
  libplist = {
    version = "2.8.1";
    owner = "libimobiledevice";
    repo = "libplist";
    tag = "2.8.1";
    hash = "sha256-ZKFN8FVUNj3SiYY3lpFMYYBJ2Ji6hCxye69ROJO/pK0=";
  };
  libedit = {
    version = "20260512-3.1";
    url = "https://thrysoee.dk/editline/libedit-20260512-3.1.tar.gz";
    hash = "sha256-Qy1efqiwEW3Tny7Ke8EdDu13+qa3fqUmrOiZB8I+pKA=";
  };
  tcl = {
    version = "8.6.18";
    url = "https://downloads.sourceforge.net/tcl/tcl8.6.18-src.tar.gz";
    hash = "sha256-FPmvMrF2f/cYR3qPl0rQPDQ0EJfmtD9M5UZE7pdOJo4=";
  };
  gtk-doc = {
    version = "1.37.1";
    url = "https://download.gnome.org/sources/gtk-doc/1.37/gtk-doc-1.37.1.tar.xz";
    hash = "sha256-LfqzW6RWi5eVkK8qdpRxTtlkv//wrg4iobZOjXPduuA=";
  };
}
