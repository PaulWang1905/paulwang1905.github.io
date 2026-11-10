'''
The photography page's photos: what build.py hands its template.

oxie (0.5.0) reads source/photo/photos.md into albums of photos with an
alt text, a path and one line of description. This site's page needs a
little more, so this module reads photos.md itself and adds:

  - location: from an optional "Location:" line under a photo;
  - description: every line of it (oxie keeps only the last);
  - width, height, ratio: so photos are laid out before they load;
  - taken: when the photo was taken, from the camera's file name (the
    photos carry no EXIF);
  - tone: a colour drawn from the photo, for the viewer's glow;
  - thumb: the thumbnail oxie generates, on every photo.

build.py loads this file by its path rather than importing it: it drops
its own folder from the import path, so that `import oxie` finds the
installed package and not the vendored backup in ./oxie. For the same
reason, load this module only after that, as build.py does; imported
first, the `from oxie...` below would pick up the backup.
'''
import colorsys
import re
from pathlib import Path

from PIL import Image
from oxie.photos import resolve_photo_src

# Phone cameras name photos after when they were taken: IMG_20191111_092615
PHOTO_NAME_TIME = re.compile(r'(?:IMG|PXL)_(\d{4})(\d{2})(\d{2})_(\d{2})(\d{2})')
PHOTO_LINE = re.compile(r'!\[([^\]]*)\]\(([^)]+)\)')


def parse_photos(path: Path, source_root: Path) -> list:
    '''
    Read photos.md into albums of photos, as oxie's parse_photos_md does,
    plus an optional "Location:" line under a photo:

        ## Album name

        ![Alt text](../image/photo/file.jpg)
        Location: Place, City, Country
        A description.

    A blank line ends a photo. Description lines are joined (oxie keeps
    only the last).
    '''
    albums, album, photo = [], None, None
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        line = line.strip()
        image = PHOTO_LINE.match(line)
        if line.startswith('## '):
            album = {'name': line[3:].strip(), 'photos': []}
            albums.append(album)
            photo = None
        elif image:
            if album is None:
                album = {'name': None, 'photos': []}
                albums.append(album)
            photo = {'alt': image[1], 'src': resolve_photo_src(image[2], str(path), source_root),
                     'description': '', 'location': None}
            album['photos'].append(photo)
        elif not line:
            photo = None
        elif photo is not None and not line.startswith('#'):
            if line.lower().startswith('location:'):
                photo['location'] = line.split(':', 1)[1].strip() or None
            else:
                photo['description'] = f"{photo['description']} {line}".strip()
    return [a for a in albums if a['photos'] or a['name']]


def photo_facts(path: Path) -> dict:
    '''
    What the photography page needs about one photo: its size and shape
    (so photos are laid out before the images load), when it was taken
    (read from the camera's file name, as the photos carry no EXIF), and
    a colour drawn from it for the viewer's glow: its average, made more
    vivid and kept light enough to glow on the dark viewer.
    '''
    with Image.open(path) as im:
        width, height = im.size
        im.draft('RGB', (64, 64))   # decode at a fraction of the size
        rgb = im.convert('RGB').resize((1, 1), Image.Resampling.BOX).getpixel((0, 0))
    h, s, v = colorsys.rgb_to_hsv(*(c / 255 for c in rgb))
    tone = colorsys.hsv_to_rgb(h, min(1.0, s * 1.6 + 0.15), max(v, 0.7))
    m = PHOTO_NAME_TIME.search(Path(path).name)
    return {
        'width': width,
        'height': height,
        'ratio': round(width / height, 4),
        'taken': f"{m[1]}-{m[2]}-{m[3]}T{m[4]}:{m[5]}" if m else None,
        'tone': '#' + ''.join(f'{round(c * 255):02x}' for c in tone),
    }


def load_photos(photos_md: Path, source_dir: Path) -> tuple:
    '''
    Everything the photography template gets: (albums, all_photos).
    albums is parse_photos() with photo_facts() and the thumbnail added to
    every photo; all_photos is the same photos in one list, album by album,
    each also naming its album.
    '''
    albums = parse_photos(photos_md, source_dir)
    all_photos = []
    for album in albums:
        for photo in album['photos']:
            photo.update(photo_facts(Path(source_dir) / photo['src']))
            filename = photo['src'].split('/')[-1]
            photo['thumb'] = photo['src'].replace(filename, f'thumb/{filename}')
            all_photos.append({'album': album['name'], **photo})
    return albums, all_photos
