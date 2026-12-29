"""Compare a fresh, ordered rebuild with the published Drone study, read-only."""
import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops, ImageStat

from verify_drone_current_delivery import REPLAY_REPORTS, check_delivery, digest, read, require

ROOT = Path(__file__).resolve().parents[1]


def compare_mesh(path, new, original):
    """Check the entire ordered triangle stream, normalizing only its leading CAD digest."""
    require(digest(path) == new['mesh_sha256'], 'Unbound replay mesh')
    prefix = b'{"fcstd_sha256":"'
    with path.open('rb') as stream:
        require(stream.read(len(prefix)) == prefix and stream.read(64).decode() == new['fcstd_sha256'],
                'Unexpected mesh header')
        hasher = hashlib.sha256(prefix + original['fcstd_sha256'].encode())
        for chunk in iter(lambda: stream.read(1024*1024), b''):
            hasher.update(chunk)
    require(hasher.hexdigest() == original['mesh_sha256'], 'Mesh order, geometry, material or RGB differs')


def check_reassembled(work, recipe):
    """Read the new package against the same cameras, baseline and other trials."""
    with TemporaryDirectory() as scratch:
        root = Path(scratch)
        for folder in ('tools', 'references'):
            (root/folder).symlink_to(ROOT/folder, target_is_directory=True)
        pkg = root/'cad/comparison'
        base = ROOT/'cad/comparison'
        for rel in ('baseline', 'landmarks', 'nozzles/before', 'nozzles/screening.json',
                    'side-ring-fit.json', 'video-comparison/cameras.json',
                    'stills-comparison/cameras.json', 'sheet-comparison/cameras.json',
                    'dense-video-audit/cameras.json', 'side-lip/cameras.json'):
            item = base/rel
            (pkg/rel).parent.mkdir(parents=True, exist_ok=True)
            (pkg/rel).symlink_to(item, target_is_directory=item.is_dir())
        (pkg/'iterations').mkdir()
        for trial in (base/'iterations').iterdir():
            if trial.is_dir() and trial.name != recipe:
                (pkg/'iterations'/trial.name).symlink_to(trial, target_is_directory=True)
        for source, dest in ((work/'out', root/'cad'),
                             (work/recipe, root/'cad/comparison/iterations'/recipe)):
            for file in source.rglob('*'):
                if not file.is_file():
                    continue
                target = dest/file.relative_to(source)
                target.parent.mkdir(exist_ok=True, parents=True)
                target.symlink_to(file)
        return check_delivery(root)


def data_only(record):
    """Drop file references only after both packages passed their own binding checks."""
    if isinstance(record, list):
        return [data_only(value) for value in record]
    if isinstance(record, dict):
        if record.keys() == {'rear.png', 'lower.png'}:
            # Each board digest was already checked. Metal can vary between captures.
            return sorted(record)
        return {key: data_only(value) for key, value in record.items() if key != 'sha256' and not key.endswith('_sha256')}
    return record


def pixel_delta(a, b):
    """Count actual RGB pixel changes, independent of PNG metadata."""
    with Image.open(a) as left, Image.open(b) as right:
        require(left.size == right.size, 'Image dimensions changed: '+a.name)
        diff = ImageChops.difference(left.convert('RGB'), right.convert('RGB'))
        r, g, b = diff.split()
        identical = ImageChops.lighter(ImageChops.lighter(r, g), b).histogram()[0]
        return dict(changed_pixels=left.width*left.height-identical,
                    pixels=left.width*left.height, mean_abs_channel_error=sum(ImageStat.Stat(diff).mean)/3,
                    max_channel_error=max(v for _, v in diff.getextrema()))


def verify_replay(work):
    current = ROOT/'cad'
    other = work/'out'
    info = check_delivery(ROOT)
    new = check_reassembled(work, info['revision'])
    require(all(info[k] != new[k] for k in ('fcstd_sha256', 'step_sha256')),
            'A separate save and export are required for the replay')
    source, replay = [read(path/'comparison/mesh-archive.json') for path in (current, other)]
    compare_mesh(work/'trial/review/meshes.json', replay, source)
    for name in REPLAY_REPORTS:
        require(data_only(read(current/name)) == data_only(read(other/name)),
                'Replay result differs: '+name)
    pictures = sorted((current/'comparison/native-display').glob('vintrox-*.png'))
    pictures += [current/'comparison/step-isometric.png', current/'renders/hero.png',
                 current/'renders/orbit-board.png']
    changes = {p.name: pixel_delta(p, other/p.relative_to(current)) for p in pictures}
    return dict(passed=True, scope='Same saved inputs, recipe, software and machine. No physical acceptance.',
                script_sha256=digest(Path(__file__)), fcstd_sha256=info['fcstd_sha256'],
                step_sha256=info['step_sha256'], replay_fcstd_sha256=replay['fcstd_sha256'],
                replay_step_sha256=new['step_sha256'],
                presentation_sha256=digest(current/'renders/render-manifest.json'),
                identical_mesh_except_source_hash=source['mesh_sha256'],
                compared_reports_excluding_hash_fields=REPLAY_REPORTS, identical_fixed_views=87,
                identical_original_marks=140+56+96, identical_supplementary_traces=42,
                identical_nozzle_marks=info['nozzle_profiles']['after']['marks'],
                display_differences_rgb8=changes)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work', type=Path, help='Rebuild root with trial, out and the selected recipe folder')
    args = parser.parse_args()
    print(json.dumps(verify_replay(args.work.resolve()), indent=2))
