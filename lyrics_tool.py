# -*- coding: utf-8 -*-
"""
音乐歌词文件生成工具
- 读取音乐文件内嵌歌词（FLAC/MP3 等）
- 手动输入歌词
- 生成 LRC（同步歌词）/ TXT 文件
"""

import os
import sys
import json
import time
import re
import subprocess

# ---------- 配置 ----------
MUSIC_EXTS = {'.flac', '.mp3', '.wav', '.ogg', '.m4a', '.wma', '.ape', '.aac'}
ENCODING_CHOICES = [
    ('utf-8', 'UTF-8 (通用，电脑/新设备推荐)'),
    ('gbk',   'GBK (国产MP4/老设备推荐)'),
]
TIMESTAMP_MODES = [
    ('simple', '简单模式 - 自动均匀分配时间戳（不精准但能滚动）'),
    ('tap',    '精准模式 - 边听边按回车记录时间戳'),
    ('text',   '纯文本 - 生成 TXT 文件，无时间戳'),
]

# ---------- 工具函数 ----------
def scan_music(directory):
    """扫描目录下的音乐文件"""
    files = []
    for f in sorted(os.listdir(directory)):
        ext = os.path.splitext(f)[1].lower()
        if ext in MUSIC_EXTS:
            files.append(os.path.join(directory, f))
    return files

def read_metadata(filepath):
    """读取音乐文件元数据，返回 {title, artist, lyrics, ...}"""
    ext = os.path.splitext(filepath)[1].lower()
    info = {'filepath': filepath, 'filename': os.path.basename(filepath),
            'title': '', 'artist': '', 'lyrics': ''}
    try:
        if ext == '.flac':
            from mutagen.flac import FLAC
            a = FLAC(filepath)
            info['title'] = str(a.get('title', [''])[0])
            info['artist'] = str(a.get('artist', [''])[0])
            # FLAC 内嵌歌词常见字段
            for tag in ['LYRICS', 'UNSYNCEDLYRICS', 'lyrics', 'unsyncedlyrics']:
                if tag in a:
                    info['lyrics'] = str(a[tag][0])
                    break
        elif ext == '.mp3':
            from mutagen.mp3 import MP3
            a = MP3(filepath)
            # ID3 tags
            for tag in ['TIT2', 'TPE1']:
                pass
            # USLT 是 ID3 歌词帧
            from mutagen.id3 import ID3
            try:
                id3 = ID3(filepath)
                info['title'] = str(id3.get('TIT2', ''))
                info['artist'] = str(id3.get('TPE1', ''))
                for key in id3:
                    if key.startswith('USLT'):
                        info['lyrics'] = str(id3[key])
                        break
            except:
                pass
    except ImportError:
        pass
    except Exception as e:
        print(f'  [警告] 读取元数据失败: {e}')

    # 回退：用文件名作为标题
    if not info['title']:
        info['title'] = os.path.splitext(info['filename'])[0]
    return info

def input_multiline(prompt='请输入歌词（输入空行结束）:'):
    """交互式多行输入"""
    print(prompt)
    lines = []
    while True:
        line = input()
        if line == '' and lines:
            break
        if line.strip():
            lines.append(line.strip())
    return '\n'.join(lines)

def confirm(prompt, default=True):
    """确认操作"""
    yn = 'Y/n' if default else 'y/N'
    r = input(f'{prompt} [{yn}]: ').strip().lower()
    if not r:
        return default
    return r in ('y', 'yes', '是')

def choose(options, prompt='请选择:', allow_quit=True):
    """通用菜单选择"""
    for i, (_, desc) in enumerate(options, 1):
        print(f'  [{i}] {desc}')
    if allow_quit:
        print(f'  [0] 返回/退出')
    while True:
        try:
            choice = input(prompt + ' ').strip()
            if choice == '0' and allow_quit:
                return None
            idx = int(choice) - 1
            if 0 <= idx < len(options):
                return options[idx][0]
        except:
            pass
        print(f'  请输入 1-{len(options)}')

