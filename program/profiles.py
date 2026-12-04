"""Language-independent output profiles shared by the interface and the worker.

A profile describes the file that is produced (container, codecs, audio and
subtitle handling). It mirrors the HandBrake idea of presets: the interface
only edits these values, the worker turns them into yt-dlp/FFmpeg options.
"""
import json
import math
import re

VIDEO_QUALITIES = ['En yüksek', '2160p (4K)', '1440p (2K)', '1080p', '720p', '480p', '360p']
AUDIO_QUALITIES = ['320 kbps', '192 kbps', '128 kbps']
VIDEO_FORMATS = ('MP4', 'MKV')
AUDIO_FORMATS = ('MP3', 'M4A', 'OPUS', 'FLAC', 'WAV')
FORMATS = VIDEO_FORMATS + AUDIO_FORMATS
FORMAT_QUALITIES = {
    'MP4': VIDEO_QUALITIES, 'MKV': VIDEO_QUALITIES, 'MP3': AUDIO_QUALITIES,
    # YouTube already serves AAC/Opus: these are copied without another encode.
    'M4A': ['Orijinal'], 'OPUS': ['Orijinal'],
    'FLAC': ['Kayıpsız'], 'WAV': ['Kayıpsız'],
}
VIDEO_CODECS = ('copy', 'h264', 'h265')
ENCODER_PRESETS = ('veryfast', 'fast', 'medium', 'slow')
FPS_LIMITS = ('auto', '60', '30')
ORGANIZE_MODES = ('flat', 'type')
NAME_PATTERNS = ('title', 'artist_title')
CRF_RANGE = (14, 35)
# Streaming-service loudness target; one pass, no clipping above -1.5 dBTP.
LOUDNORM = 'loudnorm=I=-14:TP=-1.5:LRA=11'

DEFAULTS = {
    'format': 'MP4', 'quality': 'En yüksek', 'video_codec': 'copy', 'crf': 22,
    'encoder_preset': 'medium', 'fps': 'auto', 'mute': False, 'normalize': False,
    'subtitles': False, 'sub_langs': 'tr,en', 'auto_subs': False, 'chapters': False,
}
MEDIA_KEYS = tuple(DEFAULTS)
OUTPUT_DEFAULTS = {'trim_start': '', 'trim_end': '', 'organize': 'flat', 'name_pattern': 'title'}

# Built-in presets. Keys are translation keys for their display names.
PRESETS = {
    'preset_video_best': {'format': 'MP4', 'quality': 'En yüksek'},
    'preset_video_1080_h264': {'format': 'MP4', 'quality': '1080p', 'video_codec': 'h264', 'crf': 22},
    'preset_video_720_h265': {'format': 'MP4', 'quality': '720p', 'video_codec': 'h265', 'crf': 26},
    'preset_video_mute': {'format': 'MP4', 'quality': 'En yüksek', 'mute': True},
    'preset_mkv_archive': {'format': 'MKV', 'quality': 'En yüksek', 'subtitles': True, 'chapters': True},
    'preset_music_mp3': {'format': 'MP3', 'quality': '320 kbps'},
    'preset_music_mp3_norm': {'format': 'MP3', 'quality': '192 kbps', 'normalize': True},
    'preset_audio_m4a': {'format': 'M4A', 'quality': 'Orijinal'},
    'preset_audio_flac': {'format': 'FLAC', 'quality': 'Kayıpsız'},
}


def is_audio(fmt):
    return str(fmt).upper() in AUDIO_FORMATS


def clean_langs(value):
    langs = re.findall(r'[A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8})?', str(value or ''))
    return ','.join(dict.fromkeys(lang.lower() for lang in langs[:8])) or DEFAULTS['sub_langs']


