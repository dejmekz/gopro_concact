
#!/usr/bin/env python3

'''
GoPro-Concat-Automation  v 0.2
March 2019

Concat Steps:
    Make a list of all the files in a GoPro a directory.
    Loop through the list and group files based on name and creation.
    Get the mediainfo for these files.
    Create a .txt file(s) with the full paths of files used for sub to FFMPEG.
    FFMPEG concats the grouped MP4 into one file, and gives the option to
    downconvert.


    https://regex101.com/r/h10KdX/1
'''

from os import listdir
from os.path import isfile, join
import re
import subprocess
import get_mediainfo as media

from datetime import datetime
from pathlib import Path

QUALITY_BITRATES: dict[str, str] = {
    'LOW':  '5000k',
    'MID':  '10000k',
    'HIGH': '15000k',
}

_ffmpeg_bin: str = 'ffmpeg'

def set_ffmpeg_path(path: str) -> None:
    global _ffmpeg_bin
    _ffmpeg_bin = path

def get_grouped_files(source_path: str, debug: bool = False) -> dict[str, list[str]]:
    '''
    Create a list of all the MP4 files in the given Source Dir.
    File names must follow the specific pattern defined in the
    regex statement.
    '''

    all_gopro_files: list[str] = []
    grouped_gopro_files: dict[str, list[str]] = {}

    only_files = [f for f in listdir(source_path) if isfile(join(source_path, f))]

    if debug:
        print("FILE LIST: " + str(only_files))

    pat = re.compile(r"[A-Za-z]{2}\d{6}\.[mMpP]{2}4")

    for file_name in only_files:
        if pat.match(file_name):
            all_gopro_files.append(file_name)

    if debug:
        print("Valid gopro files: " + str(all_gopro_files))

    for file_name in all_gopro_files:
        file_number = file_name[4:8]
        grouped_gopro_files.setdefault(file_number, []).append(file_name)

    for key in grouped_gopro_files:
        grouped_gopro_files[key] = sorted(grouped_gopro_files[key])

    if debug:
        print("Grouped gopro files by part number: " + str(grouped_gopro_files))

    return grouped_gopro_files


def create_datetime(encoded_date: str) -> str:
    '''
    Create datetime string values based on the encoded_time value
    contained in the mediainfo for a MP4 file.
    Handles both "UTC 2024-01-15 12:30:45" and "2024-01-15 12:30:45" formats.
    '''

    date_str = encoded_date.strip().removeprefix('UTC ').removesuffix(' UTC')

    gp_datetime = datetime.fromisoformat(date_str)
    return gp_datetime.strftime("%Y%m%d%H%M%S")


def create_ffmpeg_txtfile(file_number: str, grouped_files: dict[str, list[str]], source_path: str, output_path: str, debug: bool = False) -> Path:

    '''
    create a txt file with paths to a set our MP4 source files.
    the text file is passed into the FFMEG statment as the input.
    file '/path/to/file1'
    file '/path/to/file2'
    file '/path/to/file3'
    '''
    output_text_file_path = Path(output_path) / (file_number + '.txt')

    if debug:
        print("OUTPUT TEXT FILE PATH: " + str(output_text_file_path))

    gprfile_list = grouped_files[file_number]

    with open(output_text_file_path, 'w') as output_text_file:
        for file in gprfile_list:
            file_stmnt = "file '" + str(Path(source_path) / file) + "'\n"
            output_text_file.write(file_stmnt)

    return output_text_file_path

def create_ffmpeg_txtfile_big(file_numbers: list[str], grouped_files: dict[str, list[str]], source_path: str, output_path: str, debug: bool = False) -> Path:

    '''
    create a txt file with paths to a set our MP4 source files.
    the text file is passed into the FFMEG statment as the input.
    file '/path/to/file1'
    file '/path/to/file2'
    file '/path/to/file3'
    '''
    output_text_file_path = Path(output_path) / 'all_in_one.txt'

    if debug:
        print("OUTPUT TEXT FILE PATH: " + str(output_text_file_path))

    with open(output_text_file_path, 'w') as output_text_file:
        for file_number in file_numbers:
            gprfile_list = grouped_files[file_number]
            for file in gprfile_list:
                file_stmnt = "file '" + str(Path(source_path) / file) + "'\n"
                output_text_file.write(file_stmnt)

    return output_text_file_path

