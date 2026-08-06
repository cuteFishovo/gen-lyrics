# -*- coding: utf-8 -*-
"""
Auto Lyrics - AI 歌词提取工具
Faster-Whisper + Demucs | v2.0
"""

import os, sys, time, shutil

os.environ.setdefault('PYTHONIOENCODING', 'utf-8')
os.environ.setdefault('HF_ENDPOINT', 'https://hf-mirror.com')
import colorama; colorama.init()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
_LEGACY_MUSIC_DIR = os.path.join(BASE_DIR, '音乐文件')
_DEFAULT_MUSIC_DIR = os.path.join(BASE_DIR, 'music')
MUSIC_DIR = _LEGACY_MUSIC_DIR if os.path.isdir(_LEGACY_MUSIC_DIR) else _DEFAULT_MUSIC_DIR
MODEL_DIR = os.path.join(BASE_DIR, 'models')
SEPARATE_DIR = os.path.join(BASE_DIR, 'separated')
MUSIC_EXTS = {'.flac', '.mp3', '.wav', '.ogg', '.m4a', '.wma', '.ape', '.aac'}

MODELS = {
    'tiny':     'tiny',     'base':     'base',
    'small':    'small',    'medium':   'medium',
    'large-v3': 'large-v3',
}
WHISPER_LANGS = {'auto': 'auto', 'zh': 'zh', 'ja': 'ja', 'en': 'en', 'ko': 'ko'}
UI_LANGS = {'zh': '中文', 'en': 'English'}

