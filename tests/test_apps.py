import importlib.util
import json
import shutil
from pathlib import Path
import sys
import tempfile
import types
import unittest

ROOT = Path(__file__).resolve().parents[1]


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


controls = module("app_controls", ROOT / "custom_nodes/ComfyUI-AnimaApp/__init__.py")
installer = module("installer", ROOT / "scripts/install_apps.py")


class AppTests(unittest.TestCase):
    def test_ratios_and_resolution_limits(self):
        self.assertEqual(controls.resolution("3:4 縦", 1024), (768, 1024))
        self.assertEqual(controls.resolution("16:9 横", 1024), (1024, 576))
        for ratio in controls.RATIOS:
            for edge in (512, 1024, 1536, 2048):
                size = controls.resolution(ratio, edge)
                self.assertEqual(max(size), edge)
                self.assertTrue(all(value % 8 == 0 for value in size))
        for invalid in (True, 0, 1023, 4096):
            with self.assertRaises(ValueError):
                controls.resolution("3:4 縦", invalid)

    def test_region_presets_cover_the_whole_image_without_duplicate_owners(self):
        for preset in controls.REGION_PRESETS:
            data = json.loads(controls.AnimaAppRegionPreset().create(preset, 4, 4)[0])
            self.assertAlmostEqual(sum(r["w"] * r["h"] for r in data["regions"]), 1)
            self.assertEqual(len({r["owner"] for r in data["regions"]}), len(data["regions"]))

    def test_lora_none_does_not_import_or_load_models(self):
        model = object()
        self.assertIs(controls.AnimaAppLoRA().load(model, "(none)", .8)[0], model)
        self.assertIs(controls.AnimaAppLoRA().load(model, "unavailable", 0)[0], model)

    def test_lora_uses_installed_files_and_passes_strength(self):
        paths = types.SimpleNamespace(get_filename_list=lambda _: ["test.safetensors"], get_full_path=lambda _, name: name if name == "test.safetensors" else None)
        calls = []
        class Loader:
            def load_lora_model_only(self, model, name, strength):
                calls.append((name, strength))
                return (model,)
        old = {key: sys.modules.get(key) for key in ("folder_paths", "nodes")}
        try:
            sys.modules["folder_paths"] = paths
            sys.modules["nodes"] = types.SimpleNamespace(LoraLoaderModelOnly=Loader)
            self.assertEqual(controls.AnimaAppLoRA.INPUT_TYPES()["required"]["lora_name"][0], ["(none)", "test.safetensors"])
            controls.AnimaAppLoRA().load(object(), "test.safetensors", .65)
            self.assertEqual(calls, [("test.safetensors", .65)])
            with self.assertRaises(ValueError):
                controls.AnimaAppLoRA().load(object(), "missing", .8)
        finally:
            for key, value in old.items():
                if value is None:
                    sys.modules.pop(key, None)
                else:
                    sys.modules[key] = value

    def test_only_ordinary_workflows_are_bundled(self):
        self.assertFalse(list((ROOT / "workflows").rglob("*.app.json")))
        graphs = list((ROOT / "workflows/graphs").glob("*.json"))
        self.assertEqual(len(graphs), 3)
        for path in graphs:
            w = json.loads(path.read_text(encoding="utf-8"))
            self.assertFalse(w["extra"].get("linearMode"))
            self.assertNotIn("linearData", w["extra"])
            nodes = {n["id"]: n for n in w["nodes"]}
            for link, src, out, dst, inp, _ in w["links"]:
                self.assertEqual(nodes[dst]["inputs"][inp]["link"], link)
                self.assertIn(link, nodes[src]["outputs"][out]["links"])

    def test_queue_zip_collects_final_images_with_optional_auto_download_off_by_default(self):
        workflow = json.loads((ROOT / "workflows/graphs/anima_negpip_latent_2pass.json").read_text(encoding="utf-8"))
        nodes = {n["id"]: n for n in workflow["nodes"]}
        links = {link[0]: link for link in workflow["links"]}

        def source(node, field):
            input_ = next(item for item in node["inputs"] if item["name"] == field)
            return nodes[links[input_["link"]][1]]

        archive = next(n for n in nodes.values() if n["type"] == "AnimaSaveQueueZip")
        self.assertEqual(archive["widgets_values"], [False])
        toggle = next(i for i in archive["inputs"] if i["name"] == "auto_download")
        self.assertEqual(toggle["type"], "BOOLEAN")
        final_decode = source(archive, "images")
        self.assertEqual(final_decode["type"], "VAEDecode")
        second_pass = source(final_decode, "samples")
        self.assertEqual(second_pass["type"], "KSampler")
        self.assertEqual(source(second_pass, "latent_image")["type"], "LatentUpscaleBy")
        self.assertEqual(source(archive, "file_stems")["type"], "AnimaPromptQueue")
        self.assertEqual(source(archive, "archive_name")["type"], "AnimaPromptQueue")
        png = next(n for n in nodes.values() if n["type"] == "SaveImage")
        self.assertEqual(source(png, "images")["id"], final_decode["id"])

    def test_user_migration_copies_saved_workflows_without_overwriting_settings(self):
        with tempfile.TemporaryDirectory() as temp:
            old, new = Path(temp) / "old", Path(temp) / "volume"
            (old / "default/workflows").mkdir(parents=True)
            (new / "default").mkdir(parents=True)
            (old / "default/workflows/custom.json").write_text("saved workflow")
            (old / "default/comfy.settings.json").write_text("old settings")
            (new / "default/comfy.settings.json").write_text("current settings")
            installer.migrate_user_data(old, new)
            self.assertEqual((new / "default/workflows/custom.json").read_text(), "saved workflow")
            self.assertEqual((new / "default/comfy.settings.json").read_text(), "current settings")


if __name__ == "__main__":
    unittest.main()