def generate_simple_lrc(lyrics_text, duration_sec=180):
    """简单模式：均匀分配时间戳"""
    lines = [l.strip() for l in lyrics_text.strip().split('\n') if l.strip()]
    if not lines:
        return ''
    interval = max(3, duration_sec / max(len(lines), 1))
    lrc_lines = []
    for i, line in enumerate(lines):
        total_sec = i * interval
        m = int(total_sec // 60)
        s = int(total_sec % 60)
        ms = int((total_sec % 1) * 100)
        lrc_lines.append(f'[{m:02d}:{s:02d}.{ms:02d}]{line}')
    return '\n'.join(lrc_lines)

def generate_tap_lrc(lyrics_text):
    """精准模式：用户边听边按回车记录时间戳"""
    lines = [l.strip() for l in lyrics_text.strip().split('\n') if l.strip()]
    if not lines:
        return ''
    print('\n' + '='*50)
    print(' 精准录制模式')
    print(' 1. 播放歌曲')
    print(' 2. 每当唱到下一句歌词时，按回车键')
    print(' 3. 全部录完后按 Ctrl+C 或等待结束')
    print('='*50)
    input('\n按回车开始计时...')

    timestamps = []
    start = time.time()
    print(f'\n开始录制！共 {len(lines)} 句歌词。')
    for i, line in enumerate(lines, 1):
        print(f'  [{i}/{len(lines)}] {line}')
        input()
        elapsed = time.time() - start
        timestamps.append(elapsed)
        m = int(elapsed // 60)
        s = int(elapsed % 60)
        ms = int((elapsed % 1) * 100)
        print(f'    -> 记录时间: {m:02d}:{s:02d}.{ms:02d}')

    print(f'\n录制完成！共 {len(timestamps)} 个时间点。')
    lrc_lines = []
    for ts, line in zip(timestamps, lines):
        m = int(ts // 60)
        s = int(ts % 60)
        ms = int((ts % 1) * 100)
        lrc_lines.append(f'[{m:02d}:{s:02d}.{ms:02d}]{line}')
    return '\n'.join(lrc_lines)

def save_file(content, filepath, encoding='utf-8'):
    """保存文件"""
    with open(filepath, 'w', encoding=encoding, errors='replace') as f:
        f.write(content)

def open_file(filepath):
    """用默认程序打开文件"""
    try:
        os.startfile(filepath)
        print(f'  已打开: {filepath}')
    except:
        pass

# ---------- 主流程 ----------
def process_single_file(info):
    """处理单个音乐文件"""
    print(f'\n{"="*60}')
    print(f' 歌曲: {info["title"]}')
    if info['artist']:
        print(f' 歌手: {info["artist"]}')
    print(f' 文件: {info["filename"]}')
    print(f'{"="*60}')

    # 检查内嵌歌词
    if info['lyrics']:
        print('\n [发现内嵌歌词！]')
        preview = info['lyrics'][:500]
        print(f' {preview}')
        if len(info['lyrics']) > 500:
            print(f' ...（共 {len(info["lyrics"])} 字）')
        lyrics = info['lyrics']
    else:
        print('\n [未找到内嵌歌词]')
        print(' 请选择歌词来源:')
        print('   [1] 手动输入歌词')
        print('   [2] 跳过这首歌')
        choice = input(' 请选择: ').strip()
        if choice == '2':
            print('  已跳过。')
            return None
        lyrics = input_multiline()
        if not lyrics.strip():
            print('  未输入歌词，已跳过。')
            return None

    # 选择格式
    print(f'\n 歌词内容 ({len(lyrics)} 字):')
    print('-' * 40)
    for line in lyrics.strip().split('\n')[:10]:
        print(f'  {line}')
    if len(lyrics.strip().split('\n')) > 10:
        print(f'  ...（共 {len(lyrics.strip().split(chr(10)))} 行）')
    print('-' * 40)

    print('\n 请选择输出格式:')
    print('   [1] LRC + TXT（推荐）')
    print('   [2] 仅 LRC')
    print('   [3] 仅 TXT')
    fmt = input(' 请选择 [1]: ').strip() or '1'

    do_lrc = fmt in ('1', '2')
    do_txt = fmt in ('1', '3')

    lrc_content = None
    if do_lrc:
        print('\n 请选择 LRC 时间戳模式:')
        mode = choose(TIMESTAMP_MODES, '请选择:', allow_quit=False)
        if mode is None:
            return None

        # 获取歌曲时长（简单估算）
        try:
            from mutagen.flac import FLAC
            a = FLAC(info['filepath'])
            duration = a.info.length
        except:
            duration = 180  # 默认 3 分钟

        if mode == 'simple':
            lrc_content = generate_simple_lrc(lyrics, duration)
            print(f'\n  已生成 LRC（简单模式，歌曲约 {int(duration)} 秒）')
        elif mode == 'tap':
            try:
                lrc_content = generate_tap_lrc(lyrics)
            except KeyboardInterrupt:
                print('\n  录制已取消。')
                return None
        else:  # text
            do_lrc = False
            do_txt = True

    # 选择编码
    print('\n 请选择文件编码:')
    encoding = choose(ENCODING_CHOICES, '请选择:')
    if encoding is None:
        encoding = 'utf-8'

    # 生成文件
    base = os.path.splitext(info['filepath'])[0]
    results = []

    if do_lrc and lrc_content:
        lrc_path = base + '.lrc'
        save_file(lrc_content, lrc_path, encoding)
        results.append(lrc_path)

    if do_txt:
        txt_path = base + '.txt'
        save_file(lyrics.strip(), txt_path, encoding)
        results.append(txt_path)

    if results:
        print(f'\n  已生成:')
        for p in results:
            print(f'    -> {os.path.basename(p)}')
        if confirm('\n  要打开文件查看吗？'):
            for p in results:
                open_file(p)
        print(f'\n  提示: 如果 MP4 播放器中显示乱码，请用 GBK 编码重新生成。')

    return results

def main():
    print('='*60)
    print('  音乐歌词文件生成工具 v1.0')
    print('  支持: FLAC / MP3 / WAV / OGG / M4A / WMA / APE / AAC')
    print('='*60)

    dir_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '音乐文件')
    if not os.path.isdir(dir_path):
        dir_path = input('请输入音乐文件目录路径: ').strip().strip('"')
        if not os.path.isdir(dir_path):
            print(f'错误: 目录不存在 - {dir_path}')
            return

    files = scan_music(dir_path)
    if not files:
        print(f'在 {dir_path} 中未找到音乐文件。')
        return

    print(f'\n在 {dir_path} 中找到 {len(files)} 首歌曲:\n')
    for i, f in enumerate(files, 1):
        print(f'  [{i}] {os.path.basename(f)}')

    print('\n请选择操作:')
    print('  [1] 处理全部歌曲')
    print('  [2] 选择特定歌曲')
    print('  [3] 退出')
    choice = input('请选择 [1]: ').strip() or '1'

    if choice == '3':
        return
    elif choice == '2':
        nums = input('请输入歌曲编号（用逗号分隔，如 1,3）: ').strip()
        try:
            indices = [int(n.strip()) - 1 for n in nums.split(',')]
            files = [files[i] for i in indices if 0 <= i < len(files)]
        except:
            print('输入无效。')
            return

    if not files:
        print('没有要处理的歌曲。')
        return

    count = 0
    for f in files:
        info = read_metadata(f)
        result = process_single_file(info)
        if result:
            count += 1

    print(f'\n{"="*60}')
    print(f'  处理完成! 共生成 {count} 首歌词文件。')
    print(f'{"="*60}')

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\n\n已取消。')