# ---- i18n 翻译字典 ----
T_BASE = {
    'en': {
        'app_title': 'AI Lyrics Extractor',
        'app_subtitle': 'Faster-Whisper + Demucs',
        'status': 'Status', 'menu': 'Menu', 'settings': 'Settings', 'options': 'Options',
        'dir': 'Dir', 'songs': 'Songs', 'model': 'Model', 'separate': 'Vocal Split',
        'separate_available': 'demucs (ready)',
        'process': 'Batch Process', 'process_desc': 'select songs & extract lyrics',
        'settings_menu': 'Settings', 'settings_desc': 'model / encoding / vocal-split / lang',
        'quick': 'Quick Process', 'quick_desc': 'process one song',
        'open_dir': 'Open Music Dir',
        'quit': 'Quit',
        'choose': 'Choose',
        'encoding': 'Encoding', 'vad': 'VAD Filter', 'lang': 'Lang',
        'max_chars': 'Max chars/line',
        'on': 'ON', 'off': 'OFF',
        'back': 'Back', 'current': 'current',
        'gbk_tip': '(for Chinese MP4)', 'utf8_tip': '(universal)',
        'model_cached': '(cached)',
        'select_songs': 'Select Songs',
        'song_col': 'Song', 'artist_col': 'Artist', 'duration_col': 'Duration', 'status_col': 'Status',
        'status_lrc': 'LRC', 'status_txt': 'TXT', 'status_new': 'New',
        'all_songs': 'All', 'select_pick': 'Select', 'select_example': '(e.g. 1,3,5)',
        'back_q': 'Back',
        'numbers_prompt': 'Numbers (comma separated)',
        'invalid': 'Invalid input',
        'confirm_process': 'Process {n} song(s)?',
        'progress': 'Progress', 'song': 'Song',
        'cached_vocals': 'Using cached vocals',
        'separating': 'Separating vocals...',
        'wav_failed': 'WAV convert failed',
        'sep_done': 'Separation done',
        'sep_failed': 'Separation failed, using original',
        'sep_timeout': 'Separation timeout',
        'embedded_found': 'Found embedded lyrics ({n} chars)',
        'recognizing': 'Whisper recognizing...',
        'model_loaded': 'Model loaded, transcribing...',
        'splitting': 'Done, splitting lines...',
        'word_lines': '{w} words, {l} lines',
        'preview': 'Preview',
        'lines_total': '... {n} lines total',
        'saved': 'Saved',
        'lang_info': 'Lang',
        'words': 'Words',
        'lines': 'Lines',
        'failed': 'Failed',
        'continue_next': 'Continue next?',
        'result': 'Result',
        'done_summary': 'Done! {s}/{t} success.',
        'lyrics_saved': 'Lyrics files (.lrc / .txt) saved next to music files.',
        'gbk_warn': 'Tip: if MP4 shows garbled text, use GBK encoding.',
        'press_return': 'Press Enter to return',
        'bye': 'Bye!', 'cancelled': 'Cancelled',
        'no_music': 'No music files found in',
        'quick_process': 'Quick Process',
        'song_number': 'Song number',
        'opened': 'Opened directory',
        'cant_open': 'Cannot open directory',
        'verify_model_subtitle': 'Model name',
        'lang_code_prompt': 'Language code',
        'max_chars_prompt': 'Max chars per line',
        'ui_lang': 'UI Language',
        'sep_stderr': 'demucs stderr',
        'no_words': 'No words recognized',
        'no_words_tip': 'Tip: try a larger model (medium) or check song has vocals',
    },
    'zh': {
        'app_title': 'AI 歌词提取工具',
        'app_subtitle': 'Faster-Whisper + Demucs',
        'status': '状态', 'menu': '菜单', 'settings': '设置', 'options': '选项',
        'dir': '目录', 'songs': '歌曲', 'model': '模型', 'separate': '人声分离',
        'separate_available': 'demucs (可用)',
        'process': '批量处理', 'process_desc': '选择歌曲并自动提取歌词',
        'settings_menu': '设置', 'settings_desc': '模型 / 编码 / 人声分离 / 语言',
        'quick': '快速处理', 'quick_desc': '处理一首歌曲',
        'open_dir': '打开音乐目录',
        'quit': '退出',
        'choose': '请选择',
        'encoding': '编码', 'vad': 'VAD 过滤', 'lang': '识别语言',
        'max_chars': '每行最大字数',
        'on': '开', 'off': '关',
        'back': '返回', 'current': '当前',
        'gbk_tip': '(国产 MP4 推荐)', 'utf8_tip': '(通用)',
        'model_cached': '(已缓存)',
        'select_songs': '选择歌曲',
        'song_col': '歌曲', 'artist_col': '歌手', 'duration_col': '时长', 'status_col': '状态',
        'status_lrc': '已有LRC', 'status_txt': '已有TXT', 'status_new': '待处理',
        'all_songs': '全部', 'select_pick': '选择', 'select_example': '(如: 1,3,5)',
        'back_q': '返回',
        'numbers_prompt': '输入编号 (逗号分隔)',
        'invalid': '输入无效',
        'confirm_process': '确认处理 {n} 首歌曲？',
        'progress': '进度', 'song': '歌曲',
        'cached_vocals': '使用已缓存的人声文件',
        'separating': '人声分离中...',
        'wav_failed': 'WAV 转换失败',
        'sep_done': '人声分离完成',
        'sep_failed': '分离失败，使用原文件',
        'sep_timeout': '分离超时',
        'embedded_found': '发现内嵌歌词 ({n} 字)',
        'recognizing': 'Whisper 识别中...',
        'model_loaded': '模型已加载，正在识别...',
        'splitting': '识别完成，正在分词...',
        'word_lines': '{w} 词, {l} 行',
        'preview': '歌词预览',
        'lines_total': '... 共 {n} 行',
        'saved': '已生成',
        'lang_info': '语言',
        'words': '词数',
        'lines': '行数',
        'failed': '识别失败',
        'continue_next': '继续处理下一首？',
        'result': '结果',
        'done_summary': '完成! {s}/{t} 首处理成功。',
        'lyrics_saved': '歌词文件 (.lrc / .txt) 已生成在音乐文件旁，拷到 MP4 即可。',
        'gbk_warn': '提示: 如果 MP4 显示乱码，请用 GBK 编码重新生成。',
        'press_return': '按回车返回',
        'bye': '再见!', 'cancelled': '已取消',
        'no_music': '未找到音乐文件',
        'quick_process': '快速处理',
        'song_number': '歌曲编号',
        'opened': '已打开目录',
        'cant_open': '无法打开目录',
        'verify_model_subtitle': '模型名称',
        'lang_code_prompt': '语言代码',
        'max_chars_prompt': '每行最大字符数',
        'ui_lang': '界面语言',
        'sep_stderr': 'demucs 错误输出',
        'no_words': '未识别到任何歌词',
        'no_words_tip': '建议: 尝试下载 medium 模型，或检查歌曲是否有人声',
    }
}

