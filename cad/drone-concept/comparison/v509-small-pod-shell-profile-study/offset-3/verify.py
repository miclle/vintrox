"""Read back the saved small-pod study and the independently exported STEP."""
import json
import sys
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree

import FreeCAD as App
import Part

from experiment_drone_petal_axial import digest


def main() -> None:
    base, model, step, output = map(Path, sys.argv[1:])
    report = json.loads((model.parent / 'candidate-check.json').read_text())
    changed = {row['name'] for row in report['parts']}
    with ZipFile(base) as source, ZipFile(model) as candidate:
        members = {key for key in source.namelist()
                   if (key.endswith('.brp') or '.Shape.Map.' in key)
                   and key.split('.Shape.')[0] not in changed}
        assert all(source.read(key) == candidate.read(key) for key in members)
        gui = ElementTree.fromstring(candidate.read('GuiDocument.xml'))
    visible = {node.attrib['name'] for node in gui.findall('.//ViewProvider')
               if node.find('./Properties/Property[@name="Visibility"]/Bool[@value="true"]') is not None}
    doc = App.openDocument(str(model.resolve()))
    try:
        shapes = {obj.Name: obj.Shape for obj in doc.Objects
                  if hasattr(obj, 'Shape') and not obj.Shape.isNull()}
        shown = [shapes[name] for name in sorted(visible)]
        invalid = [name for name, shape in shapes.items() if not shape.isValid()]
        opened = [name for name, shape in shapes.items() if not shape.isClosed()]
        step_shape = Part.read(str(step))
        bbox = Part.makeCompound(shown).BoundBox
        step_bbox = step_shape.BoundBox
        bbox_delta = max(abs(getattr(bbox, attr) - getattr(step_bbox, attr))
                         for attr in ('XMin', 'XMax', 'YMin', 'YMax', 'ZMin', 'ZMax'))
        source_volume = sum(s.Volume for shape in shown for s in shape.Solids)
        step_volume = sum(s.Volume for s in step_shape.Solids)
        result = {
            'fcstd_sha256': digest(model), 'step_sha256': digest(step),
            'baseline_fcstd_sha256': digest(base), 'saved_objects': len(doc.Objects),
            'visible_objects': len(shown), 'visible_solids': sum(len(s.Solids) for s in shown),
            'step_solids': len(step_shape.Solids), 'all_shapes_valid': not invalid,
            'all_shapes_closed': not opened, 'invalid_objects': invalid,
            'open_objects': opened, 'step_valid': all(s.isValid() for s in step_shape.Solids),
            'step_closed': all(s.isClosed() for s in step_shape.Solids),
            'visible_volume_mm3': source_volume, 'step_volume_mm3': step_volume,
            'relative_volume_error': abs(step_volume-source_volume)/source_volume,
            'bbox_delta_mm': bbox_delta, 'preserved_archive_geometry': len(members),
            'new_advanced_check_failures': [row['name'] for row in report['parts']
                                            if set(row['errors']) - set(row['baseline_errors']) or len(row['errors']) > len(row['baseline_errors'])],
        }
    finally:
        App.closeDocument(doc.Name)

    output.write_text(json.dumps(result, indent=2) + '\n')
    print(result)
    assert result['visible_solids'] == result['step_solids'] == 888
    assert result['visible_objects'] == 667
    assert result['all_shapes_valid'] and result['all_shapes_closed']
    assert result['step_valid'] and result['step_closed']
    assert result['relative_volume_error'] < .001 and bbox_delta < .01
    assert not result['new_advanced_check_failures']


if __name__ == '__main__':
    main()
