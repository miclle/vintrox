"""Keep lossless full-resolution silhouettes for the baseline and all fixed-camera trials."""
import argparse
from collections.abc import Iterator
from contextlib import nullcontext
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np
from PIL import Image, ImageDraw

from compare_drone_reference import extract_video_frames, reference_mask
from verify_drone_current_delivery import MASKS, SUPPORTS, TRIALS, digest, read, require


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / 'cad/comparison'
CAMERAS = PACKAGE / 'dense-video-audit/cameras.json'
VIDEO = ROOT / 'references/alexander-shevchuk-drone/video-cam.mp4'
ARCHIVE = PACKAGE / 'orbit-masks.zip'
MODELS = ('baseline', *TRIALS)
SIZE = (940, 800)


def bitmap(mask: np.ndarray) -> bytes:
    """Encode a Netpbm P4 image. Black is foreground. Rows are padded to whole bytes."""
    require(mask.shape == SIZE[::-1] and mask.dtype == np.bool_, 'Unexpected mask shape')
    return b'P4\n940 800\n' + np.packbits(mask, axis=1).tobytes()


def reference_frames() -> Iterator[tuple[str, bytes]]:
    cameras = read(CAMERAS)
    require(cameras['reference_video_sha256'] == digest(VIDEO), 'Reference clip changed')
    with TemporaryDirectory() as scratch:
        paths = extract_video_frames(VIDEO, cameras['views'], Path(scratch))
        require(list(paths) == list(range(0, 300, 5)), 'Incomplete reference')
        for frame, path in paths.items():
            with Image.open(path) as image:
                yield f'reference/{frame:03}.pbm', bitmap(reference_mask(np.asarray(image.convert('RGB'))))


def cad_frames(name: str, review: Path) -> Iterator[tuple[str, bytes]]:
    """Use the original alpha channel, never a scaled board or shaded RGB image."""
    folder = review / 'dense-renders'
    manifest = folder / 'render-manifest.json'
    meta = read(manifest)
    report = read(review / 'dense-comparison/comparison-report.json')
    cameras = read(CAMERAS)
    require(report['render_manifest_sha256'] == digest(manifest)
            and meta['fcstd_sha256'] == report['fcstd_sha256']
            and report['reference_video_sha256'] == cameras['reference_video_sha256']
            and meta['camera_config_sha256'] == report['camera_config_sha256'] == digest(CAMERAS)
            and meta['excluded_added_support_prefixes'] == report['excluded_from_cad'] == SUPPORTS
            and meta['compute_device'] == 'CPU' and not meta['mesh_validation_repairs']
            and meta.get('surface_pass', 'original') == 'original'
            and report['reference_mask_threshold_rgb'] == 10, f'Invalid review for {name}')
    for pose, item, row in zip(cameras['views'], meta['images'], report['views'], strict=True):
        frame = pose['source_frame']
        path = folder / item['path']
        require(item['view'] == row['view'] == pose['name'] and row['source_frame'] == frame
                and item['path'] == pose['name'] + '.png' and item['sha256'] == digest(path),
                f'Render changed at {name} frame {frame}')
        with Image.open(path) as image:
            require(image.mode == 'RGBA', f'Missing CAD alpha: {path.name}')
            mask = np.asarray(image.getchannel('A')) > 127
        require(int(mask.sum()) == row['cad_foreground_px'], 'CAD foreground changed')
        yield f'{name}/{frame:03}.pbm', bitmap(mask)


def pack(reviews: Path, output: Path, previous: Path | None = None) -> None:
    """Bind original runs. When extending a ZIP, recheck its references and all trial IoUs."""
    sources = dict(camera_sha256=digest(CAMERAS), video_sha256=digest(VIDEO), models={})
    with (ZipFile(previous) if previous else nullcontext()) as prior, ZipFile(output, 'x') as archive:
        old = {}
        if prior:
            index = json.loads(prior.read('sources.json'))
            old = index['models']
            require(list(old) == list(MODELS[:len(old)])
                    and index['camera_sha256'] == sources['camera_sha256']
                    and index['video_sha256'] == sources['video_sha256']
                    and len(prior.infolist()) == 1 + 60*(1+len(old)), 'Unexpected previous mask archive')
        reference = {}
        for path, payload in reference_frames():
            if prior:
                require(prior.read(path) == payload, 'Archive reference differs: '+path)
            reference[Path(path).name] = int.from_bytes(payload.split(b'\n', 2)[2])
            archive.writestr(ZipInfo(path), payload, ZIP_DEFLATED, 9)
        for name in MODELS:
            if name == 'baseline':
                audit = read(PACKAGE / 'baseline/orbit-diagnostics.json')
                model = audit['fcstd_sha256']
                scores = [(r['frame'], r['iou']) for r in audit['orbit']]
            else:
                audit = read(PACKAGE / 'iterations' / name / 'audit.json')
                model = audit['build']['fcstd_sha256']
                scores = audit['orbit']
            if name in old:
                src = old[name]
                frames = ((p, prior.read(p)) for p in (f'{name}/{i:03}.pbm' for i in range(0, 300, 5)))
            else:
                folder = reviews / name
                manifest = folder / 'dense-renders/render-manifest.json'
                src = dict(fcstd_sha256=read(manifest)['fcstd_sha256'], mesh_sha256=digest(folder/'meshes.json'),
                           render_manifest_sha256=digest(manifest))
                frames = cad_frames(name, folder)
            require(src['fcstd_sha256'] == model and src['mesh_sha256'] == audit['mesh_sha256'],
                    f'Expected the original archived run for {name}')
            sources['models'][name] = src
            for (path, payload), (frame, score) in zip(frames, scores, strict=True):
                header = b'P4\n940 800\n'
                require(path == f'{name}/{frame:03}.pbm' and payload.startswith(header)
                        and len(payload) == len(header)+118*800, 'Invalid mask: '+path)
                ref = reference[Path(path).name]
                cad = int.from_bytes(payload[len(header):])
                require((ref & cad).bit_count()/(ref | cad).bit_count() == score, 'Changed IoU: '+path)
                archive.writestr(ZipInfo(path), payload, ZIP_DEFLATED, 9)
        archive.writestr(ZipInfo('sources.json'), json.dumps(sources, indent=2) + '\n', ZIP_DEFLATED)
    print(digest(output), output)


