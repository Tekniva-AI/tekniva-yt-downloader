"""Low-I/O audio tagging, one-pass FFmpeg transforms and file-based progress."""
import base64
import io
import os
import subprocess
import threading
import time
from pathlib import Path
from yt_dlp.postprocessor.common import PostProcessor
from yt_dlp.utils import PostProcessingError
from profiles import LOUDNORM, clean_profile, is_audio

NO_WINDOW = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
# Re-encode targets used only when an audio filter makes stream copy impossible.
AUDIO_ENCODERS = {'m4a': ['-c:a', 'aac', '-b:a', '192k'], 'opus': ['-c:a', 'libopus', '-b:a', '160k'],
                  'mp3': ['-c:a', 'libmp3lame', '-b:a', '192k'], 'flac': ['-c:a', 'flac'], 'wav': ['-c:a', 'pcm_s16le']}


def _tag_values(info):
    date = info.get('release_date') or info.get('upload_date')
    if date and len(str(date)) == 8 and str(date).isdigit():
        date = f'{str(date)[:4]}-{str(date)[4:6]}-{str(date)[6:8]}'
    return {'title': info.get('track') or info.get('title'), 'artist': info.get('artist') or info.get('uploader'),
            'album': info.get('album'), 'date': date, 'track': info.get('track_number')}


def _cover_jpeg(info):
    from PIL import Image
    thumbnails = [Path(t['filepath']) for t in info.get('thumbnails') or []
                  if t.get('filepath') and Path(t['filepath']).is_file()]
    if not thumbnails:
        return thumbnails, None
    with Image.open(thumbnails[-1]) as image:
        image = image.convert('RGB')
        image.thumbnail((600, 600), Image.Resampling.LANCZOS)
        cover = io.BytesIO()
        image.save(cover, format='JPEG', quality=90)
    return thumbnails, cover.getvalue()


def _picture(data):
    from mutagen.flac import Picture
    picture = Picture()
    picture.type, picture.mime, picture.desc, picture.data = 3, 'image/jpeg', 'Album cover', data
    return picture


class FastAudioTagsPP(PostProcessor):
    """Title, artist and front cover for MP3, M4A, OPUS and FLAC without FFmpeg."""

    def run(self, info):
        from mutagen import MutagenError
        path = info['filepath']
        ext = Path(path).suffix.lower().lstrip('.')
        try:
            values = _tag_values(info)
            thumbnails, cover = _cover_jpeg(info)
            if ext == 'mp3':
                from mutagen.id3 import ID3, ID3NoHeaderError, TIT2, TPE1, TALB, TDRC, TRCK, APIC
                try:
                    tags = ID3(path)
                except ID3NoHeaderError:
                    tags = ID3()
                for key, frame, value in [('TIT2', TIT2, values['title']), ('TPE1', TPE1, values['artist']),
                                          ('TALB', TALB, values['album']), ('TDRC', TDRC, values['date']),
                                          ('TRCK', TRCK, values['track'])]:
                    if value is not None:
                        tags.delall(key)
                        tags.add(frame(encoding=1, text=str(value)))
                if cover:
                    tags.delall('APIC')
                    tags.add(APIC(encoding=0, mime='image/jpeg', type=3, desc='Album cover', data=cover))
                tags.save(path, v2_version=3)
            elif ext == 'm4a':
                from mutagen.mp4 import MP4, MP4Cover
                audio = MP4(path)
                for key, value in [('\xa9nam', values['title']), ('\xa9ART', values['artist']),
                                   ('\xa9alb', values['album']), ('\xa9day', values['date'])]:
                    if value is not None:
                        audio[key] = [str(value)]
                if str(values['track'] or '').isdigit():
                    audio['trkn'] = [(int(values['track']), 0)]
                if cover:
                    audio['covr'] = [MP4Cover(cover, imageformat=MP4Cover.FORMAT_JPEG)]
                audio.save()
            elif ext in ('flac', 'opus'):
                if ext == 'flac':
                    from mutagen.flac import FLAC as Audio
                else:
                    from mutagen.oggopus import OggOpus as Audio
                audio = Audio(path)
                for key in ('title', 'artist', 'album', 'date'):
                    if values[key] is not None:
                        audio[key] = [str(values[key])]
                if values['track'] is not None:
                    audio['tracknumber'] = [str(values['track'])]
                if cover and ext == 'flac':
                    audio.clear_pictures()
                    audio.add_picture(_picture(cover))
                elif cover:
                    audio['metadata_block_picture'] = [base64.b64encode(_picture(cover).write()).decode('ascii')]
                audio.save()
            else:
                return [str(t) for t in thumbnails], info
            self.to_screen(f'{ext.upper()} title, artist and JPEG front cover saved without another FFmpeg pass')
            return [str(t) for t in thumbnails], info
        except (OSError, ValueError, MutagenError) as error:
            raise PostProcessingError(f'{ext.upper()} tags/cover could not be saved: {error}') from error


# Earlier releases and tests refer to the MP3-only name.
FastMP3TagsPP = FastAudioTagsPP


