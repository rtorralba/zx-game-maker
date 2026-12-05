import os
import platform
import shutil
import stat
import tarfile
import tempfile
import urllib.request
import zipfile
from pathlib import Path

from configuration.folders import BIN_FOLDER

BORIEL_2_URLS = {
    ("Linux", "arm64"): "https://files.boriel-basic.net/v2/boriel-basic-v2.0.0_arm64-linux.tar.gz",
    ("Darwin", "arm64"): "https://files.boriel-basic.net/v2/boriel-basic-v2.0.0_arm64-macos.tar.gz",
    ("Windows", "arm64"): "https://files.boriel-basic.net/v2/boriel-basic-v2.0.0_arm64-win.zip",
    ("Linux", "armv6"): "https://files.boriel-basic.net/v2/boriel-basic-v2.0.0_armv6-linux.tar.gz",
    ("Linux", "x86_64"): "https://files.boriel-basic.net/v2/boriel-basic-v2.0.0_x86_64-linux.tar.gz",
    ("Darwin", "x86_64"): "https://files.boriel-basic.net/v2/boriel-basic-v2.0.0_x86_64-macos.tar.gz",
    ("Windows", "x86_64"): "https://files.boriel-basic.net/v2/boriel-basic-v2.0.0_x86_64-win.zip",
}

BORIEL_2_FOLDER = BIN_FOLDER / "boriel-2.0"


def _normalize_arch(machine: str) -> str:
    m = machine.lower()
    if m in ("x86_64", "amd64", "x64"):
        return "x86_64"
    if m in ("arm64", "aarch64"):
        return "arm64"
    if m.startswith("armv6"):
        return "armv6"
    return m


def get_boriel2_download_url() -> str:
    system = platform.system()
    arch = _normalize_arch(platform.machine())
    url = BORIEL_2_URLS.get((system, arch))
    if not url:
        raise RuntimeError(
            f"Boriel 2.0 no tiene descarga configurada para {system} ({platform.machine()})."
        )
    return url


def _find_zxbc_executable(base_dir: Path) -> Path | None:
    if not base_dir.is_dir():
        return None

    exe_name = "zxbc.exe" if os.name == "nt" else "zxbc"

    direct = base_dir / exe_name
    if direct.is_file():
        return direct

    for candidate in base_dir.rglob(exe_name):
        if candidate.is_file():
            return candidate

    return None


def ensure_boriel2_compiler() -> Path:
    """
    Comprueba si existe bin/boriel-2.0 con el ejecutable zxbc.
    Si no existe, descarga y extrae la versión correspondiente al SO y arquitectura.
    Devuelve la ruta al ejecutable zxbc.
    """
    existing = _find_zxbc_executable(BORIEL_2_FOLDER)
    if existing:
        return existing

    url = get_boriel2_download_url()
    filename = url.rsplit("/", 1)[-1]
    print(f"\nDownloading Boriel ZX Basic 2.0 from {url}...", flush=True)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        archive_path = tmp_path / filename
        extract_dir = tmp_path / "extracted"
        extract_dir.mkdir(parents=True, exist_ok=True)

        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ZX-Game-Maker/1.0"},
        )
        with urllib.request.urlopen(req) as response, open(archive_path, "wb") as out_file:
            shutil.copyfileobj(response, out_file)

        if filename.endswith(".zip"):
            with zipfile.ZipFile(archive_path, "r") as zf:
                zf.extractall(extract_dir)
        elif filename.endswith(".tar.gz"):
            with tarfile.open(archive_path, "r:gz") as tf:
                tf.extractall(extract_dir)
        else:
            raise RuntimeError(f"Formato de archivo no soportado: {filename}")

        # Si el paquete contiene una única carpeta raíz, movemos su contenido
        entries = list(extract_dir.iterdir())
        source_root = entries[0] if len(entries) == 1 and entries[0].is_dir() else extract_dir

        if BORIEL_2_FOLDER.exists():
            shutil.rmtree(BORIEL_2_FOLDER)
        shutil.copytree(source_root, BORIEL_2_FOLDER)

    compiler = _find_zxbc_executable(BORIEL_2_FOLDER)
    if not compiler:
        raise FileNotFoundError(
            f"No se encontró el ejecutable zxbc tras extraer Boriel 2.0 en {BORIEL_2_FOLDER}"
        )

    if os.name != "nt":
        current_mode = compiler.stat().st_mode
        compiler.chmod(current_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    return compiler
