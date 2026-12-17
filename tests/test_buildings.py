"""The building generator's contract: reproducible, valid GLBs that fit their cells."""
import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import buildings  # noqa: E402


class Generated(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name)
        cls.entries = {e["name"]: e for e in buildings.build(cls.out)}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_every_zone_density_and_variant_exists(self):
        for zone in buildings.ZONES:
            for density in buildings.DENSITIES:
                for variant in range(1, buildings.VARIANTS + 1):
                    self.assertIn(f"{zone}-{density}-{variant}", self.entries)

    def test_architecture_varies_within_each_zone_and_density(self):
        for zone in buildings.ZONES:
            for density in buildings.DENSITIES:
                entries = [self.entries[f"{zone}-{density}-{variant}"]
                           for variant in range(1, buildings.VARIANTS + 1)]
                shapes = {(tuple(e["min"]), tuple(e["max"]), e["triangles"]) for e in entries}
                self.assertGreater(len(shapes), 2, (zone, density))

    def test_multi_tile_models_fit_their_footprints(self):
        for zone in buildings.ZONES:
            for shape, width, depth in (("wide", 2, 1), ("deep", 1, 2), ("square", 2, 2)):
                for finish in ("", "-alt"):
                    name = f"{zone}-{shape}{finish}"
                    entry = self.entries[name]
                    self.assertEqual(entry["kind"], "large")
                    low, high = entry["min"], entry["max"]
                    self.assertGreaterEqual(low[1], 0.0, name)
                    self.assertLessEqual(max(-low[0], high[0]), width / 2 - 0.04, name)
                    self.assertLessEqual(max(-low[2], high[2]), depth / 2 - 0.04, name)
                    self.assertGreater(high[0] - low[0], 0.9, name)

    def test_large_properties_have_independent_artwork(self):
        # Check the actual embedded texture bytes. A flipped or tiled
        # cottage must never pass as a four-cell apartment block.
        def artwork(name):
            data = (self.out / self.entries[name]["model"]).read_bytes()
            length = struct.unpack_from("<I", data, 12)[0]
            model = json.loads(data[20:20 + length])
            view = model["bufferViews"][model["images"][0]["bufferView"]]
            start = 28 + length + view.get("byteOffset", 0)
            return data[start:start + view["byteLength"]]

        single = {artwork(name) for name, entry in self.entries.items()
                  if entry["kind"] == "buildings" and buildings.illustration(name, "buildings")}
        large = [artwork(name) for name, entry in self.entries.items() if entry["kind"] == "large"]
        self.assertEqual(len(large), 19)
        self.assertEqual(len(set(large)), len(large))
        self.assertTrue(single.isdisjoint(large))

    def test_river_reaches_meet_across_rows(self):
        def edge(up, down, z):
            mesh = buildings.Mesh()
            buildings.channel(mesh, up, down)
            return sorted({round(x, 6) for material in ("water", "shallows", "foam", "sand")
                           for x, _, pz in mesh.groups[material][0] if pz == z})

        for up in (-1, 0, 1):
            for step in (-1, 0, 1):
                for down in (-1, 0, 1):
                    self.assertEqual(edge(up, step, .5),
                                     [round(x + step, 6) for x in edge(-step, down, -.5)])

    def test_street_furniture_stays_on_the_sidewalk(self):
        for name in ("street-lamp", "street-seat"):
            low, high = self.entries[name]["min"], self.entries[name]["max"]
            self.assertGreaterEqual(low[1], 0.0, name)
            # The model sits 0.39 tiles from the road center. Its entire
            # depth must fit between the 0.28 carriageway and the tile edge.
            self.assertGreater(0.39 + low[2], buildings.ROAD / 2, name)
            self.assertLess(0.39 + high[2], 0.5, name)

    def test_seasonal_models_keep_the_same_bounds_and_triangle_count(self):
        for season in buildings.SEASON_COLORS:
            for original in ("ground", "park", "tree", "woods-1", "woods-2"):
                variant = f"{original}-{season}"
                for field in ("min", "max", "triangles"):
                    self.assertEqual(self.entries[original][field], self.entries[variant][field], variant)

    def test_landscape_fits_each_cell(self):
        for entry in self.entries.values():
            if entry["name"].startswith(("ridge-", "woods-", "water-")) and entry["kind"] == "land":
                for axis in (0, 2):
                    self.assertGreaterEqual(entry["min"][axis], -0.5, entry["name"])
                    self.assertLessEqual(entry["max"][axis], 0.5, entry["name"])

    def test_beaches_follow_water_connections(self):
        for mask in range(16):
            mesh = buildings.Mesh()
            buildings.water(mesh, mask)
            self.assertEqual(self.entries[f"water-{mask}"]["min"], [-0.5, 0, -0.5])
            # Check the middle of each edge, away from adjacent banks.
            sand = mesh.groups.get("sand", ([], [], []))[0]
            for bit, (x, z) in enumerate(((0, -0.5), (0.5, 0), (0, 0.5), (-0.5, 0))):
                bank = any(px == x and pz == z and y > 0.008 for px, y, pz in sand)
                self.assertEqual(bank, not (mask & (1 << bit)), (mask, bit))

    def test_neighborhood_frame_tracks_tile_edges(self):
        frame = self.entries["area-frame"]
        for axis in (0, 2):
            self.assertEqual(frame["min"][axis], -4.0)
            self.assertEqual(frame["max"][axis], 4.0)
        mesh = buildings.Mesh()
        buildings.area_frame(mesh)
        for x, _, z in mesh.groups["area-line"][0]:
            self.assertGreaterEqual(max(abs(x), abs(z)), 3.9)

    def test_illustrations_leave_the_terrain_visible(self):
        from PIL import Image
        for name, folder, _ in buildings.catalogue():
            if not buildings.illustration(name, folder):
                continue
            data = (self.out / self.entries[name]["model"]).read_bytes()
            length = struct.unpack_from("<I", data, 12)[0]
            model = json.loads(data[20:20 + length])
            self.assertEqual(model["materials"][0].get("alphaMode"), "MASK", name)
        for pattern in ("village-*", "civic-*", "nature-*", "land-*", "garden-*",
                        "wide-*", "deep-*", "square-*"):
            for path in buildings.ATLAS.glob(pattern + ".png"):
                if path.stem in ("land-0", "land-15"):
                    continue  # Ground and water fill a tile.
                with Image.open(path) as image:
                    low, high = image.getchannel("A").getextrema()
                    self.assertEqual(low, 0, path)
                    self.assertGreater(high, 127, path)
                    self.assertEqual(image.getpixel((0, 0))[-1], 0, path)

    def test_sixteen_road_masks(self):
        self.assertEqual(sorted(n for n in self.entries if n.startswith("road-")),
                         sorted(f"road-{m}" for m in range(16)))

    def test_models_are_well_formed_glb(self):
        for entry in self.entries.values():
            data = (self.out / entry["model"]).read_bytes()
            magic, version, length = struct.unpack_from("<4sII", data)
            self.assertEqual((magic, version, length), (b"glTF", 2, len(data)), entry["name"])

    def test_buildings_fit_inside_their_cell(self):
        for entry in self.entries.values():
            if entry["kind"] != "buildings":
                continue
            low, high = entry["min"], entry["max"]
            self.assertGreaterEqual(low[1], 0.0, entry["name"])
            for axis in (0, 2):
                self.assertLessEqual(max(-low[axis], high[axis]), 0.46, entry["name"])

    def test_density_grows_taller(self):
        for zone in buildings.ZONES:
            tallest = [max(self.entries[f"{zone}-{d}-{v}"]["max"][1]
                           for v in range(1, buildings.VARIANTS + 1)) for d in buildings.DENSITIES]
            self.assertEqual(tallest, sorted(tallest), zone)

    def test_prefabs_point_at_their_models(self):
        for entry in self.entries.values():
            prefab = json.loads((self.out / entry["prefab"]).read_text())
            self.assertEqual(prefab["entities"][0]["components"]["sindri.model"]["asset"], entry["model"])

    def test_same_seed_same_bytes(self):
        with tempfile.TemporaryDirectory() as again:
            buildings.build(Path(again))
            for entry in self.entries.values():
                self.assertEqual((self.out / entry["model"]).read_bytes(),
                                 (Path(again) / entry["model"]).read_bytes(), entry["name"])

    def test_committed_assets_are_current(self):
        """Run `python3 tools/buildings.py` after changing the generator."""
        for entry in self.entries.values():
            for key in ("model", "prefab"):
                committed = buildings.ASSETS / entry[key]
                self.assertTrue(committed.exists(), f"{committed} missing")
                self.assertEqual(committed.read_bytes(), (self.out / entry[key]).read_bytes(),
                                 f"{entry[key]} is stale")


if __name__ == "__main__":
    unittest.main()