def transform_arguments(profile, info, path):
    """FFmpeg output arguments for one pass, or None when the file is final."""
    profile = clean_profile(profile)
    ext = Path(path).suffix.lower().lstrip('.')
    has_audio = info.get('acodec') not in ('none',)
    if is_audio(profile['format']):
        # MP3/FLAC/WAV are normalized during their single extraction encode.
        if profile['normalize'] and ext in ('m4a', 'opus'):
            return ['-map', '0:a:0', '-vn', *AUDIO_ENCODERS[ext], '-af', LOUDNORM, '-map_metadata', '0']
        return None
    codec = profile['video_codec']
    strip_audio = profile['mute'] and has_audio
    if codec == 'copy' and not strip_audio and not (profile['normalize'] and has_audio):
        return None
    args = ['-map', '0:v:0']
    if not profile['mute']:
        args += ['-map', '0:a?']
    args += ['-map', '0:s?', '-map_metadata', '0', '-map_chapters', '0']
    if codec == 'copy':
        args += ['-c:v', 'copy']
    else:
        encoder = 'libx264' if codec == 'h264' else 'libx265'
        args += ['-c:v', encoder, '-preset', profile['encoder_preset'], '-crf', str(profile['crf']), '-pix_fmt', 'yuv420p']
        if codec == 'h265':
            args += ['-x265-params', 'log-level=error'] + (['-tag:v', 'hvc1'] if ext in ('mp4', 'm4v', 'mov') else [])
    if profile['mute']:
        args += ['-an']
    elif profile['normalize']:
        args += ['-c:a', 'aac', '-b:a', '192k', '-af', LOUDNORM]
    else:
        args += ['-c:a', 'copy']
    return args + ['-c:s', 'copy']


class MediaTransformPP(PostProcessor):
    """HandBrake-like video/audio changes in one FFmpeg pass after merging."""

    def __init__(self, downloader, profile, ffmpeg, progress_path=None):
        super().__init__(downloader)
        self.profile, self.ffmpeg, self.progress_path = profile, ffmpeg, progress_path

    def run(self, info):
        path = Path(info['filepath'])
        args = transform_arguments(self.profile, info, path)
        if not args:
            return [], info
        temporary = path.with_name(path.stem + '.tekniva-temp' + path.suffix)
        command = [self.ffmpeg, '-y', '-hide_banner', '-nostdin', '-loglevel', 'error', '-i', str(path), *args]
        if self.progress_path:
            command += ['-nostats', '-stats_period', '0.5', '-progress', str(self.progress_path)]
        command.append(str(temporary))
        self.to_screen('Applying output profile: ' + ' '.join(args))
        result = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                                creationflags=NO_WINDOW)
        if result.returncode or not temporary.is_file() or not temporary.stat().st_size:
            try:
                temporary.unlink()
            except OSError:
                pass
            detail = result.stderr.decode('utf-8', 'replace').strip().splitlines()[-3:]
            raise PostProcessingError('FFmpeg output profile failed: ' + ' | '.join(detail))
        os.replace(temporary, path)
        if self.profile.get('mute'):
            info['acodec'] = 'none'
        return [], info


def media_postprocessors(downloader, options):
    """Custom processors in their required order after yt-dlp's own steps."""
    processors = []
    profile = options.get('tekniva_profile')
    if profile:
        processors.append(MediaTransformPP(downloader, profile, options.get('ffmpeg_location') or 'ffmpeg',
                                           options.get('tekniva_progress')))
    if options.get('tekniva_tags'):
        processors.append(FastAudioTagsPP(downloader))
    return processors


class ProcessingProgress:
    def __init__(self, path, emit):
        self.path, self.emit = Path(path), emit
        self.stop = threading.Event()
        self.thread = None

    def hook(self, event):
        name = event.get('postprocessor', '')
        if event['status'] == 'started':
            self.close()
            self.path.write_text('', encoding='utf-8')
            self.stop.clear()
            duration = event.get('info_dict', {}).get('duration') or 0
            started = time.monotonic()
            phase = 'cover' if name in ('FastMP3Tags', 'FastAudioTags', 'ThumbnailsConvertor', 'EmbedThumbnail') else 'processing'
            self.emit('processing', phase=phase, percent=None, elapsed=0, processor=name)
            def monitor():
                offset, buffer, values = 0, '', {}
                while not self.stop.wait(.5):
                    try:
                        if self.path.stat().st_size < offset:
                            offset, buffer, values = 0, '', {}
                        with self.path.open(encoding='utf-8') as handle:
                            handle.seek(offset)
                            buffer += handle.read()
                            offset = handle.tell()
                        lines = buffer.split('\n')
                        buffer = lines.pop()
                        values.update(line.split('=', 1) for line in lines if '=' in line)
                        timestamp = int(values.get('out_time_us', 0)) / 1_000_000
                        percent = min(99, max(0, timestamp / duration * 100)) if duration and values and phase != 'cover' else None
                        self.emit('processing', phase=phase, percent=percent, elapsed=time.monotonic() - started, processor=name)
                    except (OSError, ValueError):
                        pass
            self.thread = threading.Thread(target=monitor, daemon=True)
            self.thread.start()
        elif event['status'] == 'finished':
            self.close()
            self.emit('processing', phase='cover' if name in ('FastMP3Tags', 'FastAudioTags') else 'processing', percent=100, elapsed=0, processor=name)

    def close(self):
        self.stop.set()
        if self.thread:
            self.thread.join(timeout=1)
            self.thread = None
