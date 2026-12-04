"""Automatic updates (latest yt-dlp nightly, new program releases) and local subtitle files."""
import hashlib
import io
import json
import os
import queue
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

import updates
from dependencies import ffmpeg_path
from media_processing import embed_subtitles, subtitle_language, subtitle_text
from test_profiles import fixture, streams

HERE = Path(__file__).resolve().parent


def ytdlp_zip(path, version='2099.01.01.000000'):
    """A zipimport 'yt-dlp' binary like the nightly asset: shebang + zip of the package."""
    import yt_dlp
    package = Path(yt_dlp.__file__).parent
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
        for file in package.rglob('*.py'):
            relative = file.relative_to(package.parent).as_posix()
            text = file.read_text(encoding='utf-8')
            if relative == 'yt_dlp/version.py':
                text = text.replace(yt_dlp.version.__version__, version)
            archive.writestr(relative, text)
        archive.writestr('__main__.py', 'import yt_dlp\nyt_dlp.main()\n')
    data = b'#!/usr/bin/env python3\n' + buffer.getvalue()
    Path(path).write_bytes(data)
    return data


class FakeWeb:
    def __init__(self, files):
        self.files, self.calls = files, []

    def __call__(self, url, limit=0, progress=None, accept=None):
        self.calls.append(url)
        if progress:
            progress(100)
        return self.files[url]


