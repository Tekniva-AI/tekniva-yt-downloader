"""Online updates: always the latest yt-dlp nightly, and new Tekniva releases.

yt-dlp: the official platform-independent `yt-dlp` zip from the nightly
builds is downloaded to veri/yt-dlp, checked against SHA2-256SUMS and a test
import, then loaded ahead of the bundled copy by every new worker. The app
itself is replaced by the new release EXE (checked against SHA256SUMS.txt)
when the user restarts or closes the program.

This module must not import yt_dlp at module level: activate_ytdlp() has to
run before the first `import yt_dlp`.
"""
import hashlib
import importlib.abc
import importlib.metadata
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
import zipimport
from pathlib import Path

YTDLP_REPO = 'yt-dlp/yt-dlp-nightly-builds'
APP_REPO = 'Tekniva-AI/tekniva-yt-downloader'
API = 'https://api.github.com/repos/'
CHECK_INTERVAL = 6 * 3600
NO_WINDOW = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
DETACHED = getattr(subprocess, 'DETACHED_PROCESS', 0) | getattr(subprocess, 'CREATE_NEW_PROCESS_GROUP', 0)
ACTIVE = None  # version of the yt-dlp zip in use, None for the bundled copy
ACTIVE_FILE = None


def version_tuple(text):
    """'2026.10.10.233141.dev0' / 'v0.3.0-beta' / 'beta 0.3.0' -> numbers for comparison."""
    return tuple(int(part) for part in re.findall(r'\d+', str(text or ''))[:4])


def ytdlp_folder(app_dir):
    return Path(app_dir) / 'veri' / 'yt-dlp'


def update_folder(app_dir):
    return Path(app_dir) / 'veri' / 'guncelleme'


def sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def bundled_ytdlp_version():
    try:
        return importlib.metadata.version('yt-dlp')
    except importlib.metadata.PackageNotFoundError:
        return ''


class ZipFinder(importlib.abc.MetaPathFinder):
    """Import yt_dlp from a zip ahead of every other copy, PyInstaller's included."""

    def __init__(self, archive):
        self.archive = str(archive)
        self.importers = {}

    def find_spec(self, fullname, path=None, target=None):
        if fullname != 'yt_dlp' and not fullname.startswith('yt_dlp.'):
            return None
        parts = fullname.split('.')
        folder = os.path.join(self.archive, *parts[:-1])
        if folder not in self.importers:
            try:
                self.importers[folder] = zipimport.zipimporter(folder)
            except zipimport.ZipImportError:
                self.importers[folder] = None
        importer = self.importers[folder]
        spec = importer.find_spec(parts[-1]) if importer else None
        if spec:
            # zipimport names the spec after the last part; relative imports need the full name.
            spec.name = fullname
        return spec


def install_finder(archive):
    finder = ZipFinder(archive)
    sys.meta_path.insert(0, finder)
    return finder