def ffmpeg_concat_by_file_number(file_number: str, grouped_files: dict[str, list[str]], source_path: str, output_path: str, debug: bool = False) -> None:
    '''
    Use FFMPEG subprocess call to merge a set of MP4 files.
    '''

    gpr_txt_path = create_ffmpeg_txtfile(file_number, grouped_files, source_path, output_path, debug)

    firstfile = grouped_files[file_number][0]
    mediainfo = media.get_mediainfo(source_path, firstfile)

    if debug:
        print("MEDIA INFO: " + str(mediainfo))

    encoded_date: str | None = mediainfo.get('v_encoded_date')

    if encoded_date is not None:
        creation_time = 'creation_time=' + encoded_date
        gprkey_date = create_datetime(encoded_date)
        if debug:
            print("CREATION TIME: " + creation_time + " [ " + encoded_date + " ]")
        mp4_output = file_number + '_' + gprkey_date[:-6] + '.MP4'
        ffmpeg_cmd: list[str] = [
                      _ffmpeg_bin, '-safe', '0', '-f', 'concat', '-i',
                      str(gpr_txt_path), '-c', 'copy', '-metadata', creation_time,
                      mp4_output
                      ]
    else:
        mp4_output = file_number + '.MP4'
        ffmpeg_cmd = [
                      _ffmpeg_bin, '-safe', '0', '-f', 'concat', '-i',
                      str(gpr_txt_path), '-c', 'copy',
                      mp4_output
                      ]

    with open(Path(output_path) / (file_number + '_output.log'), 'a') as output_log:
        sp = subprocess.Popen(ffmpeg_cmd,
                              shell=False,
                              stderr=output_log,
                              stdout=output_log)
        _, _ = sp.communicate(input=b'N')

def ffmpeg_concat_as_one_file(file_numbers: list[str], grouped_files: dict[str, list[str]], source_path: str, output_path: str, debug: bool = False) -> None:
    '''
    Use FFMPEG subprocess call to merge a set of MP4 files.
    '''

    gpr_txt_path = create_ffmpeg_txtfile_big(file_numbers, grouped_files, source_path, output_path, debug)

    firstfile = grouped_files[file_numbers[0]][0]
    mediainfo = media.get_mediainfo(source_path, firstfile)

    if debug:
        print("MEDIA INFO: " + str(mediainfo))

    encoded_date: str | None = mediainfo.get('v_encoded_date')

    if encoded_date is not None:
        creation_time = 'creation_time=' + encoded_date
        gprkey_date = create_datetime(encoded_date)
        if debug:
            print("CREATION TIME: " + creation_time + " [ " + encoded_date + " ]")
        mp4_output = 'all_in_one_' + gprkey_date[:-6] + '.MP4'
        ffmpeg_cmd: list[str] = [
                      _ffmpeg_bin, '-safe', '0', '-f', 'concat', '-i',
                      str(gpr_txt_path), '-c', 'copy', '-metadata', creation_time,
                      mp4_output
                      ]
    else:
        mp4_output = 'all_in_one.MP4'
        ffmpeg_cmd = [
                      _ffmpeg_bin, '-safe', '0', '-f', 'concat', '-i',
                      str(gpr_txt_path), '-c', 'copy',
                      mp4_output
                      ]

    with open(Path(output_path) / 'all_in_one_output.log', 'a') as output_log:
        sp = subprocess.Popen(ffmpeg_cmd,
                              shell=False,
                              stderr=output_log,
                              stdout=output_log)
        _, _ = sp.communicate(input=b'N')