# Model descriptions (not translated - technical)
MODEL_INFO = {
    'tiny':     ('tiny (最快)',    '~1GB',  '>>>'),
    'base':     ('base (基础)',    '~1GB',  '>>'),
    'small':    ('small (平衡)',   '~2GB',  '>>'),
    'medium':   ('medium (推荐)',  '~5GB',  '>'),
    'large-v3': ('large-v3 (最准)','~10GB', '~'),
}
WHISPER_LANG_NAMES = {'auto': '自动检测', 'zh': '中文', 'ja': '日本語', 'en': 'English', 'ko': '한국어'}

def _get_translations(ui_lang):
    """获取指定语言的翻译，缺失时回退英文"""
    return {k: T_BASE.get(ui_lang, T_BASE['en']).get(k, T_BASE['en'].get(k, k)) for k in T_BASE['en']}

# ---- Rich ----
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm, IntPrompt
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich import box

tw, _ = shutil.get_terminal_size((80, 24))
console = Console(width=min(tw, 100), force_terminal=True, legacy_windows=False,
                  highlight=False, color_system='standard')
SAFE_BOX = box.SQUARE

def _banner(tr):
    return f"""\
[bold cyan]  +-- {tr['app_title']} {'-' * (60 - len(tr['app_title']))}--+
  |   {tr['app_subtitle']}  |  v2.0{' ' * (58 - len(tr['app_subtitle']))}|
  +{'-' * 66}+[/bold cyan]"""