def compare(name: str, review: Path) -> None:
    """A fresh save can change metadata. Compare the decoded foreground bit for bit."""
    with ZipFile(ARCHIVE) as archive:
        for rows in (reference_frames(), cad_frames(name, review)):
            for path, payload in rows:
                require(archive.read(path) == payload, f'Changed pixels in {path}')
    print(f'{name}: 60 reference and 60 CAD masks identical')


def draw(before: str, after: str, frame: int, output: Path) -> None:
    """Display two fixed-scale error maps and the pixels whose agreement changed."""
    with ZipFile(ARCHIVE) as archive:
        masks = []
        for name in ('reference', before, after):
            with archive.open(f'{name}/{frame:03}.pbm') as stream, Image.open(stream) as image:
                require(image.mode == '1' and image.size == SIZE, 'Unexpected bitmap')
                masks.append(~np.asarray(image))
    ref, first, last = masks
    board = Image.new('RGB', (3 * SIZE[0], SIZE[1] + 68), '#10171c')
    pen = ImageDraw.Draw(board)
    light = '#e2eeee'
    colors = np.array([[0, 0, 0], [0, 220, 255], [255, 70, 70], [150, 155, 158]], dtype='uint8')
    for i, (label, cad) in enumerate(((before, first), (after, last))):
        iou = (ref & cad).sum() / (ref | cad).sum()
        x = i * SIZE[0]
        pen.text((x+18, 6), f'FRAME {frame:03}    /    {label.upper()}    IoU {iou:.5%}',
                 font_size=23, fill=light)
        pen.text((x+18, 37), 'CYAN   Reference only       RED   CAD only', font_size=17, fill=light)
        board.paste(Image.fromarray(colors[ref + 2 * cad]), (x, 68))
    fixed = (first != ref) & (last == ref)
    lost = (first == ref) & (last != ref)
    delta = np.zeros((*ref.shape, 3), dtype='uint8')
    delta[ref] = (57, 66, 72)
    delta[fixed], delta[lost] = (72, 229, 165), (255, 120, 173)
    x = 2 * SIZE[0]
    pen.text((x+18, 6), 'AGREEMENT CHANGE    /    PIXELS', font_size=23, fill=light)
    pen.text((x+18, 37), f'GREEN   Corrected {fixed.sum():,}       PINK   New error {lost.sum():,}',
             font_size=17, fill=light)
    board.paste(Image.fromarray(delta), (x, 68))
    with output.open('xb') as file:
        board.save(file, format='PNG')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='mode', required=True)
    capture = commands.add_parser('pack', help='Archive original review outputs in a new ZIP')
    capture.add_argument('reviews', type=Path, help='Parent with one review directory per trial name')
    capture.add_argument('output', type=Path)
    capture.add_argument('--previous', type=Path, help='Reuse the archived prefix of the trial list')
    check = commands.add_parser('check', help='Compare a newly rendered review with archived pixels')
    check.add_argument('name', choices=MODELS)
    check.add_argument('review', type=Path)
    view = commands.add_parser('draw', help='Draw two error maps at their original pixel scale')
    view.add_argument('before', choices=MODELS)
    view.add_argument('after', choices=MODELS)
    view.add_argument('frame', type=int, choices=range(0, 300, 5), metavar='FRAME')
    view.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.mode != 'pack':
        require(digest(ARCHIVE) == MASKS, 'Changed orbit mask archive')
    if args.mode == 'pack':
        pack(args.reviews, args.output, args.previous)
    elif args.mode == 'check':
        compare(args.name, args.review)
    else:
        draw(args.before, args.after, args.frame, args.output)
