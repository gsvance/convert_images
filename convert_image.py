'''Use PIL to convert a list of image files to another image format.

Last modified 22 Aug 2025
'''

import argparse
from pathlib import Path

from PIL import Image
from PIL import ImageOps
import pillow_heif  # Extension needed to handle HEIC files from iPhone camera


pillow_heif.register_heif_opener()


def get_args() -> argparse.Namespace:
    '''Parse the command line arguments to this script.'''
    parser = argparse.ArgumentParser(
        description='Utility script for converting between image formats',
        epilog='All outputs will be saved to files with the new extension',
    )
    parser.add_argument(
        'format',
        help='new file extension for converted files, e.g., jpg, png, ...',
    )
    parser.add_argument(
        'images',
        nargs='+',
        help='list of one or more image files to convert',
    )
    parser.add_argument(
        '-f',
        '--force',
        action='store_true',
        help='force overwrite of output file if file already exists',
    )
    return parser.parse_args()


def convert_image(
    file_name: str,
    new_format: str,
    force_overwrite: bool = False,
) -> None:
    '''Convert the given image to a new file format and save it.'''
    if not new_format.startswith('.'):
        new_format = '.' + new_format
    new_file_path = Path(file_name).with_suffix(new_format)
    if new_file_path.exists() and not force_overwrite:
        raise IOError(
            f'{new_file_path.name!r} already exists, use -f to overwrite'
        )
    with Image.open(file_name) as im:

        # Images from cell phone cameras often have an "EXIF orientation tag"
        # that instructs viewer programs to display the image differently than
        # the way the pixel data is actually stored. If the input file has one
        # of those, then apply it before re-saving. Otherwise our output image
        # might be unexpectedly rotated relative to the user's input image.
        # https://github.com/python-pillow/Pillow/issues/4703#issuecomment-645219973
        ImageOps.exif_transpose(im, in_place=True)

        im.save(new_file_path)


# Note: this block also runs if executed as a module with 'python -m'
if __name__ == '__main__':
    args = get_args()
    for image in args.images:
        try:
            convert_image(image, args.format, force_overwrite=args.force)
        except IOError as exception:
            print('Error:', exception)
        else:
            print(f'Converted {image} to {args.format} format')