# ---- Core ----
def format_time(seconds: float) -> str:
    m, s = int(seconds // 60), int(seconds % 60)
    return f'[{m:02d}:{s:02d}.{int((seconds % 1) * 100):02d}]'

def scan_music(directory: str) -> list:
    files = []
    if not os.path.isdir(directory): return files
    for f in sorted(os.listdir(directory)):
        if os.path.splitext(f)[1].lower() in MUSIC_EXTS:
            files.append(os.path.join(directory, f))
    return files

def group_words_to_lines(words: list, max_chars: int = 12) -> list:
    if not words: return []
    lines, cur_words, cur_start, cur_chars = [], [], words[0]['start'], 0
    def is_cjk(ch):
        cp = ord(ch)
        return 0x4E00 <= cp <= 0x9FFF or 0x3040 <= cp <= 0x30FF or 0xAC00 <= cp <= 0xD7AF
    for w in words:
        should_break = False
        if cur_words:
            gap = w['start'] - cur_words[-1].get('end', cur_words[-1]['start'])
            if gap > 1.5: should_break = True
        ch_cnt = sum(1 for c in w['word'] if c != ' ')
        if cur_chars + ch_cnt > max_chars and cur_words: should_break = True
        if should_break:
            lines.append({'start': cur_start, 'text': ''.join(x['word'] for x in cur_words).strip()})
            cur_words, cur_start, cur_chars = [], w['start'], 0
        cur_words.append(w); cur_chars += ch_cnt
    if cur_words:
        lines.append({'start': cur_start, 'text': ''.join(x['word'] for x in cur_words).strip()})
    return lines

def try_embedded_lyrics(filepath):
    ext = os.path.splitext(filepath)[1].lower()
    try:
        if ext == '.flac':
            from mutagen.flac import FLAC
            for tag in ['LYRICS', 'UNSYNCEDLYRICS', 'lyrics', 'unsyncedlyrics']:
                if tag in (a := FLAC(filepath)): return str(a[tag][0])
        elif ext == '.mp3':
            from mutagen.id3 import ID3
            for key in ID3(filepath):
                if key.startswith('USLT'): return str(ID3(filepath)[key])
    except: pass
    return None

# ---- Screens ----
def main_menu(music_count: int, cfg: dict) -> str:
    tr = _get_translations(cfg['ui_lang'])
    console.clear()
    console.print(_banner(tr))
    console.print()

    tbl = Table(show_header=False, box=SAFE_BOX, padding=(0, 2))
    tbl.add_column(style="cyan"); tbl.add_column(style="white")
    tbl.add_row("", f"[bold]{tr['dir']}:[/bold] [dim]{MUSIC_DIR}[/dim]")
    tbl.add_row("", f"[bold]{tr['songs']}:[/bold] [cyan]{music_count}[/cyan]")
    tbl.add_row("", f"[bold]{tr['model']}:[/bold] {cfg['model']} {tr['model_cached']}")
    tbl.add_row("", f"[bold]{tr['separate']}:[/bold] {tr['separate_available']}")
    console.print(Panel(tbl, title=f"[bold]{tr['status']}[/bold]", border_style="blue", padding=(1, 2)))
    console.print()

    menu = Table(show_header=False, box=SAFE_BOX, padding=(0, 3))
    menu.add_column(style="bold cyan", width=6); menu.add_column(style="white")
    menu.add_row("1", f"[bold]{tr['process']}[/bold] - {tr['process_desc']}")
    menu.add_row("2", f"[bold]{tr['settings_menu']}[/bold] - {tr['settings_desc']}")
    menu.add_row("3", f"[bold]{tr['quick']}[/bold] - {tr['quick_desc']}")
    menu.add_row("4", f"[bold]{tr['open_dir']}[/bold]")
    menu.add_row("q", f"[dim]{tr['quit']}[/dim]")
    console.print(Panel(menu, title=f"[bold]{tr['menu']}[/bold]", border_style="green", padding=(1, 2)))
    return Prompt.ask(f"\n  [bold]{tr['choose']}[/bold]", choices=["1","2","3","4","q"], default="1")

def settings_screen(cfg: dict) -> dict:
    while True:
        tr = _get_translations(cfg['ui_lang'])
        console.clear(); console.print(_banner(tr)); console.print()

        status = Table(show_header=False, box=SAFE_BOX, padding=(0, 2))
        status.add_column(style="cyan"); status.add_column()
        status.add_row(f"{tr['model']}:", f"[bold]{cfg['model']}[/bold] - {MODEL_INFO[cfg['model']][0]}")
        status.add_row(f"{tr['encoding']}:", f"[bold]{cfg['encoding'].upper()}[/bold] " + (tr['gbk_tip'] if cfg['encoding']=='gbk' else tr['utf8_tip']))
        status.add_row(f"{tr['separate']}:", f"[bold green]{tr['on']}[/bold green]" if cfg['separate'] else f"[dim]{tr['off']}[/dim]")
        status.add_row(f"{tr['vad']}:", f"[bold green]{tr['on']}[/bold green]" if cfg['vad'] else f"[dim]{tr['off']}[/dim]")
        status.add_row(f"{tr['lang']}:", f"[bold]{WHISPER_LANG_NAMES[cfg['lang']]}[/bold]")
        status.add_row(f"{tr['max_chars']}:", f"[bold]{cfg['max_chars']}[/bold]")
        status.add_row(f"{tr['ui_lang']}:", f"[bold]{UI_LANGS[cfg['ui_lang']]}[/bold]")
        console.print(Panel(status, title=f"[bold]{tr['settings']}[/bold]", border_style="blue", padding=(1, 2)))

        menu = Table(show_header=False, box=SAFE_BOX, padding=(0, 3))
        menu.add_column(style="bold cyan", width=6); menu.add_column(style="white")
        menu.add_row("1", f"{tr['model']} ({cfg['model']})")
        menu.add_row("2", f"{tr['encoding']} ({cfg['encoding']})")
        menu.add_row("3", f"{tr['separate']}: {tr['on'] if cfg['separate'] else tr['off']}")
        menu.add_row("4", f"{tr['vad']}: {tr['on'] if cfg['vad'] else tr['off']}")
        menu.add_row("5", f"{tr['lang']}: {WHISPER_LANG_NAMES[cfg['lang']]}")
        menu.add_row("6", f"{tr['max_chars']}: {cfg['max_chars']}")
        menu.add_row("7", f"{tr['ui_lang']}: {UI_LANGS[cfg['ui_lang']]}")
        menu.add_row("b", f"[dim]{tr['back']}[/dim]")
        console.print(Panel(menu, title=f"[bold]{tr['options']}[/bold]", border_style="yellow", padding=(1, 2)))

        choice = Prompt.ask(f"\n  [bold]{tr['choose']}[/bold]", choices=["1","2","3","4","5","6","7","b"], default="b")
        if choice == 'b': break
        elif choice == '1':
            console.print()
            for k, v in MODEL_INFO.items():
                mark = f' [bold cyan]<-- {tr["current"]}[/bold cyan]' if k == cfg['model'] else ''
                console.print(f"  [bold]{k:10}[/bold] {v[0]:20} VRAM:{v[1]:6} {v[2]}{mark}")
            m = Prompt.ask(f"\n  {tr['verify_model_subtitle']}", choices=list(MODELS.keys()), default=cfg['model'])
            cfg['model'] = m
        elif choice == '2': cfg['encoding'] = 'gbk' if cfg['encoding'] == 'utf-8' else 'utf-8'
        elif choice == '3': cfg['separate'] = not cfg['separate']
        elif choice == '4': cfg['vad'] = not cfg['vad']
        elif choice == '5':
            console.print()
            for k, v in WHISPER_LANG_NAMES.items():
                console.print(f"  [bold]{k:6}[/bold] {v}" + (' [bold cyan]<--[/bold cyan]' if k == cfg['lang'] else ''))
            l = Prompt.ask(f"\n  {tr['lang_code_prompt']}", choices=list(WHISPER_LANGS.keys()), default=cfg['lang'])
            cfg['lang'] = l
        elif choice == '6': cfg['max_chars'] = IntPrompt.ask(f"  {tr['max_chars_prompt']}", default=cfg['max_chars'])
        elif choice == '7':
            console.print()
            for k, v in UI_LANGS.items():
                console.print(f"  [bold]{k}[/bold] - {v}" + (' [bold cyan]<--[/bold cyan]' if k == cfg['ui_lang'] else ''))
            cfg['ui_lang'] = 'en' if cfg['ui_lang'] == 'zh' else 'zh'
    return cfg

def song_select_screen(files: list, cfg: dict) -> list:
    tr = _get_translations(cfg['ui_lang'])
    console.clear(); console.print(_banner(tr)); console.print()
    table = Table(title=f"[bold]{tr['select_songs']}[/bold]", box=SAFE_BOX, border_style="blue")
    table.add_column("#", style="dim", width=4)
    table.add_column(tr['song_col'], style="white")
    table.add_column(tr['artist_col'], style="dim")
    table.add_column(tr['duration_col'], justify="right", style="cyan")
    table.add_column(tr['status_col'], justify="center")
    for i, f in enumerate(files, 1):
        fname = os.path.basename(f); base = os.path.splitext(f)[0]
        artist, duration = '', ''
        try:
            from mutagen.flac import FLAC
            a = FLAC(f); artist = str(a.get('artist', [''])[0])
            dur = a.info.length; duration = f'{int(dur//60)}:{int(dur%60):02d}'
        except: pass
        has_lrc = os.path.exists(base + '.lrc'); has_txt = os.path.exists(base + '.txt')
        if has_lrc: st = f'[green]{tr["status_lrc"]}[/green]'
        elif has_txt: st = f'[yellow]{tr["status_txt"]}[/yellow]'
        else: st = f'[dim]{tr["status_new"]}[/dim]'
        table.add_row(str(i), fname, artist, duration, st)
    console.print(table); console.print()
    console.print(f"  [A] {tr['all_songs']} ({len(files)})")
    console.print(f"  [S] {tr['select_pick']} {tr['select_example']}")
    console.print(f"  [Q] {tr['back_q']}")
    choice = Prompt.ask(f"\n  [bold]{tr['choose']}[/bold]", default="A").strip().upper()
    if choice in ('Q', 'B'): return []
    elif choice == 'A': return files
    elif choice == 'S':
        nums = Prompt.ask(f"  {tr['numbers_prompt']}")
        try:
            indices = [int(n.strip())-1 for n in nums.split(',')]
            return [files[i] for i in indices if 0 <= i < len(files)]
        except:
            console.print(f"[red]{tr['invalid']}[/red]"); return []

def process_songs(files: list, cfg: dict):
    tr = _get_translations(cfg['ui_lang'])
    total = len(files)
    if total == 0: return
    if not Confirm.ask(f"\n  [bold]{tr['confirm_process'].format(n=total)}[/bold]", default=True): return
    device = 'cuda' if not cfg.get('cpu', True) else 'cpu'
    success = 0

    for idx, filepath in enumerate(files, 1):
        fname = os.path.basename(filepath); base = os.path.splitext(filepath)[0]
        console.clear(); console.print(_banner(tr)); console.print()
        header = Table(show_header=False, box=SAFE_BOX, padding=(0, 2))
        header.add_column(style="cyan"); header.add_column()
        header.add_row(f"{tr['progress']}:", f"[bold]{idx}/{total}[/bold]")
        header.add_row(f"{tr['song']}:", f"[bold yellow]{fname}[/bold yellow]")
        header.add_row(f"{tr['model']}:", cfg['model'])
        header.add_row(f"{tr['separate']}:", tr['on'] if cfg['separate'] else tr['off'])
        header.add_row("", "")
        console.print(Panel(header, border_style="cyan"))

        embedded = try_embedded_lyrics(filepath)
        audio_file = filepath

        if cfg['separate'] and not embedded:
            song_name = os.path.splitext(fname)[0]
            expected = os.path.join(SEPARATE_DIR, 'htdemucs', song_name, 'vocals.wav')
            if os.path.exists(expected):
                console.print(f"  [green]{tr['cached_vocals']}[/green]")
                audio_file = expected
            else:
                with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"),
                              console=console, transient=False) as progress:
                    task = progress.add_task(f"[cyan]{tr['separating']}[/cyan]", total=None)
                    try:
                        import io, contextlib
                        from demucs.separate import main as demucs_separate
                        _old_tqdm = os.environ.get('TQDM_DISABLE', '')
                        os.environ['TQDM_DISABLE'] = '1'
                        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                            demucs_separate(['--two-stems=vocals', '-o', str(SEPARATE_DIR), str(filepath)])
                        os.environ['TQDM_DISABLE'] = _old_tqdm
                        if os.path.exists(expected):
                            console.print(f"  [green]{tr['sep_done']}[/green]"); audio_file = expected
                        else:
                            console.print(f"  [yellow]{tr['sep_failed']}[/yellow]")
                    except SystemExit as e:
                        os.environ['TQDM_DISABLE'] = _old_tqdm
                        if e.code == 0 and os.path.exists(expected):
                            console.print(f"  [green]{tr['sep_done']}[/green]"); audio_file = expected
                        else:
                            console.print(f"  [yellow]{tr['sep_failed']}[/yellow]")
                    except Exception as e:
                        os.environ['TQDM_DISABLE'] = _old_tqdm
                        console.print(f"  [yellow]{tr['sep_failed']}: {e}[/yellow]")
                    progress.update(task, completed=True)

        if embedded:
            console.print(f"  [cyan]{tr['embedded_found'].format(n=len(embedded))}[/cyan]")

        console.print()
        line_count = 0
        try:
            with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"),
                          BarColumn(), TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
                          console=console) as progress:
                task = progress.add_task(f"[cyan]{tr['recognizing']}[/cyan]", total=100)
                from faster_whisper import WhisperModel
                compute_type = 'float16' if device == 'cuda' else 'int8'
                model = WhisperModel(cfg['model'], device=device, compute_type=compute_type, download_root=MODEL_DIR)
                progress.update(task, advance=10, description=f"[cyan]{tr['model_loaded']}[/cyan]")
                vad_params = {'min_silence_duration_ms': 500, 'speech_pad_ms': 400} if cfg['vad'] else None
                segments_result, info = model.transcribe(
                    audio_file, language=None if cfg['lang'] == 'auto' else cfg['lang'],
                    vad_filter=cfg['vad'], vad_parameters=vad_params,
                    word_timestamps=True, beam_size=5, best_of=5)
                progress.update(task, advance=50, description=f"[cyan]{tr['splitting']}[/cyan]")
                all_words = []
                for seg in segments_result:
                    if seg.words:
                        all_words.extend({'word': w.word, 'start': w.start, 'end': w.end, 'probability': w.probability} for w in seg.words)
                lines = group_words_to_lines(all_words, max_chars=cfg['max_chars'])
                line_count = len(lines)
                progress.update(task, advance=40, description=f"[cyan]{tr['word_lines'].format(w=len(all_words), l=line_count)}[/cyan]")

            if not all_words:
                console.print(f"\n  [yellow]{tr['no_words']}[/yellow]")
                console.print(f"  [dim]{tr['no_words_tip']}[/dim]")
            else:
                title = os.path.splitext(fname)[0]; artist = ''
                try:
                    from mutagen.flac import FLAC
                    a = FLAC(filepath)
                    title = str(a.get('title', [title])[0]); artist = str(a.get('artist', [''])[0])
                except: pass

                lrc = [f'[ti:{title}]', f'[ar:{artist}]'] if title or artist else []
                lrc += [f'{format_time(l["start"])}{l["text"]}' for l in lines]
                lrc_path = base + '.lrc'; txt_path = base + '.txt'
                with open(lrc_path, 'w', encoding=cfg['encoding'], errors='replace') as f: f.write('\n'.join(lrc))
                with open(txt_path, 'w', encoding=cfg['encoding'], errors='replace') as f: f.write('\n'.join(l['text'] for l in lines))

                console.print()
                preview = Table(title=f"[bold]{tr['preview']} - {title}[/bold]", box=SAFE_BOX, border_style="green",
                                show_header=False, padding=(0, 1))
                preview.add_column(style="dim cyan", width=12); preview.add_column(style="white")
                for l in lines[:8]: preview.add_row(format_time(l['start']), l['text'])
                if len(lines) > 8: preview.add_row("", f"[dim]{tr['lines_total'].format(n=line_count)}[/dim]")
                console.print(preview)
                console.print(f"\n  [bold green]{tr['saved']}:[/bold green] {os.path.basename(lrc_path)}")
                console.print(f"  [bold green]{tr['saved']}:[/bold green] {os.path.basename(txt_path)}")
                console.print(f"  [dim]{tr['lang_info']}: {info.language} ({info.language_probability:.1%}) | "
                              f"{tr['words']}: {len(all_words)} | {tr['lines']}: {line_count}[/dim]")
                success += 1
        except Exception as e:
            console.print(f"\n  [red]{tr['failed']}: {e}[/red]")
        if idx < total:
            if not Confirm.ask(f"\n  [bold]{tr['continue_next']}[/bold]", default=True): break

    console.print()
    msg = tr['done_summary'].format(s=success, t=total)
    tip = tr['gbk_warn'] if cfg['encoding'] == 'utf-8' else ''
    tip_str = f"[dim]{tip}[/dim]" if tip else ''
    summary = Panel(f"[bold green]{msg}[/bold green]\n\n{tr['lyrics_saved']}\n{tip_str}",
                    title=f"[bold]{tr['result']}[/bold]", border_style="green", padding=(1, 2))
    console.print(summary)
    Prompt.ask(f"\n  [dim]{tr['press_return']}[/dim]", default="")

