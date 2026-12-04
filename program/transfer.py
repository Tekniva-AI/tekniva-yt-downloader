"""Select yt-dlp's network handler without forcing browser impersonation."""
import functools
from pathlib import Path
import yt_dlp
from yt_dlp.downloader.external import FFmpegFD

ENGINES = ('curl_cffi', 'aria2')


@functools.lru_cache(maxsize=1)
def bundled_ffmpeg_ready():
    from dependencies import ffmpeg_path
    try:
        return Path(ffmpeg_path()).is_file()
    except Exception:
        return False


def _patch_ffmpeg_downloader():
    """yt-dlp checks FFmpegFD only on PATH, ignoring ffmpeg_location.

    Section (range) downloads and FFmpeg merges then fail on Windows, where the
    bundled FFmpeg is never on PATH. The actual call does use ffmpeg_location.
    """
    if getattr(FFmpegFD, '_tekniva_bundled', False):
        return
    original = FFmpegFD.available.__func__

    def available(cls, path=None):
        return (path is None and bundled_ffmpeg_ready()) or original(cls, path)
    FFmpegFD.available = classmethod(available)
    FFmpegFD._tekniva_bundled = True


_patch_ffmpeg_downloader()


def prefer_curl(handler, request):
    return 1000 if handler.RH_KEY == 'CurlCFFI' else 0


def create_downloader(options):
    downloader = yt_dlp.YoutubeDL(options)
    engine = options.get('tekniva_engine', 'curl_cffi')
    if engine == 'curl_cffi':
        try:
            director = downloader._request_director
            if 'CurlCFFI' not in director.handlers:
                raise RuntimeError('curl_cffi component is missing. Reinstall the application or its requirements.')
            director.preferences.add(prefer_curl)
        except BaseException:
            downloader.close()
            raise
    if options.get('logger'):
        options['logger'].debug('Transfer engine: ' + engine)
    return downloader
