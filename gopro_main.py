#!/usr/bin/env python3

'''
GoPro-Concat-Automation  v 0.5
January 2025
created by: steven cucolo stevenc.github@gmail.com
updated by: Zdeněk Dejmek

GoPro records MP4 files that are segmented based on a 4Gb file size limit.
This script will go through a large batch of segmented GoPro files and
merge them based on their GoPro file number and creation dates.
An option to downconvert the merged file is also provided. The file merge
and downconvert is performed by FFMPEG.
'''

PROG_VERSION = "0.5"

from argparse import ArgumentParser
import gopro_concat as gp
from os import chdir
from pathlib import Path
import sys

def ParseInputArguments() -> tuple[str, str, bool, bool, bool, str, str | None]:
    parser = ArgumentParser(description="GoPro concat automation", epilog="Merge chaptered GoPro MP4 files into one")
    parser.add_argument('-s', '--source',      action='store',       help='source input path',                          default=None,  type=str)
    parser.add_argument('-o', '--output',      action='store',       help='output path',                                default=None,  type=str)
    parser.add_argument('-a', '--all',         action='store_true',  help='concat all files into one file')
    parser.add_argument('-c', '--downconvert', action='store_true',  help='re-encode output to reduce file size')
    parser.add_argument('-q', '--quality',     action='store',       help='downconvert quality: LOW (5 Mbps), MID (10 Mbps), HIGH (15 Mbps)',
                        choices=['LOW', 'MID', 'HIGH'],              default='MID')
    parser.add_argument('-v', '--version',     action='version',     help='print version information and exit',         version="%(prog)s " + PROG_VERSION)
    parser.add_argument('-d', '--debug',       action='store_true',  help='print debug information')
    parser.add_argument('--ffmpeg',            action='store',       help='path to ffmpeg executable (default: ffmpeg from PATH)', default=None, type=str)

    parsed_args = parser.parse_args()

    source: str | None = parsed_args.source
    output: str | None = parsed_args.output

    if source is None or output is None:
        parser.print_help()
        sys.exit("Missing source path or output path")

    return source, output, parsed_args.all, parsed_args.debug, parsed_args.downconvert, parsed_args.quality, parsed_args.ffmpeg

def gopro_main(source_path: str, output_path: str, all_in_one: bool, debug: bool = False, downconvert: bool = False, quality: str = 'MID') -> None:
    '''
    Get the user input and pass it into the concat and/or downconvert
    functions.
    '''

    print(f"\n\
    ================================================================\n \
                GoPro Automation Script, version 0.5 \n \
    This script will take a collection of chaptered GoPro video files \n \
    and stitch them together with the option to also downconvert them \n \
    to a 10Mbit file. \n \
    ================================================================\n"
    )

    downconvert_str = f'Yes ({quality})' if downconvert else 'No'

    print(f"\
    ================================================================\n \
        Starting the GoPro concat with these values : \n \
            Source Path: {str(source_path)} \n \
            Output Path: {str(output_path)} \n \
             All in one: {str(all_in_one)} \n \
      DownConvert (Y/N): {downconvert_str} \n \
    ===========================================================\n ")

    # Absolute paths: the work below runs with output_path as the current
    # directory, where a relative source path would point somewhere else.
    source_path = str(Path(source_path).resolve())
    output_path = str(Path(output_path).resolve())

    grouped_gopro_files = gp.get_grouped_files(source_path, debug)
    file_numer_list = sorted(list(grouped_gopro_files.keys()))

    if not file_numer_list:
        sys.exit(f"No valid GoPro MP4 files found in: {source_path}")

    chdir(output_path)

    print('Processing concat now...')

    ok = True
    if all_in_one:
        if downconvert:
            ok = gp.ffmpeg_concat_and_downconvert_as_one_file(file_numer_list, grouped_gopro_files, source_path, output_path, quality, debug)
        else:
            ok = gp.ffmpeg_concat_as_one_file(file_numer_list, grouped_gopro_files, source_path, output_path, debug)
    else:
        for file_number in file_numer_list:
            if downconvert:
                ok = gp.ffmpeg_downconvert(file_number, grouped_gopro_files, source_path, output_path, quality) and ok
            else:
                ok = gp.ffmpeg_concat_by_file_number(file_number, grouped_gopro_files, source_path, output_path, debug) and ok

    if not ok:
        sys.exit('FFMPEG process finished with errors.')
    print('FFMPEG process complete.')

if __name__ == '__main__':
    source, output, all_in_one, debug, downconvert, quality, ffmpeg_path = ParseInputArguments()
    if ffmpeg_path is not None:
        gp.set_ffmpeg_path(ffmpeg_path)
    gopro_main(source, output, all_in_one, debug, downconvert, quality)