def ffmpeg_concat_and_downconvert_as_one_file(file_numbers: list[str], grouped_files: dict[str, list[str]], source_path: str, output_path: str, quality: str = 'MID', debug: bool = False) -> None:
    '''
    Concat all GoPro files and downconvert in a single ffmpeg pass.
    quality: 'LOW' (5 Mbps), 'MID' (10 Mbps), 'HIGH' (15 Mbps)
    '''

    gpr_txt_path = create_ffmpeg_txtfile_big(file_numbers, grouped_files, source_path, output_path, debug)

    firstfile = grouped_files[file_numbers[0]][0]
    mediainfo = media.get_mediainfo(source_path, firstfile)

    if debug:
        print("MEDIA INFO: " + str(mediainfo))

    bitrate = QUALITY_BITRATES[quality]
    bufsize  = str(int(bitrate[:-1]) * 2) + 'k'

    framerate: str = str(mediainfo.get('v_frame_rate', '25.000'))
    width:     str = str(mediainfo.get('v_width', ''))
    height:    str = str(mediainfo.get('v_height', ''))
    a_format:  str = str(mediainfo.get('a_format', '')).lower()
    video_siz       = width + 'x' + height

    encoded_date: str | None = mediainfo.get('v_encoded_date')
    if encoded_date is not None:
        creation_time = 'creation_time=' + encoded_date
        gprkey_date   = create_datetime(encoded_date)
        mp4_output    = f'all_in_one_{quality}_{gprkey_date[:-6]}.MP4'
    else:
        creation_time = None
        mp4_output    = f'all_in_one_{quality}.MP4'

    if debug:
        print(f"OUTPUT: {mp4_output} | BITRATE: {bitrate} | BUFSIZE: {bufsize}")

    metadata_args: list[str] = ['-metadata', creation_time] if creation_time is not None else []

    ffmpeg_cmd: list[str] = [
        _ffmpeg_bin, '-y', '-safe', '0', '-f', 'concat', '-i', str(gpr_txt_path),
        '-map', '0:0', '-map', '0:1',
        '-c:a', a_format, '-ab', '128k',
        '-strict', '-2', '-async', '1',
        '-c:v', 'libx264',
        '-b:v', bitrate, '-maxrate', bitrate, '-bufsize', bufsize,
        '-r', framerate, '-s', video_siz, '-aspect', '16:9',
        '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-level', '41',
        '-partitions', 'partb8x8+partp4x4+partp8x8+parti8x8',
        '-b-pyramid', '2', '-weightb', '1', '-8x8dct', '1', '-fast-pskip', '1',
        '-direct-pred', '1', '-coder', 'ac', '-trellis', '1',
        '-me_method', 'hex', '-flags', '+loop',
        '-sws_flags', 'fast_bilinear', '-sc_threshold', '40',
        '-keyint_min', '60', '-g', '600', '-qmin', '3', '-qmax', '51',
        *metadata_args,
        '-sn', mp4_output
    ]

    with open(Path(output_path) / 'all_in_one_output.log', 'a') as output_log:
        sp = subprocess.Popen(ffmpeg_cmd, shell=False,
                              stderr=output_log, stdout=output_log)
        _, _ = sp.communicate()


def ffmpeg_downconvert(gprkey: str, gopr_dict: dict[str, list[str]], source_path: str, output_path: str, quality: str = 'MID') -> None:
    '''
    Use a FFMPEG subprocess call to downconvert a merged MP4 file.
    quality: 'LOW' (5 Mbps), 'MID' (10 Mbps), 'HIGH' (15 Mbps)
    '''

    firstfile = gopr_dict[gprkey][0]
    mediainfo = media.get_mediainfo(source_path, firstfile)

    ffmpeg_concat_by_file_number(gprkey, gopr_dict, source_path, output_path)

    bitrate = QUALITY_BITRATES[quality]
    bufsize = str(int(bitrate[:-1]) * 2) + 'k'

    encoded_date: str | None = mediainfo.get('v_encoded_date')
    if encoded_date is not None:
        creation_time = 'creation_time=' + encoded_date
        mp4_source = gprkey + '_' + create_datetime(encoded_date)[:-6] + '.MP4'
    else:
        creation_time = None
        mp4_source = gprkey + '.MP4'

    framerate: str = str(mediainfo.get('v_frame_rate', ''))
    width: str = str(mediainfo.get('v_width', ''))
    height: str = str(mediainfo.get('v_height', ''))
    a_format: str = str(mediainfo.get('a_format', '')).lower()
    video_siz = width + 'x' + height

    mp4_output = str(Path(output_path) / (mp4_source[:-4] + f'_{quality}_downconvert.mp4'))

    print("MP4 SOURCE:" + mp4_source)
    print("MP4 OUTPUT:" + mp4_output)

    metadata_args: list[str] = ['-metadata', creation_time] if creation_time is not None else []

    ffmpeg_cmd: list[str] = [
          _ffmpeg_bin, '-y', '-i', mp4_source, '-map', '0:0',
          '-map', '0:1', '-c:a', a_format, '-ab', '128k',
          '-strict', '-2', '-async', '1', '-c:v', 'libx264',
          '-b:v', bitrate, '-maxrate', bitrate, '-bufsize', bufsize,
          '-r', framerate, '-s', video_siz, '-aspect',
          '16:9', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
          '-level', '41', '-partitions',
          'partb8x8+partp4x4+partp8x8+parti8x8', '-b-pyramid',
          '2', '-weightb', '1', '-8x8dct', '1', '-fast-pskip',
          '1', '-direct-pred', '1', '-coder', 'ac', '-trellis',
          '1', '-me_method', 'hex', '-flags', '+loop',
          '-sws_flags', 'fast_bilinear', '-sc_threshold', '40',
          '-keyint_min', '60', '-g', '600', '-qmin', '3', '-qmax',
          '51', *metadata_args, '-sn', mp4_output]

    with open(Path(output_path) / (gprkey + '_output.log'), 'a') as output_log:
        sp = subprocess.Popen(ffmpeg_cmd, shell=False,
                              stderr=output_log, stdout=output_log)
        _, _ = sp.communicate()