class UpdateTests(unittest.TestCase):
    def test_version_ordering(self):
        self.assertGreater(updates.version_tuple('2026.11.02.010203'), updates.version_tuple('2026.10.10.233141.dev0'))
        self.assertEqual(updates.version_tuple('v0.3.0-beta'), updates.version_tuple('beta 0.3.0'))
        self.assertGreater(updates.version_tuple('v0.10.0-beta'), updates.version_tuple('v0.9.9-beta'))

    def test_latest_ytdlp_is_downloaded_verified_and_used(self):
        with tempfile.TemporaryDirectory() as directory:
            app = Path(directory)
            data = ytdlp_zip(app / 'source.bin')
            digest = hashlib.sha256(data).hexdigest()
            release = {'tag_name': '2099.01.01.000000', 'assets': [
                {'name': 'yt-dlp', 'browser_download_url': 'https://x/yt-dlp'},
                {'name': 'SHA2-256SUMS', 'browser_download_url': 'https://x/sums'}]}
            web = FakeWeb({updates.API + updates.YTDLP_REPO + '/releases/latest': json.dumps(release).encode(),
                           'https://x/sums': f'{"0" * 64}  yt-dlp.exe\n{digest}  yt-dlp\n'.encode(),
                           'https://x/yt-dlp': data})
            self.assertEqual(updates.update_ytdlp(app, fetch=web), '2099.01.01.000000')
            self.assertEqual(updates.current_ytdlp_version(app), '2099.01.01.000000')
            self.assertIsNone(updates.update_ytdlp(app, fetch=web))  # already newest
            # A new worker process imports the downloaded copy, not the bundled one.
            code = f'import sys; sys.path.insert(0, {str(HERE)!r}); import updates; updates.activate_ytdlp({str(app)!r}); ' \
                   'import yt_dlp; print(yt_dlp.version.__version__, yt_dlp.__file__)'
            output = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, check=True).stdout
            self.assertIn('2099.01.01.000000', output)
            self.assertIn('yt-dlp-2099.01.01.000000.zip', output)
            # Turning automatic updates off returns to the bundled copy.
            (app / 'ayarlar.json').write_text(json.dumps({'auto_update': False}), encoding='utf-8')
            output = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, check=True).stdout
            self.assertNotIn('2099', output)
            # A tampered file is ignored.
            (app / 'ayarlar.json').unlink()
            archive = app / 'veri' / 'yt-dlp' / 'yt-dlp-2099.01.01.000000.zip'
            archive.write_bytes(archive.read_bytes() + b'x')
            output = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, check=True).stdout
            self.assertNotIn('2099', output)

    def test_bad_ytdlp_download_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            app = Path(directory)
            release = {'tag_name': '2099.02.02.000000', 'assets': [
                {'name': 'yt-dlp', 'browser_download_url': 'https://x/yt-dlp'},
                {'name': 'SHA2-256SUMS', 'browser_download_url': 'https://x/sums'}]}
            files = {updates.API + updates.YTDLP_REPO + '/releases/latest': json.dumps(release).encode(),
                     'https://x/sums': f'{"1" * 64}  yt-dlp\n'.encode(), 'https://x/yt-dlp': b'not a zip'}
            with self.assertRaises(ValueError):
                updates.update_ytdlp(app, fetch=FakeWeb(files))
            # Correct checksum but not importable: never activated.
            files['https://x/sums'] = f'{hashlib.sha256(b"not a zip").hexdigest()}  yt-dlp\n'.encode()
            with self.assertRaises(RuntimeError):
                updates.update_ytdlp(app, fetch=FakeWeb(files))
            self.assertIsNone(updates.read_active(app))
            self.assertFalse(list((app / 'veri' / 'yt-dlp').glob('*.zip*')))

    def test_program_release_download_and_replace(self):
        exe = b'MZ new program'
        sums = f'{hashlib.sha256(exe).hexdigest()}  Tekniva-YT-Downloader-0.9.0-Windows-x64.exe\n'.encode()
        releases = [
            {'tag_name': 'v0.9.1-beta', 'draft': True, 'assets': []},
            {'tag_name': 'v0.9.0-beta', 'draft': False, 'html_url': 'https://x/page', 'assets': [
                {'name': 'Tekniva-YT-Downloader-0.9.0-Windows-x64.exe', 'browser_download_url': 'https://x/exe'},
                {'name': 'Tekniva-YT-Downloader-0.9.0-Windows-x64.zip', 'browser_download_url': 'https://x/zip'},
                {'name': 'SHA256SUMS.txt', 'browser_download_url': 'https://x/sums'}]},
            {'tag_name': 'v0.3.0-beta', 'draft': False, 'assets': []}]
        web = FakeWeb({updates.API + updates.APP_REPO + '/releases?per_page=15': json.dumps(releases).encode(),
                       'https://x/sums': sums, 'https://x/exe': exe})
        self.assertIsNone(updates.latest_app_release('beta 0.9.0', fetch=web))
        release = updates.latest_app_release('beta 0.3.0', fetch=web)
        self.assertEqual(release['version'], 'v0.9.0-beta')
        with tempfile.TemporaryDirectory() as directory:
            app = Path(directory)
            path = updates.download_app_update(app, release, fetch=web)
            self.assertEqual(path.read_bytes(), exe)
            self.assertEqual(updates.ready_update(app, 'beta 0.3.0')[1], path)
            self.assertIsNone(updates.ready_update(app, 'beta 0.9.0'))
            # The new EXE copies itself over the old one once the old process ends.
            old = app / 'Tekniva YT Downloader.exe'
            old.write_bytes(b'MZ old program')
            finished = subprocess.Popen([sys.executable, '-c', 'pass'])
            finished.wait()
            with patch.object(sys, 'executable', str(path)), patch('updates.subprocess.Popen') as start:
                updates.finish_update([str(old), str(finished.pid), '1'])
            self.assertEqual(old.read_bytes(), exe)
            start.assert_called_once()
            self.assertEqual(start.call_args.args[0], [str(old)])
            self.assertIsNone(updates.ready_update(app, 'beta 0.3.0'))
            updates.clean_finished_updates(app, 'beta 0.9.0')
            self.assertFalse(path.exists())
            with patch.object(sys, 'frozen', False, create=True), self.assertRaises(RuntimeError):
                updates.apply_app_update(path)

    def test_checks_are_throttled(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertTrue(updates.due(directory))
            self.assertFalse(updates.due(directory))
            self.assertTrue(updates.due(directory, force=True))


class LocalSubtitleTests(unittest.TestCase):
    def test_language_and_encoding(self):
        self.assertEqual(subtitle_language('Film.tr.srt'), 'tr')
        self.assertEqual(subtitle_language('film_eng.srt'), 'en')
        self.assertEqual(subtitle_language('Film - Turkish.ass'), 'tr')
        self.assertEqual(subtitle_language('bolum1.srt', 'de'), 'de')
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'a.srt'
            path.write_bytes('1\n00:00:00,000 --> 00:00:01,000\nĞüşıöç İyi\n'.encode('cp1254'))
            self.assertIn('Ğüşıöç İyi', subtitle_text(path))
            path.write_bytes('﻿Ğüş'.encode('utf-8'))
            self.assertEqual(subtitle_text(path), 'Ğüş')

    def test_embed_into_mp4_and_mkv_without_reencoding(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = fixture(root)
            srt = root / 'film.tr.srt'
            srt.write_bytes('1\n00:00:00,000 --> 00:00:01,500\nÇağrı şöyle dedi: ğüşıöç\n'.encode('cp1254'))
            vtt = root / 'film.en.vtt'
            vtt.write_text('WEBVTT\n\n00:00.000 --> 00:01.000\nHello\n', encoding='utf-8')
            ass = root / 'film.tr.ass'
            ass.write_text('[Script Info]\nScriptType: v4.00+\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Default,Arial,20,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,1,0,2,10,10,10,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\nDialogue: 0,0:00:00.00,0:00:01.00,Default,,0,0,0,,Merhaba\n', encoding='utf-8')
            for ext, expected in (('.mp4', 'mov_text'), ('.mkv', None)):
                video = root / ('video' + ext)
                if ext == '.mp4':
                    shutil.copy(source, video)
                else:
                    subprocess.run([ffmpeg_path(), '-loglevel', 'error', '-i', str(source), '-c', 'copy', str(video)], check=True)
                before = [line for line in streams(video) if 'Video:' in line]
                subs = [{'path': str(srt), 'lang': 'tr'}, {'path': str(vtt), 'lang': 'en'}]
                if ext == '.mkv':
                    subs.append({'path': str(ass), 'lang': 'tr'})
                self.assertEqual(embed_subtitles(ffmpeg_path(), video, subs, root / 'work'), len(subs))
                lines = streams(video)
                subtitle_lines = [line for line in lines if 'Subtitle:' in line]
                self.assertEqual(len(subtitle_lines), len(subs), lines)
                self.assertIn('(tur)', subtitle_lines[0])
                self.assertIn('(eng)', subtitle_lines[1])
                if expected:
                    self.assertTrue(all(expected in line for line in subtitle_lines))
                else:
                    self.assertIn('ass', subtitle_lines[2])
                self.assertEqual([line for line in lines if 'Video:' in line], before)  # copied, not re-encoded
                text = subprocess.run([ffmpeg_path(), '-loglevel', 'error', '-i', str(video), '-map', '0:s:0', '-f', 'srt', '-'],
                                      capture_output=True).stdout.decode('utf-8')
                self.assertIn('ğüşıöç', text)
                # Adding more later keeps the existing tracks.
                embed_subtitles(ffmpeg_path(), video, [{'path': str(vtt), 'lang': 'de'}], root / 'work')
                self.assertEqual(len([line for line in streams(video) if 'Subtitle:' in line]), len(subs) + 1)
            self.assertFalse(list((root / 'work').iterdir()))
            with self.assertRaises(ValueError):
                embed_subtitles(ffmpeg_path(), root / 'x.mp3', [{'path': str(srt)}], root / 'work')

    def test_worker_adds_attached_subtitles_after_download(self):
        from kanal_indirici import run_worker
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            source = fixture(root)
            srt = root / 'altyazi.tr.srt'
            srt.write_text('1\n00:00:00,000 --> 00:00:01,000\nMerhaba\n', encoding='utf-8')

            class Downloader:
                def __init__(self, options): self.options = options
                def add_post_processor(self, processor): pass
                def __enter__(self): return self
                def __exit__(self, *args): pass
                def extract_info(self, url, download): return {'id': 'SyQi3gH-Ol4'}
                def process_ie_result(self, info, download):
                    template = self.options['outtmpl']
                    template = template['default'] if isinstance(template, dict) else template
                    shutil.copy(source, template.replace('%(ext)s', 'mp4'))
                    return info
            entry = {'id': 'SyQi3gH-Ol4', 'title': 'Gece', 'url': 'https://youtu.be/SyQi3gH-Ol4',
                     'local_subs': [{'path': str(srt), 'lang': 'tr'}]}
            out = root / 'out'
            job = {'action': 'download', 'url': entry['url'], 'all_tabs': False, 'selected_entries': [entry],
                   'channel_title': 'Kuyruk', 'format': 'MP4', 'quality': 'En yüksek', 'output': str(out),
                   'events': str(root / 'events.jsonl'), 'log': str(root / 'log.txt')}
            path = root / 'job.json'
            path.write_text(json.dumps(job), encoding='utf-8')
            with tempfile.TemporaryDirectory() as app, patch('kanal_indirici.APP_DIR', Path(app)), \
                 patch('kanal_indirici.create_downloader', Downloader):
                self.assertEqual(run_worker(path), 0)
            self.assertTrue(any('Subtitle:' in line for line in streams(out / 'Gece.mp4')))
            events = [json.loads(line) for line in (root / 'events.jsonl').read_text(encoding='utf-8').splitlines()]
            item = next(event for event in events if event['kind'] == 'item')
            self.assertTrue(item['local_subs_added'])

    def test_gui_local_subtitles_and_update_button(self):
        from kanal_indirici import run_gui

        def verify(app):
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                video = fixture(root, 'Bitti.mp4')
                srt = root / 'Bitti.tr.srt'
                srt.write_text('1\n00:00:00,000 --> 00:00:01,000\nMerhaba\n', encoding='utf-8')
                app.handle({'kind': 'list', 'folder': 'x', 'channel': 'T', 'entries': [
                    {'id': 'SyQi3gH-Ol4', 'title': 'Bekleyen'}, {'id': 'dQw4w9WgXcQ', 'title': 'Bitti'}]})
                with patch('tekniva_gui.messagebox.showinfo') as info:
                    app.selected_ids.clear()
                    app.add_local_subtitles(files=[str(srt)])
                    info.assert_called_once()
                app.add_local_subtitles(['SyQi3gH-Ol4'], files=[str(srt), str(root / 'not-a-subtitle.txt')])
                self.assertEqual(app.entries['SyQi3gH-Ol4']['local_subs'], [{'path': str(srt), 'lang': 'tr'}])
                self.assertIn(app.t('local_subs_count', n=1), app.table.set('SyQi3gH-Ol4', 'state'))
                app.clear_local_subtitles(['SyQi3gH-Ol4'])
                self.assertNotIn('local_subs', app.entries['SyQi3gH-Ol4'])
                app.entries['dQw4w9WgXcQ']['filepath'] = str(video)
                app.set_state('dQw4w9WgXcQ', 'completed', 100)
                app.add_local_subtitles(['dQw4w9WgXcQ'], files=[str(srt)])
                deadline = time.monotonic() + 30
                while 'Subtitle:' not in ' '.join(streams(video)) and time.monotonic() < deadline:
                    time.sleep(0.2)
                time.sleep(0.3)
                app.poll_updates()
                self.assertTrue(any('Subtitle:' in line for line in streams(video)))
                self.assertIn('Bitti', app.status.get())
            app.show_update({'version': 'v9.9.9-beta'}, Path('new.exe'))
            self.assertIn('v9.9.9-beta', app.update_btn.cget('text'))
            app.process = object()
            with patch('tekniva_gui.messagebox.showinfo') as busy, patch('tekniva_gui.updates.apply_app_update') as apply:
                app.install_update()
                busy.assert_called_once()
                apply.assert_not_called()
            app.process = None
        run_gui(test_callback=verify)


if __name__ == '__main__':
    unittest.main(verbosity=2)