def open_music_dir(cfg: dict):
    tr = _get_translations(cfg['ui_lang'])
    try: os.startfile(MUSIC_DIR); console.print(f"  [green]{tr['opened']}: {MUSIC_DIR}[/green]")
    except: console.print(f"  [red]{tr['cant_open']}[/red]")

# ---- Main ----
def main():
    config = {'model': 'small', 'encoding': 'utf-8', 'separate': True,
              'vad': True, 'lang': 'auto', 'max_chars': 12, 'cpu': True,
              'ui_lang': 'zh'}
    while True:
        tr = _get_translations(config['ui_lang'])
        files = scan_music(MUSIC_DIR); music_count = len(files)
        choice = main_menu(music_count, config)
        if choice == 'q': console.print(f"\n  [dim]{tr['bye']}[/dim]\n"); break
        elif choice == '1':
            selected = song_select_screen(files, config)
            if selected: process_songs(selected, config)
        elif choice == '2': config = settings_screen(config)
        elif choice == '3':
            if music_count == 0:
                console.print(f"\n  [red]{tr['no_music']}: {MUSIC_DIR}[/red]")
                Prompt.ask(f"\n  [dim]{tr['press_return']}[/dim]", default=""); continue
            console.clear(); console.print(_banner(tr)); console.print()
            quick = Table(box=SAFE_BOX, show_header=False, padding=(0, 2))
            quick.add_column(style="dim", width=4); quick.add_column()
            for i, f in enumerate(files[:20], 1): quick.add_row(f"[{i}]", os.path.basename(f))
            console.print(Panel(quick, title=f"[bold]{tr['quick_process']}[/bold]", border_style="cyan"))
            num = IntPrompt.ask(f"\n  {tr['song_number']}", default=1)
            if 1 <= num <= len(files): process_songs([files[num-1]], config)
            else: console.print(f"  [red]{tr['invalid']}[/red]"); Prompt.ask(f"\n  [dim]{tr['press_return']}[/dim]", default="")
        elif choice == '4': open_music_dir(config); Prompt.ask(f"\n  [dim]{tr['press_return']}[/dim]", default="")

if __name__ == '__main__':
    try: main()
    except KeyboardInterrupt:
        console.print(f"\n\n  [dim]{T_BASE['zh']['cancelled']}[/dim]\n")
