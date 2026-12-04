"""Output profiles (beta 0.2): presets, options, one-pass transforms, folders and the GUI."""
import functools
import http.server
import json
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

import yt_dlp
from dependencies import ffmpeg_path
from profiles import (DEFAULTS, PRESETS, clean_profile, matching_preset, parse_time, preset_profile, range_suffix,
                      trim_range, variant_key)
from media_processing import MediaTransformPP, transform_arguments
from kanal_indirici import make_options, download_with_recovery, output_folder, run_worker, run_gui


class SilentLog:
    def debug(self, msg): pass
    def warning(self, msg): pass
    def error(self, msg): pass


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    """Static files with byte ranges, as FFmpeg's HTTP reader expects from a CDN."""
    protocol_version = 'HTTP/1.1'

    def log_message(self, *args): pass

    def do_GET(self):
        path = Path(self.translate_path(self.path.split('?')[0]))
        if not path.is_file():
            return self.send_error(404)
        data = path.read_bytes()
        start, end = 0, len(data) - 1
        header = self.headers.get('Range', '')
        if header.startswith('bytes='):
            first, _, last = header[6:].split(',')[0].partition('-')
            start = int(first) if first else max(0, len(data) - int(last))
            end = min(int(last), len(data) - 1) if first and last else end
        if start >= len(data):
            self.send_response(416)
            self.send_header('Content-Range', f'bytes */{len(data)}')
            self.send_header('Content-Length', '0')
            self.end_headers()
            return
        self.send_response(206 if header else 200)
        self.send_header('Content-Type', self.guess_type(str(path)))
        self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Content-Length', str(end - start + 1))
        if header:
            self.send_header('Content-Range', f'bytes {start}-{end}/{len(data)}')
        self.end_headers()
        self.wfile.write(data[start:end + 1])


HOOKS = {'progress': lambda event: None, 'postprocess': lambda event: None}


def streams(path):
    """FFmpeg's stream description lines for a media file."""
    result = subprocess.run([ffmpeg_path(), '-hide_banner', '-i', str(path)], capture_output=True, text=True)
    return [line.strip() for line in result.stderr.splitlines() if 'Stream #' in line]


def fixture(root, name='sample.mp4', seconds=2):
    path = Path(root) / name
    subprocess.run([ffmpeg_path(), '-hide_banner', '-loglevel', 'error', '-f', 'lavfi', '-i', 'testsrc2=size=320x180:rate=25',
                    '-f', 'lavfi', '-i', 'sine=frequency=440:sample_rate=44100', '-t', str(seconds), '-c:v', 'libx264',
                    '-c:a', 'aac', '-shortest', '-movflags', '+faststart', str(path)], check=True, capture_output=True)
    return path


