"""Probe the release verifier on disposable copies, including rehashed bad data."""
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from tools.verify_drone_current_delivery import digest, read, verify


ROOT = Path(__file__).resolve().parents[1]


class DeliveryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name)
        cls.cad = cls.root/'cad'
        shutil.copytree(ROOT/'cad', cls.cad)
        for folder in ('references', 'tools'):
            (cls.root/folder).symlink_to(ROOT/folder, target_is_directory=True)

    def setUp(self):
        self.manifest = self.cad/'concept-manifest.json'
        self.saved = {self.manifest: self.manifest.read_bytes()}
        self.addCleanup(self.restore)

    def restore(self):
        for path, data in self.saved.items():
            path.write_bytes(data)

    def edit(self, name, change):
        path = self.cad/name
        self.saved.setdefault(path, path.read_bytes())
        doc = read(path)
        change(doc)
        path.write_text(json.dumps(doc))
        # Rebind the file so the test also exercises checks behind the digest.
        manifest = read(self.manifest)
        if name in manifest['evidence_sha256']:
            manifest['evidence_sha256'][name] = digest(path)
            self.manifest.write_text(json.dumps(manifest))

    def rejected(self, reason):
        result = verify(self.root)
        self.assertFalse(result['passed'])
        self.assertIn(reason, result['errors'][0])

    def test_integrity_is_separate_from_visual_acceptance(self):
        result = verify(self.root)
        self.assertTrue(result['passed'], result)
        self.assertFalse(result['orbit_goal_met'])
        self.assertFalse(result['local_goal_met'])
        self.assertEqual([row[0] for row in result['missed_traces']], [60, 180])
        self.assertEqual(result['underbody_loop_contours']['within_5_percent'], 6)
        self.assertEqual(result['orbit_masks_compared'], 1020)
        self.assertEqual(result['nozzle_profiles']['before']['within_5_percent'], 5)
        self.assertEqual(result['nozzle_profiles']['after']['within_5_percent'], 12)
        self.assertEqual(result['nozzle_profiles']['after']['marks'], 158)
        self.assertEqual(result['orbit_corrected_px'], 204838)
        self.assertEqual(result['orbit_new_errors_px'], 145218)

    def test_swapped_trial_scores_preserving_mean(self):
        def swap_scores(audit):
            rows = audit['orbit']
            rows[1][1], rows[2][1] = rows[2][1], rows[1][1]

        self.edit('comparison/iterations/seat/audit.json', swap_scores)
        self.rejected('Mask IoU differs at seat frame 5')

    def test_truncated_mask_archive(self):
        path = self.cad/'comparison/orbit-masks.zip'
        self.saved[path] = path.read_bytes()
        path.write_bytes(self.saved[path][:-1])
        self.rejected('Changed orbit mask archive')

    def test_changed_native_palette_record(self):
        self.edit('concept-manifest.json',
                  lambda d: next(r for r in d['features'] if r['visible']).update(rgb8=[0, 1, 2]))
        self.rejected('Native RGB')

    def test_single_solid_in_place_of_paired_leaf(self):
        self.edit('concept-manifest.json',
                  lambda d: next(r for r in d['features'] if r['name'] == 'LowerPodRib_1_0').update(solids=1))
        self.rejected('Wrong nozzle topology')

    def test_missing_plate(self):
        self.edit('concept-manifest.json',
                  lambda d: next(r for r in d['features'] if r['name'] == 'LowerPodCheek_1').update(solids=2))
        self.rejected('Wrong nozzle topology')

    def test_other_nozzle_parts_unchanged(self):
        self.edit('comparison/mesh-archive.json', lambda d: d.update(preserved_cowls_mesh_sha256=''))
        self.rejected('Unexpected feature table')

    def test_flattened_exported_housing(self):
        self.edit('comparison/nozzles/sections.json',
                  lambda d: d['sections']['LowerPod_001'][3]['step'].update(min_radius_mm=24.9))
        self.rejected('Distorted housing section')

    def test_moved_video_body_marks(self):
        self.edit('comparison/nozzles/housing.json', lambda d: d['arcs']['video-06'].reverse())
        self.rejected('Changed lower housing marks')

    def test_incorrect_body_distances(self):
        self.edit('comparison/nozzles/housing.json',
                  lambda d: d['models']['sleeves']['body']['still-05'].update(rms_px=0))
        self.rejected('Incorrect body distances')

    def test_missing_mirror_pair(self):
        self.edit('concept-manifest.json', lambda d: d['lower_pod_mirror']['pairs'].pop())
        self.rejected('Incomplete pod mirror comparison')

    def test_unpaired_small_nozzle_solid(self):
        self.edit('concept-manifest.json',
                  lambda d: d['lower_pod_mirror']['pairs'][0].update(centre_delta_mm=1))
        self.rejected('Inconsistent mirrored pod pair')

    def test_touching_at_one_edge_is_not_a_seat(self):
        def remove_face(doc):
            table = doc['interfaces']['nozzles']['seats_child_index_parent_gap_mm_area_mm2']
            next(row for row in table if row[:2] == ['NozzlePetal1', 1])[-1] = 0

        self.edit('readback-verification.json', remove_face)
        self.rejected('Invalid nozzle seating faces')

    def test_new_root_collision(self):
        self.edit('readback-verification.json',
                  lambda d: d['interfaces']['nozzles']['retained_root_intersections'][0].update(other='Antenna'))
        self.rejected('Invalid prior nozzle contacts')

    def test_unreported_removed_seat(self):
        self.edit('readback-verification.json', lambda d: d['interfaces']['replaced_contacts'].pop())
        self.rejected('Invalid prior nozzle contacts')

    def test_duplicate_removed_seat(self):
        def duplicate(doc):
            replaced = doc['interfaces']['replaced_contacts']
            replaced[0]['pair'] = list(reversed(replaced[1]['pair']))

        self.edit('readback-verification.json', duplicate)
        self.rejected('Invalid prior nozzle contacts')

    def test_unrelated_contact_is_not_a_nozzle_refit(self):
        self.edit('readback-verification.json',
                  lambda d: d['interfaces']['replaced_contacts'][0].update(pair=['Antenna', 'LowerPod_1']))
        self.rejected('Invalid prior nozzle contacts')

    def test_omitted_nozzle_point(self):
        self.edit('comparison/landmarks/nozzles.json',
                  lambda d: d['views']['still-06']['rear']['tips'].pop())
        self.rejected('annotation changed')

    def test_recomputed_nozzle_distance(self):
        self.edit('comparison/nozzles/after/measurements.json',
                  lambda d: d['views']['still-05']['lower']['mouth'].update(max_px=1.0))
        self.rejected('Nozzle edge distances differ')

    def test_nozzle_profiles_cannot_reuse_prior_render(self):
        before = read(self.cad/'comparison/nozzles/before/measurements.json')
        self.edit('comparison/nozzles/after/measurements.json', lambda d: d.update(render=before['render']))
        self.rejected('Stale nozzle views')

    def test_old_studio_light_cannot_stand_in_for_matched_view(self):
        before = read(self.cad/'comparison/nozzles/before/measurements.json')
        self.edit('comparison/nozzles/previous-render-manifest.json', lambda d: d.update(before['render']))
        self.rejected('Nozzle comparison lighting or geometry mismatch')

    def test_detached_clamp(self):
        self.edit('readback-verification.json',
                  lambda d: next(r for r in d['interfaces']['details']
                                 if 'LowerPodClamp_1' in r['pair']).update(gap_mm=.2000292))
        self.rejected('Gap or overlap')

    def test_embedded_indicator(self):
        self.edit('readback-verification.json',
                  lambda d: next(r for r in d['interfaces']['details']
                                 if 'UtilitySwitchIndexLeft' in r['pair']).update(common_mm3=.01))
        self.rejected('Gap or overlap')

    def test_missing_detail_contact(self):
        self.edit('readback-verification.json', lambda d: d['interfaces']['details'].pop())
        self.rejected('Missing or duplicate detail contact')

    def test_overlapping_grille(self):
        self.edit('readback-verification.json',
                  lambda d: next(r for r in d['interfaces']['details']
                                 if r['pair'] == ['FrontCheekRight', 'VentBackingRight']).update(common_mm3=1989.9))
        self.rejected('Gap or overlap')

    def test_increased_brow_overlap(self):
        self.edit('readback-verification.json',
                  lambda d: next(r for r in d['interfaces']['grille_clearance']
                                 if 'BrowUnderside' in r['pair']).update(common_mm3=600))
        self.rejected('Increased side panel overlap')

    def test_missing_lens(self):
        self.edit('comparison/studio-comparison/fittings.json',
                  lambda d: d['trials'][-1]['visible_pixels']['still-01'].pop('UtilityLEDLeft3'))
        self.rejected('Invalid fitting visibility')

    def test_camera(self):
        self.edit('comparison/dense-video-audit/cameras.json', lambda d: d['views'][0].update(lens_mm=50))
        self.rejected('Camera, source')

    def test_extra_exclusion(self):
        base = 'comparison/video-comparison/'
        self.edit(base+'render-manifest.json', lambda d: d['excluded_cad_objects'].append('Antenna'))
        self.edit(base+'comparison-report.json',
                  lambda d: d.update(render_manifest_sha256=digest(self.cad/base/'render-manifest.json')))
        self.rejected('omissions')

    def test_optimistic_score(self):
        self.edit('comparison/formal-87-audit.json', lambda d: d.update(orbit_goal_met=True))
        self.rejected('goal differs')

    def test_milestone_uses_the_mean(self):
        self.edit('comparison/formal-87-audit.json',
                  lambda d: d['progress']['milestones'][0].update(mean_reached=True))
        self.rejected('Orbit milestone differs')

    def test_removed_regression(self):
        self.edit('comparison/formal-87-audit.json', lambda d: d['progress']['regressions'].pop())
        self.rejected('loss accounting differs')

    def test_moved_annotation(self):
        self.edit('comparison/landmarks/details.json', lambda d: d['views'][0]['xy'].pop())
        self.rejected('annotation changed')

    def test_false_screen_width(self):
        self.edit('comparison/visible-details.json', lambda d: d['views'][0].update(screen_width_px=940))
        self.rejected('projected panel width')

    def test_missing_step_pair(self):
        path = self.cad/'vintrox.step'
        moved = path.with_suffix('.missing')
        path.rename(moved)
        self.addCleanup(moved.rename, path)
        self.rejected('FileNotFoundError')

    def test_modified_iteration(self):
        self.edit('comparison/iterations/rim/parameters.json', lambda d: d['barrel'].update(scale=1))
        self.rejected('trial binding')

    def test_missing_shell_hit(self):
        self.edit('comparison/shell-rays.json', lambda d: d['samples'][0]['hits'].pop())
        self.rejected('shell ray coverage')

    def test_reused_cad_is_not_a_rebuild(self):
        self.edit('comparison/replay.json', lambda d: d.update(replay_step_sha256=d['step_sha256']))
        self.rejected('separate save')

    def test_stale_replay_presentation(self):
        self.edit('comparison/replay.json', lambda d: d.update(presentation_sha256=''))
        self.rejected('Stale replay')

    def test_removed_colour_view(self):
        self.edit('comparison/studio-comparison/finishes.json', lambda d: d['views'].pop())
        self.rejected('full-frame RGB')


if __name__ == '__main__':
    unittest.main()