def clean_profile(values):
    """Return a complete, validated profile; unknown values fall back safely."""
    values = values or {}
    profile = dict(DEFAULTS)
    profile.update({key: values[key] for key in MEDIA_KEYS if key in values and values[key] is not None})
    fmt = str(profile['format']).upper()
    profile['format'] = fmt if fmt in FORMATS else 'MP4'
    if profile['quality'] not in FORMAT_QUALITIES[profile['format']]:
        profile['quality'] = FORMAT_QUALITIES[profile['format']][0]
    if profile['video_codec'] not in VIDEO_CODECS:
        profile['video_codec'] = 'copy'
    try:
        profile['crf'] = min(CRF_RANGE[1], max(CRF_RANGE[0], int(profile['crf'])))
    except (TypeError, ValueError):
        profile['crf'] = DEFAULTS['crf']
    if profile['encoder_preset'] not in ENCODER_PRESETS:
        profile['encoder_preset'] = DEFAULTS['encoder_preset']
    profile['fps'] = str(profile['fps'])
    if profile['fps'] not in FPS_LIMITS:
        profile['fps'] = 'auto'
    for key in ('mute', 'normalize', 'subtitles', 'auto_subs', 'chapters'):
        profile[key] = bool(profile[key])
    profile['sub_langs'] = clean_langs(profile['sub_langs'])
    if is_audio(profile['format']):
        # Video-only options do not apply to audio files.
        profile.update(video_codec='copy', fps='auto', mute=False, subtitles=False, auto_subs=False, chapters=False)
    if profile['mute']:
        profile['normalize'] = False
    if not profile['subtitles']:
        profile['auto_subs'] = False
    return profile


def preset_profile(name, user_presets=None):
    if name in PRESETS:
        return clean_profile(PRESETS[name])
    if user_presets and name.startswith('user:') and name[5:] in user_presets:
        return clean_profile(user_presets[name[5:]])
    raise KeyError(name)


def matching_preset(profile, user_presets=None):
    """Name of the built-in or saved preset equal to this profile, if any."""
    profile = clean_profile(profile)
    for name in PRESETS:
        if preset_profile(name) == profile:
            return name
    for name in (user_presets or {}):
        if clean_profile(user_presets[name]) == profile:
            return 'user:' + name
    return None


def parse_time(text):
    """Parse 90, 1:30, 1:02:03 or 75.5 into seconds; empty means not set."""
    text = str(text or '').strip().replace(',', '.')
    if not text:
        return None
    if not re.fullmatch(r'\d+(?:\.\d+)?|(?:\d+:)?\d{1,2}:\d{1,2}(?:\.\d+)?', text):
        raise ValueError('invalid time')
    seconds = 0.0
    for part in text.split(':'):
        seconds = seconds * 60 + float(part)
    parts = text.split(':')
    if len(parts) > 1 and any(float(part) >= 60 for part in parts[1:]):
        raise ValueError('invalid time')
    return seconds


def trim_range(start, end):
    """(start, end) seconds for a section download, or None for the full file."""
    first, last = parse_time(start), parse_time(end)
    if first is None and last is None:
        return None
    first = first or 0.0
    last = math.inf if last is None else last
    if last <= first:
        raise ValueError('invalid range')
    return first, last


def format_time(seconds):
    if seconds is None or math.isinf(seconds):
        return ''
    seconds = int(seconds)
    hours, rest = divmod(seconds, 3600)
    return f'{hours}:{rest // 60:02}:{rest % 60:02}' if hours else f'{rest // 60}:{rest % 60:02}'


def range_suffix(job):
    rng = trim_range(job.get('trim_start'), job.get('trim_end'))
    if not rng:
        return ''
    end = format_time(rng[1]) or 'son'
    return ' [' + (format_time(rng[0]) + '-' + end).replace(':', '.') + ']'


def variant_key(job):
    """Resume/skip identity. Default MP4/MP3 jobs keep the pre-0.2 identity."""
    profile = clean_profile(job)
    base = job['format'] + '|' + job['quality']
    extras = {key: profile[key] for key in MEDIA_KEYS
              if key not in ('format', 'quality') and profile[key] != DEFAULTS[key]}
    if not profile['subtitles']:
        extras.pop('sub_langs', None)
    rng = trim_range(job.get('trim_start'), job.get('trim_end'))
    if rng:
        extras['range'] = [rng[0], None if math.isinf(rng[1]) else rng[1]]
    return base if not extras else base + '|' + json.dumps(extras, sort_keys=True)