class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.app_temp = tempfile.TemporaryDirectory()
        self.app_patch = patch('kanal_indirici.APP_DIR', Path(self.app_temp.name))
        self.app_patch.start()

    def tearDown(self):
        self.app_patch.stop()
        self.app_temp.cleanup()

    def test_profiles_presets_and_ranges(self):
        self.assertEqual(clean_profile({}), DEFAULTS)
        audio = clean_profile({'format': 'mp3', 'quality': '192 kbps', 'video_codec': 'h265', 'mute': True, 'subtitles': True})
        self.assertEqual((audio['format'], audio['video_codec'], audio['mute'], audio['subtitles']), ('MP3', 'copy', False, False))
        self.assertEqual(clean_profile({'format': 'FLAC', 'quality': '320 kbps'})['quality'], 'Kayıpsız')
        self.assertEqual(clean_profile({'crf': 99})['crf'], 35)
        self.assertFalse(clean_profile({'mute': True, 'normalize': True})['normalize'])
        self.assertEqual(clean_profile({'sub_langs': ' TR; en-US , ../x'})['sub_langs'], 'tr,en-us')
        for name in PRESETS:
            self.assertEqual(matching_preset(preset_profile(name)), name)
        self.assertIsNone(matching_preset({'format': 'MP4', 'crf': 18, 'video_codec': 'h264', 'quality': '480p'}))
        mine = {'Telefon': {'format': 'MP4', 'quality': '480p', 'video_codec': 'h264', 'crf': 28}}
        self.assertEqual(matching_preset(mine['Telefon'], mine), 'user:Telefon')
        self.assertEqual(parse_time('1:30'), 90)
        self.assertEqual(parse_time('1:02:03'), 3723)
        self.assertEqual(parse_time('75,5'), 75.5)
        self.assertIsNone(parse_time(' '))
        for bad in ('1:75', 'abc', '-3', '1::2'):
            with self.assertRaises(ValueError):
                parse_time(bad)
        self.assertIsNone(trim_range('', ''))
        self.assertEqual(trim_range('', '0:10'), (0, 10))
        self.assertEqual(trim_range('1:00', '')[1], float('inf'))
        with self.assertRaises(ValueError):
            trim_range('2:00', '1:00')
        self.assertEqual(range_suffix({'trim_start': '0:30', 'trim_end': '1:15'}), ' [0.30-1.15]')
        # Pre-0.2 resume archives keep their identity for unchanged jobs.
        self.assertEqual(variant_key({'format': 'MP4', 'quality': 'En yüksek'}), 'MP4|En yüksek')
        self.assertEqual(variant_key({'format': 'MP3', 'quality': '320 kbps', 'sub_langs': 'de'}), 'MP3|320 kbps')
        self.assertNotEqual(variant_key({'format': 'MP4', 'quality': 'En yüksek', 'mute': True}), 'MP4|En yüksek')
        self.assertNotEqual(variant_key({'format': 'MP4', 'quality': 'En yüksek', 'trim_end': '0:10'}), 'MP4|En yüksek')

    def test_options_for_each_profile(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            def options(**job):
                return make_options({'format': 'MP4', 'quality': 'En yüksek', **job}, folder, SilentLog(), HOOKS)
            default = options()
            self.assertEqual(default['format'], 'bv*+ba/b')
            self.assertNotIn('tekniva_profile', default)
            self.assertNotIn('download_ranges', default)
            muted = options(quality='1080p', mute=True)
            self.assertEqual(muted['format'], 'bv*[height<=1080]/b[height<=1080]')
            self.assertTrue(muted['tekniva_profile']['mute'])
            limited = options(fps='30')
            self.assertEqual(limited['format'], 'bv*[fps<=30]+ba/b[fps<=30]/bv*+ba/b')
            mkv = options(format='MKV', subtitles=True, auto_subs=True, sub_langs='tr,en', chapters=True)
            self.assertEqual(mkv['merge_output_format'], 'mkv')
            self.assertEqual(mkv['subtitleslangs'], ['tr', 'en'])
            self.assertTrue(mkv['writeautomaticsub'])
            # Subtitle files are temporary app data, never left beside the video.
            self.assertIn('altyazilar', mkv['outtmpl']['subtitle'])
            self.assertFalse(Path(mkv['outtmpl']['subtitle']).is_relative_to(folder))
            self.assertEqual([pp['key'] for pp in mkv['postprocessors']], ['FFmpegVideoRemuxer', 'FFmpegEmbedSubtitle', 'FFmpegMetadata'])
            h264 = options(video_codec='h264', crf=20, normalize=True)
            self.assertEqual(h264['tekniva_profile']['crf'], 20)
            section = options(trim_start='0:05', trim_end='0:15')
            self.assertEqual(list(section['download_ranges']({}, None)), [{'start_time': 5.0, 'end_time': 15.0}])
            mp3 = options(format='MP3', quality='192 kbps', normalize=True)
            self.assertIn('loudnorm', ' '.join(mp3['postprocessor_args']['extractaudio+ffmpeg_o']))
            self.assertEqual(mp3['postprocessors'][0]['preferredquality'], '192')
            m4a = options(format='M4A')
            self.assertEqual(m4a['format'], 'bestaudio[ext=m4a]/bestaudio/best')
            self.assertTrue(m4a['tekniva_tags'])
            wav = options(format='WAV')
            self.assertNotIn('writethumbnail', wav)
            self.assertNotIn('tekniva_tags', wav)

    def test_transform_arguments(self):
        self.assertIsNone(transform_arguments(DEFAULTS, {'acodec': 'aac'}, 'a.mp4'))
        self.assertIsNone(transform_arguments({**DEFAULTS, 'mute': True}, {'acodec': 'none'}, 'a.mp4'))
        muted = transform_arguments({**DEFAULTS, 'mute': True}, {'acodec': 'opus'}, 'a.mp4')
        self.assertIn('-an', muted)
        self.assertEqual(muted[muted.index('-c:v') + 1], 'copy')
        hevc = transform_arguments({**DEFAULTS, 'video_codec': 'h265', 'crf': 27}, {'acodec': 'aac'}, 'a.mp4')
        self.assertEqual(hevc[hevc.index('-c:v') + 1], 'libx265')
        self.assertIn('hvc1', hevc)
        self.assertNotIn('hvc1', transform_arguments({**DEFAULTS, 'video_codec': 'h265'}, {}, 'a.mkv'))
        self.assertIn('loudnorm', ' '.join(transform_arguments({**DEFAULTS, 'format': 'OPUS', 'normalize': True}, {}, 'a.opus')))
        self.assertIsNone(transform_arguments({**DEFAULTS, 'format': 'MP3', 'normalize': True}, {}, 'a.mp3'))

    def test_one_pass_transform_on_real_media(self):
        with tempfile.TemporaryDirectory() as directory:
            source = fixture(directory)
            cases = [({'mute': True}, ['Video: h264'], ['Audio:']),
                     ({'video_codec': 'h265', 'crf': 30, 'encoder_preset': 'veryfast'}, ['Video: hevc', 'Audio: aac'], []),
                     ({'video_codec': 'h264', 'normalize': True, 'encoder_preset': 'veryfast'}, ['Video: h264', 'Audio: aac'], [])]
            for index, (change, present, absent) in enumerate(cases):
                target = Path(directory) / f'case{index}.mp4'
                target.write_bytes(source.read_bytes())
                processor = MediaTransformPP(yt_dlp.YoutubeDL({'quiet': True}), {**DEFAULTS, **change}, ffmpeg_path(), Path(directory) / 'progress.txt')
                processor.run({'filepath': str(target), 'acodec': 'aac'})
                description = ' '.join(streams(target))
                for text in present:
                    self.assertIn(text, description)
                for text in absent:
                    self.assertNotIn(text, description)
                self.assertFalse(list(Path(directory).glob('*.tekniva-temp.*')))
            self.assertIn('out_time', (Path(directory) / 'progress.txt').read_text(encoding='utf-8'))

    def test_real_section_and_muted_download(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root, seconds=4)
            server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(QuietHandler, directory=directory))
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                url = f'http://127.0.0.1:{server.server_port}/sample.mp4'
                info = {'_type': 'video', 'id': 'sample', 'title': 'Klip', 'webpage_url': url, 'url': url, 'ext': 'mp4',
                        'vcodec': 'h264', 'acodec': 'aac', 'height': 180, 'duration': 4, 'extractor_key': 'Generic'}
                for name, job in [('section', {'trim_start': '0:01', 'trim_end': '0:03'}), ('muted', {'mute': True})]:
                    output = root / name
                    output.mkdir()
                    options = make_options({'format': 'MP4', 'quality': 'En yüksek', **job}, output, SilentLog(), HOOKS)
                    # Like Windows: the bundled FFmpeg is never on PATH.
                    with patch.object(yt_dlp.YoutubeDL, 'extract_info', side_effect=lambda *args, **kwargs: dict(info)), \
                         patch.dict('os.environ', {'PATH': str(root / 'empty')}):
                        download_with_recovery(url, options, lambda *args, **kwargs: None)
                    files = list(output.glob('*.mp4'))
                    self.assertEqual(len(files), 1, name)
                    description = ' '.join(streams(files[0]))
                    probe = subprocess.run([ffmpeg_path(), '-hide_banner', '-i', str(files[0])], capture_output=True, text=True).stderr
                    duration = [line for line in probe.splitlines() if 'Duration:' in line][0]
                    seconds = sum(float(part) * 60 ** index for index, part in enumerate(reversed(duration.split('Duration:')[1].split(',')[0].strip().split(':'))))
                    if name == 'section':
                        self.assertLess(seconds, 3.5)
                        self.assertIn('Audio:', description)
                    else:
                        self.assertGreater(seconds, 3.5)
                        self.assertNotIn('Audio:', description)
            finally:
                server.shutdown()
                server.server_close()

    def test_audio_formats_with_cover_and_tags(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root)
            from PIL import Image
            Image.new('RGB', (90, 90), '#147D70').save(root / 'cover.png')
            server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(QuietHandler, directory=directory))
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                url = f'http://127.0.0.1:{server.server_port}/sample.mp4'
                for fmt, quality, codec in [('M4A', 'Orijinal', 'Audio: aac'), ('OPUS', 'Orijinal', 'Audio: opus'),
                                            ('FLAC', 'Kayıpsız', 'Audio: flac'), ('WAV', 'Kayıpsız', 'Audio: pcm_s16le'),
                                            ('MP3', '128 kbps', 'Audio: mp3')]:
                    output = root / fmt
                    output.mkdir()
                    options = make_options({'format': fmt, 'quality': quality, 'normalize': fmt in ('OPUS', 'MP3')}, output, SilentLog(), HOOKS)
                    info = {'_type': 'video', 'id': 'sample', 'title': 'Şarkı', 'artist': 'Tekniva', 'webpage_url': url, 'url': url,
                            'ext': 'mp4', 'vcodec': 'h264', 'acodec': 'aac', 'extractor_key': 'Generic',
                            'thumbnails': [{'url': f'http://127.0.0.1:{server.server_port}/cover.png', 'id': 'cover'}]}
                    with patch.object(yt_dlp.YoutubeDL, 'extract_info', side_effect=lambda *args, **kwargs: dict(info)):
                        download_with_recovery(url, options, lambda *args, **kwargs: None)
                    files = [path for path in output.iterdir()]
                    self.assertEqual([path.name for path in files], ['Şarkı.' + fmt.lower()], fmt)
                    description = ' '.join(streams(files[0]))
                    self.assertIn(codec, description)
                    if fmt == 'WAV':
                        continue
                    import mutagen
                    tags = mutagen.File(files[0])
                    if fmt == 'M4A':
                        self.assertEqual(tags['\xa9ART'], ['Tekniva'])
                        self.assertTrue(bytes(tags['covr'][0]).startswith(b'\xff\xd8'))
                    elif fmt == 'FLAC':
                        self.assertEqual(tags['artist'], ['Tekniva'])
                        self.assertEqual(tags.pictures[0].type, 3)
                    elif fmt == 'OPUS':
                        self.assertEqual(tags['artist'], ['Tekniva'])
                        self.assertTrue(tags['metadata_block_picture'])
                    else:
                        self.assertEqual(str(tags.tags['TPE1']), 'Tekniva')
            finally:
                server.shutdown()
                server.server_close()

    def test_type_folders_names_and_sections(self):
        written = []
        class Downloader:
            def __init__(self, options): self.options = options
            def add_post_processor(self, processor): pass
            def __enter__(self): return self
            def __exit__(self, *args): pass
            def extract_info(self, url, download): return {'id': url.split('v=')[-1]}
            def process_ie_result(self, info, download):
                template = self.options['outtmpl']
                template = template['default'] if isinstance(template, dict) else template
                path = Path(template.replace('%(ext)s', self.options['merge_output_format'] if 'merge_output_format' in self.options else 'mp3'))
                path.write_bytes(b'media')
                written.append((path, self.options.get('download_ranges')))
                return info
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            entry = {'id': 'SyQi3gH-Ol4', 'title': 'Gece', 'channel': 'Tekniva Sessions', 'artist': 'Tekniva'}
            job = {'action': 'download', 'url': 'https://youtu.be/SyQi3gH-Ol4', 'all_tabs': False, 'selected_entries': [entry],
                   'channel_title': 'Kuyruk', 'format': 'MP3', 'quality': '320 kbps', 'output': str(root),
                   'organize': 'type', 'type_folder': 'Müzik', 'name_pattern': 'artist_title',
                   'events': str(root / 'events.jsonl'), 'log': str(root / 'log.txt')}
            self.assertEqual(output_folder(job, entry), root / 'Müzik')
            self.assertEqual(output_folder({**job, 'format': 'MP4', 'type_folder': None, 'artist_subfolders': True}, entry),
                             root / 'Video' / 'Tekniva')
            path = root / 'job.json'
            path.write_text(json.dumps(job), encoding='utf-8')
            with patch('kanal_indirici.create_downloader', Downloader):
                self.assertEqual(run_worker(path), 0)
                self.assertEqual(written[-1][0], root / 'Müzik' / 'Tekniva - Gece.mp3')
                job.update(format='MP4', quality='En yüksek', type_folder='Video', name_pattern='title', trim_start='0:10', trim_end='0:20')
                path.write_text(json.dumps(job), encoding='utf-8')
                self.assertEqual(run_worker(path), 0)
                self.assertEqual(written[-1][0], root / 'Video' / 'Gece [0.10-0.20].mp4')
                self.assertIsNotNone(written[-1][1])
                # The full video is a different file from the section.
                job.update(trim_start='', trim_end='')
                path.write_text(json.dumps(job), encoding='utf-8')
                self.assertEqual(run_worker(path), 0)
                self.assertEqual(written[-1][0], root / 'Video' / 'Gece.mp4')
            for folder in (root / 'Müzik', root / 'Video'):
                self.assertFalse(list(folder.glob('*.json')) + list(folder.glob('*.txt')))

    def test_missing_subtitles_do_not_fail_the_video(self):
        attempts = []
        class Downloader:
            def __init__(self, options):
                attempts.append(options)
            def __enter__(self): return self
            def __exit__(self, *args): pass
            def add_post_processor(self, processor): pass
            def extract_info(self, url, download): return {'id': 'x', 'height': 720}
            def process_ie_result(self, info, download):
                if attempts[-1].get('writesubtitles'):
                    raise yt_dlp.utils.DownloadError('Unable to download video subtitles for tr: HTTP Error 429')
                return info
        with tempfile.TemporaryDirectory() as directory:
            options = make_options({'format': 'MP4', 'quality': 'En yüksek', 'subtitles': True}, Path(directory), SilentLog(), HOOKS)
            with patch('kanal_indirici.create_downloader', Downloader):
                self.assertTrue(download_with_recovery('https://youtu.be/x', options, lambda *args, **kwargs: None, sleep=lambda n: None))
        self.assertEqual(len(attempts), 2)
        self.assertNotIn('FFmpegEmbedSubtitle', [pp['key'] for pp in attempts[-1]['postprocessors']])

    def test_gui_presets_controls_and_job(self):
        def verify(app):
            app.preset_id.set('preset_video_1080_h264')
            app.preset_selected()
            self.assertEqual((app.fmt.get(), app.quality.get(), app.video_codec.get()), ('MP4', '1080p', 'h264'))
            self.assertIn('H.264 RF 22', app.summary.get())
            self.assertNotIn('disabled', app.encoder_choice.box.state())
            app.format_choice.box.current(app.format_choice.values.index('MP3'))
            app.format_choice.selected()
            self.assertEqual(app.quality.get(), '320 kbps')
            self.assertIn('disabled', app.codec_choice.box.state())
            self.assertIn('disabled', app.mute_check.state())
            self.assertEqual(app.preset_id.get(), 'preset_music_mp3')
            app.organize.set('type')
            app.output_changed()
            self.assertTrue(app.summary.get().endswith(str(Path(app.output.get()) / app.t('folder_audio'))))
            app.apply_profile(preset_profile('preset_video_mute'))
            self.assertIn('disabled', app.normalize_check.state())
            app.crf_scale.set(30)
            app.crf_moved('30')
            app.video_codec.set('h265')
            app.profile_changed()
            self.assertEqual(app.preset_id.get(), 'custom')
            with patch('tekniva_gui.simpledialog.askstring', return_value='Telefon'):
                app.save_preset()
            self.assertEqual(app.preset_id.get(), 'user:Telefon')
            self.assertNotIn('disabled', app.preset_delete_btn.state())
            app.trim_start.set('1:00')
            app.trim_end.set('0:30')
            self.assertIn('⚠', app.summary.get())
            app.handle({'kind': 'list', 'folder': 'x', 'channel': 'T', 'entries': [{'id': 'SyQi3gH-Ol4', 'title': 'Gece'}]})
            app.selected_ids = {'SyQi3gH-Ol4'}
            with tempfile.TemporaryDirectory() as directory, \
                 patch('tekniva_gui.messagebox.showerror') as error, patch('tekniva_gui.node_path', return_value='node'), \
                 patch('tekniva_gui.subprocess.Popen') as popen, patch('kanal_indirici.APP_DIR', Path(directory)):
                app.output.set(directory)
                app.start('download')
                error.assert_called_once()
                popen.assert_not_called()
                app.trim_start.set('0:10')
                app.trim_end.set('')
                with patch('tekniva_gui.shutil.disk_usage', return_value=type('U', (), {'free': 10 * 1024**3})()):
                    app.start('download')
                job_file = Path(popen.call_args.args[0][-1])
                job = json.loads(job_file.read_text(encoding='utf-8'))
                self.assertEqual((job['video_codec'], job['crf'], job['mute'], job['trim_start']), ('h265', 30, True, '0:10'))
                self.assertEqual(job['type_folder'], app.t('folder_video'))
                self.assertNotIn('user_presets', job)
                app.process = None
                app.busy(False)
            with patch('tekniva_gui.messagebox.askyesno', return_value=True):
                app.delete_preset()
            self.assertNotIn('Telefon', app.user_presets)
            for language in ('en', 'ar', 'hi', 'tr'):
                app.language = language
                app.refresh_language()
                self.assertEqual(app.notebook.tab(1, 'text'), app.t('tab_video'))
        run_gui(test_callback=verify)


if __name__ == '__main__':
    unittest.main(verbosity=2)
