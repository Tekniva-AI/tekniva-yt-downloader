"""Reproducible README screenshots with sample rows; no network or user files.

Run on Windows: python program/kanal_indirici.py --screenshots docs/images
"""
import sys
from pathlib import Path

DEMO = [
    ('demo0000001', 'Tekniva Sessions - Gece Yolculuğu', 'Tekniva Sessions', 242, ('completed', 100), '#2E8B7A'),
    ('demo0000002', 'Tekniva Sessions - Yeni Bir Gün', 'Tekniva Sessions', 196, ('downloading', 64), '#7A4E9A'),
    ('demo0000003', 'Akustik Seri - Sahil', 'Tekniva Sessions', 218, ('waiting', 0), '#A87C2E'),
    ('demo0000004', 'Studio Live - Renkler', 'Tekniva Studio', 263, ('waiting', 0), '#3E6FB0'),
    ('demo0000005', 'Tekniva Rehberi - İlk Adımlar', 'Tekniva Studio', 387, ('waiting', 0), '#2E8B7A'),
    ('demo0000006', 'Atölye Kayıtları - Bölüm 1', 'Tekniva Studio', 1514, ('waiting', 0), '#B0503E'),
]


def cover(color):
    from PIL import Image, ImageDraw
    image = Image.new('RGB', (54, 32), color)
    draw = ImageDraw.Draw(image)
    draw.polygon([(0, 32), (16, 14), (28, 26), (38, 18), (54, 32)], fill='#FFFFFF')
    draw.ellipse((36, 4, 48, 16), outline='#FFFFFF', width=2)
    return image


def fill(app):
    from PIL import ImageTk
    app.action = 'restore'
    app.handle({'kind': 'list', 'channel': 'Tekniva', 'folder': app.output.get(), 'skipped_live': 0,
                'entries': [{'id': i, 'title': title, 'channel': channel, 'duration': duration,
                             'url': 'https://www.youtube.com/watch?v=' + i} for i, title, channel, duration, _, _ in DEMO]})
    for i, _, _, _, state, color in DEMO:
        app.set_state(i, *state)
        image = ImageTk.PhotoImage(cover(color), master=app.root)
        app.thumbnail_images[i] = image
        app.table.item(i, image=image)
    app.selected_ids = {DEMO[0][0], DEMO[1][0], DEMO[2][0]}
    app.render_selection()
    app.url.set('https://www.youtube.com/@Tekniva')
    app.status.set('Tekniva Sessions - Yeni Bir Gün')
    app.detail.set('Parça: 64% · 6.8 MB/sn · kalan: 0:09   —   Tanıtım görünümü, örnek içerikler.')
    app.count.set('1/3 işlendi · 1 indirildi · 0 zaten vardı · 0 hata')
    app.current_bar['value'] = 64
    app.overall_bar['value'] = 33
    app.action = None


def grab(widget, path):
    """Capture a window including its title bar on Windows."""
    from PIL import ImageGrab
    widget.update()
    widget.after(400)
    widget.update()
    bbox = (widget.winfo_rootx(), widget.winfo_rooty(),
            widget.winfo_rootx() + widget.winfo_width(), widget.winfo_rooty() + widget.winfo_height())
    if sys.platform == 'win32':
        import ctypes
        from ctypes import wintypes
        rect = wintypes.RECT()
        handle = ctypes.windll.user32.GetParent(widget.winfo_id())
        if not ctypes.windll.dwmapi.DwmGetWindowAttribute(handle, 9, ctypes.byref(rect), ctypes.sizeof(rect)):
            bbox = (rect.left, rect.top, rect.right, rect.bottom)
    ImageGrab.grab(bbox=bbox, all_screens=True).save(path)


def capture_all(app, directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    root = app.root
    width = min(1180, root.winfo_screenwidth() - 40)
    height = min(800, root.winfo_screenheight() - 80)
    root.geometry(f'{width}x{height}+20+20')
    # A neutral example path instead of the machine's real folder.
    app.output.set('C:\\Users\\Tekniva\\Downloads\\Tekniva')
    root.lift()
    root.attributes('-topmost', True)
    fill(app)
    scenes = [
        ('main-dark.png', 'dark', 'preset_video_1080_h264', 0, {}),
        ('main-light.png', 'light', 'preset_music_mp3', 0, {'organize': 'type'}),
        ('options-video-dark.png', 'dark', 'preset_video_720_h265', 1, {}),
        ('options-audio-dark.png', 'dark', 'preset_video_mute', 2, {}),
        ('options-subtitles-dark.png', 'dark', 'preset_mkv_archive', 3, {}),
    ]
    from profiles import preset_profile
    for name, theme, preset, tab, extra in scenes:
        app.theme = theme
        app.apply_theme()
        app.organize.set(extra.get('organize', 'flat'))
        app.apply_profile(preset_profile(preset))
        app.trim_start.set('0:30' if tab == 0 and theme == 'dark' else '')
        app.trim_end.set('3:00' if tab == 0 and theme == 'dark' else '')
        app.notebook.select(tab)
        grab(root, directory / name)
    app.theme = 'dark'
    app.apply_theme()
    for index, name in enumerate(('settings-dark.png', 'settings-network-dark.png', 'settings-storage-dark.png')):
        dialog = app.open_settings()
        dialog.attributes('-topmost', True)
        app.settings_tabs.select(index)
        grab(dialog, directory / name)
        app.settings_cancel_btn.invoke()
    root.destroy()