def read_active(app_dir):
    try:
        return json.loads((ytdlp_folder(app_dir) / 'active.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None


def settings(app_dir):
    try:
        return json.loads((Path(app_dir) / 'ayarlar.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}


def activate_ytdlp(app_dir):
    """Use the downloaded nightly when it is verified and newer than the bundled one."""
    global ACTIVE, ACTIVE_FILE
    if 'yt_dlp' in sys.modules or settings(app_dir).get('auto_update') is False:
        return None
    active = read_active(app_dir)
    try:
        archive = ytdlp_folder(app_dir) / active['file']
        if version_tuple(active['version']) <= version_tuple(bundled_ytdlp_version()):
            return None
        if sha256(archive) != active['sha256']:
            return None
    except (TypeError, KeyError, OSError):
        return None
    install_finder(archive)
    ACTIVE, ACTIVE_FILE = active['version'], archive.name
    return ACTIVE


def current_ytdlp_version(app_dir):
    active = read_active(app_dir) or {}
    bundled = bundled_ytdlp_version()
    return active['version'] if version_tuple(active.get('version')) > version_tuple(bundled) else bundled


def http_get(url, limit=200 * 1024**2, progress=None, accept=None):
    from dependencies import tls_context
    headers = {'User-Agent': 'Tekniva-YT-Downloader'}
    if accept:
        headers['Accept'] = accept
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=30, context=tls_context()) as response:
        total = int(response.headers.get('Content-Length') or 0)
        data = bytearray()
        while True:
            block = response.read(256 * 1024)
            if not block:
                break
            data.extend(block)
            if len(data) > limit:
                raise ValueError('Download too large')
            if progress and total:
                progress(len(data) * 100 / total)
        return bytes(data)


def checksum_for(sums, name):
    for line in sums.decode('utf-8', 'replace').splitlines():
        parts = line.strip().split()
        if len(parts) >= 2 and parts[-1].lstrip('*') == name and re.fullmatch(r'[0-9a-fA-F]{64}', parts[0]):
            return parts[0].lower()
    raise ValueError(f'No checksum for {name}')


def worker_command():
    """Command that starts this program in a helper mode."""
    if getattr(sys, 'frozen', False):
        return [sys.executable]
    return [sys.executable, str(Path(__file__).resolve().with_name('kanal_indirici.py'))]


def verify_ytdlp_archive(archive):
    """Run in a separate process: import yt_dlp from the archive and build a downloader."""
    install_finder(archive)
    import yt_dlp
    module_file = getattr(yt_dlp, '__file__', '') or ''
    assert str(archive) in module_file, module_file
    with yt_dlp.YoutubeDL({'quiet': True, 'remote_components': {'ejs:github'}}) as downloader:
        assert downloader.params
    return yt_dlp.version.__version__


def update_ytdlp(app_dir, force=False, fetch=http_get):
    """Download the latest nightly if newer. Returns the new version or None."""
    folder = ytdlp_folder(app_dir)
    folder.mkdir(parents=True, exist_ok=True)
    release = json.loads(fetch(API + YTDLP_REPO + '/releases/latest', limit=2 * 1024**2, accept='application/vnd.github+json'))
    latest = release['tag_name']
    if not force and version_tuple(latest) <= version_tuple(current_ytdlp_version(app_dir)):
        return None
    assets = {asset['name']: asset['browser_download_url'] for asset in release.get('assets', [])}
    expected = checksum_for(fetch(assets['SHA2-256SUMS'], limit=1024**2), 'yt-dlp')
    data = fetch(assets['yt-dlp'], limit=60 * 1024**2)
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError('yt-dlp checksum mismatch')
    name = f'yt-dlp-{re.sub(r"[^0-9.]", "", latest)}.zip'
    candidate = folder / (name + '.part')
    candidate.write_bytes(data)
    result = subprocess.run(worker_command() + ['--verify-ytdlp', str(candidate)], capture_output=True, text=True,
                            timeout=120, creationflags=NO_WINDOW)
    if result.returncode:
        candidate.unlink(missing_ok=True)
        raise RuntimeError('yt-dlp test import failed: ' + (result.stderr or result.stdout).strip()[-300:])
    os.replace(candidate, folder / name)
    temporary = folder / 'active.json.tmp'
    temporary.write_text(json.dumps({'version': latest, 'file': name, 'sha256': expected,
                                     'installed': time.strftime('%Y-%m-%d %H:%M:%S')}, indent=2), encoding='utf-8')
    os.replace(temporary, folder / 'active.json')
    for old in folder.glob('yt-dlp-*.zip'):
        # This process may still import lazily from the copy it started with.
        if old.name not in (name, ACTIVE_FILE):
            try:
                old.unlink()
            except OSError:
                pass
    return latest


def latest_app_release(current_version, fetch=http_get):
    """Newest published release above the running version, or None."""
    releases = json.loads(fetch(API + APP_REPO + '/releases?per_page=15', limit=5 * 1024**2,
                                accept='application/vnd.github+json'))
    best = None
    for release in releases:
        if release.get('draft') or not re.fullmatch(r'v\d+\.\d+\.\d+(-beta)?', release.get('tag_name', '')):
            continue
        if version_tuple(release['tag_name']) > version_tuple(best['tag_name'] if best else current_version):
            best = release
    if not best:
        return None
    assets = {asset['name']: asset['browser_download_url'] for asset in best.get('assets', [])}
    exe = next((name for name in assets if name.endswith('-Windows-x64.exe')), None)
    if not exe or 'SHA256SUMS.txt' not in assets:
        return None
    return {'version': best['tag_name'], 'exe_name': exe, 'exe_url': assets[exe], 'sums_url': assets['SHA256SUMS.txt'],
            'page': best.get('html_url', '')}


def download_app_update(app_dir, release, progress=None, fetch=http_get):
    folder = update_folder(app_dir)
    folder.mkdir(parents=True, exist_ok=True)
    expected = checksum_for(fetch(release['sums_url'], limit=1024**2), release['exe_name'])
    target = folder / release['exe_name']
    if target.is_file() and sha256(target) == expected:
        return target
    data = fetch(release['exe_url'], limit=400 * 1024**2, progress=progress)
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError('Update checksum mismatch')
    partial = target.with_suffix('.part')
    partial.write_bytes(data)
    os.replace(partial, target)
    (folder / 'hazir.json').write_text(json.dumps({**release, 'file': target.name, 'sha256': expected}), encoding='utf-8')
    return target


def ready_update(app_dir, current_version):
    """A downloaded, verified update newer than the running version."""
    folder = update_folder(app_dir)
    try:
        info = json.loads((folder / 'hazir.json').read_text(encoding='utf-8'))
        path = folder / info['file']
        if version_tuple(info['version']) > version_tuple(current_version) and sha256(path) == info['sha256']:
            return info, path
    except (OSError, ValueError, KeyError):
        pass
    return None


def apply_app_update(new_exe, restart=True):
    """Start the new EXE, which replaces this one after we exit."""
    if not getattr(sys, 'frozen', False):
        raise RuntimeError('Updates apply to the packaged program only')
    command = [str(new_exe), '--finish-update', str(Path(sys.executable).resolve()), str(os.getpid()),
               '1' if restart else '0']
    subprocess.Popen(command, creationflags=NO_WINDOW | DETACHED, close_fds=True,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def wait_for_exit(pid, timeout=60):
    if sys.platform == 'win32':
        import ctypes
        handle = ctypes.windll.kernel32.OpenProcess(0x00100000, False, int(pid))  # SYNCHRONIZE
        if handle:
            ctypes.windll.kernel32.WaitForSingleObject(handle, int(timeout * 1000))
            ctypes.windll.kernel32.CloseHandle(handle)
        return
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            os.kill(int(pid), 0)
        except OSError:
            return
        time.sleep(0.2)


def finish_update(arguments):
    """Runs from the downloaded EXE: copy it over the old program, then start it."""
    target, pid, restart = Path(arguments[0]), arguments[1], arguments[2:3] == ['1']
    wait_for_exit(pid)
    source = Path(sys.executable).resolve()
    error = None
    for _ in range(40):
        try:
            temporary = target.with_name(target.name + '.new')
            with open(source, 'rb') as reader, open(temporary, 'wb') as writer:
                while block := reader.read(1024 * 1024):
                    writer.write(block)
            os.replace(temporary, target)
            error = None
            break
        except OSError as problem:
            error = problem
            time.sleep(0.5)
    folder = update_folder(target.parent)
    if error:
        (folder / 'hata.txt').write_text(f'{time.ctime()}: {error}', encoding='utf-8')
    else:
        (folder / 'hazir.json').unlink(missing_ok=True)
    if restart or error:
        subprocess.Popen([str(target)], creationflags=DETACHED, close_fds=True,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def clean_finished_updates(app_dir, current_version):
    """Remove update files that are no longer newer than the running program."""
    folder = update_folder(app_dir)
    if not folder.is_dir():
        return
    if ready_update(app_dir, current_version):
        return
    for path in list(folder.glob('*.exe')) + list(folder.glob('*.part')) + [folder / 'hazir.json']:
        try:
            path.unlink()
        except OSError:
            pass


def due(app_dir, force=False):
    """Throttle online checks; GitHub allows 60 anonymous API calls per hour."""
    stamp = update_folder(app_dir) / 'son-denetim.txt'
    try:
        last = float(stamp.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        last = 0
    if not force and time.time() - last < CHECK_INTERVAL:
        return False
    stamp.parent.mkdir(parents=True, exist_ok=True)
    stamp.write_text(str(time.time()), encoding='utf-8')
    return True
