import json
import pathlib
import unittest
from urllib.parse import urlsplit


MANIFEST = pathlib.Path(__file__).parents[1] / "config" / "anima-image-models.json"
ON_DEMAND = pathlib.Path(__file__).parents[1] / "config" / "anima-image-on-demand-loras.json"


class ManifestTests(unittest.TestCase):
    def test_expected_diffusion_checkpoints_are_downloaded(self):
        models = json.loads(MANIFEST.read_text(encoding="utf-8"))["models"]
        diffusion_models = [
            model for model in models if model["path"].startswith("models/diffusion_models/")
        ]

        self.assertEqual(
            {model["path"] for model in diffusion_models},
            {
                "models/diffusion_models/waiANIMA_v10Base10.safetensors",
                "models/diffusion_models/anima-aesthetic-v1.1.safetensors",
                "models/diffusion_models/nova3DCGAM_v10.safetensors",
                "models/diffusion_models/KPY3DMIXV2.safetensors",
            },
        )

    def test_aesthetic_v11_downloads_from_official_repo_without_credentials(self):
        models = json.loads(MANIFEST.read_text(encoding="utf-8"))["models"]
        path = "models/diffusion_models/anima-aesthetic-v1.1.safetensors"
        matches = [model for model in models if model["path"] == path]
        self.assertEqual(len(matches), 1)
        model = matches[0]
        self.assertTrue(model["enabled"])
        self.assertFalse(model["required"])
        self.assertFalse(model.get("requires_env"))
        self.assertNotIn("Authorization", model.get("headers", {}))
        self.assertEqual(
            model["url"],
            "https://huggingface.co/circlestone-labs/Anima/resolve/main/split_files/"
            "diffusion_models/anima-aesthetic-v1.1.safetensors",
        )
        self.assertEqual(model["sha256"], "3c1868387a3a1ff504bbb87c33678321965ead381fcf87afbd0264daa600c082")

    def test_memax_checkpoint_and_3dcg_style_download_to_separate_folders(self):
        models = json.loads(MANIFEST.read_text(encoding="utf-8"))["models"]
        expected = {
            "MeMax6-noob-vpred.safetensors": "models/checkpoints/MeMax6-noob-vpred.safetensors",
            "3DCGstyle_DAAAA.safetensors": "models/loras/style/3DCGstyle_DAAAA.safetensors",
        }

        for filename, path in expected.items():
            with self.subTest(filename=filename):
                url = f"https://huggingface.co/uwgm/nikke-loras/resolve/main/{filename}"
                matches = [model for model in models if model.get("url") == url]
                self.assertEqual(len(matches), 1)
                model = matches[0]
                self.assertEqual(model["path"], path)
                self.assertTrue(model["enabled"])
                self.assertFalse(model["required"])
                self.assertEqual(model["headers"]["Authorization"], "Bearer ${HF_TOKEN}")

    def test_new_anima_character_and_flat_color_loras_download_on_startup(self):
        models = json.loads(MANIFEST.read_text(encoding="utf-8"))["models"]
        expected = {
            "anima_rapunzel2.safetensors": "models/loras/anima/Rapunzel 2 - Anima.safetensors",
            "anima_scarlet_black_shadow.safetensors": "models/loras/anima/Scarlet Black Shadow - Anima.safetensors",
            "anima_scarlet_goddeath.safetensors": "models/loras/anima/Scarlet Goddeath - Anima.safetensors",
            "anima_liberalio.safetensors": "models/loras/anima/Liberalio - Anima.safetensors",
            "anima_kotegawayui.safetensors": "models/loras/anima/Kotegawa Yui - Anima.safetensors",
            "anima_inoueorihime2.safetensors": "models/loras/anima/Orihime Inoue - Anima v2.safetensors",
            "anima_maid_cinderella.safetensors": "models/loras/anima/Maid Cinderella - Anima.safetensors",
            "anima_riruka.safetensors": "models/loras/anima/Riruka - Anima.safetensors",
            "anima_kaguya_2d.safetensors": "models/loras/anima/Kaguya 2D - Anima.safetensors",
            "anima_yukino_s3.safetensors": "models/loras/anima/Yukino S3 - Anima.safetensors",
            "anima_yui_yuigahama_s3.safetensors": "models/loras/anima/Yui Yuigahama S3 - Anima.safetensors",
            "anima_rangiku_tybw.safetensors": "models/loras/anima/Rangiku TYBW - Anima.safetensors",
            "anima_kaoruko_waguri.safetensors": "models/loras/anima/Kaoruko Waguri - Anima.safetensors",
            "anima_kotobukihisako2.safetensors": "models/loras/anima/Kotobuki Hisako - Anima v2.safetensors",
            "anima_subaru_hoshina.safetensors": "models/loras/anima/Subaru Hoshina - Anima.safetensors",
            "anima_yoruichi_tybw.safetensors": "models/loras/anima/Yoruichi TYBW - Anima.safetensors",
            "anima_arisu_terui.safetensors": "models/loras/anima/Arisu Terui - Anima.safetensors",
            "anima_emilia.safetensors": "models/loras/anima/Emilia - Anima.safetensors",
            "anima_nayuta2.safetensors": "models/loras/anima/Nayuta - Anima v2.safetensors",
            "anima_mast_romantic_maid.safetensors": "models/loras/anima/Mast Romantic Maid - Anima.safetensors",
            "anima_michinokukomaro2.safetensors": "models/loras/anima/Michinoku Komaro - Anima v2.safetensors",
            "anima_cinderella_glass_courtesy.safetensors": "models/loras/anima/Cinderella Glass Courtesy - Anima.safetensors",
            "anima_cinderella_glass_courtesy2.safetensors": "models/loras/anima/Cinderella Glass Courtesy 2 - Anima.safetensors",
            "anima_lillie.safetensors": "models/loras/anima/Lillie - Anima.safetensors",
            "anima_momo.safetensors": "models/loras/anima/Momo - Anima.safetensors",
            "anima_red_shoes.safetensors": "models/loras/anima/Red Shoes - Anima.safetensors",
            "anima_anisstar4.safetensors": "models/loras/anima/Anis Star 4 - Anima.safetensors",
            "anima_anisstar5.safetensors": "models/loras/anima/Anis Star 5 - Anima.safetensors",
            "anima_elesa.safetensors": "models/loras/anima/Elesa - Anima.safetensors",
            "anima_serena.safetensors": "models/loras/anima/Serena - Anima.safetensors",
            "anima_chisato.safetensors": "models/loras/anima/Chisato - Anima.safetensors",
            "anima_rapi2.safetensors": "models/loras/anima/Rapi - Anima v2.safetensors",
            "anima_takina.safetensors": "models/loras/anima/Takina - Anima.safetensors",
            "anima_marin.safetensors": "models/loras/anima/Marin - Anima.safetensors",
            "anima_marin_cosplay.safetensors": "models/loras/anima/Marin Cosplay - Anima.safetensors",
            "anima_penkun.safetensors": "models/loras/anima/Penkun - Anima.safetensors",
            "anima_ram.safetensors": "models/loras/anima/Ram - Anima.safetensors",
            "anima_sajuna.safetensors": "models/loras/anima/Sajuna - Anima.safetensors",
            "anima_eris_s3.safetensors": "models/loras/anima/Eris S3 - Anima.safetensors",
            "anima_marian_queen.safetensors": "models/loras/anima/Marian Queen - Anima.safetensors",
            "anima_marian_last_affection2.safetensors": "models/loras/anima/Marian Last Affection 2 - Anima.safetensors",
            "anima_sylphie_s3.safetensors": "models/loras/anima/Sylphie S3 - Anima.safetensors",
            "anima_redhood_nonsense_red.safetensors": "models/loras/anima/Red Hood Nonsense Red - Anima.safetensors",
            "anima_privaty_maid.safetensors": "models/loras/anima/Privaty Maid - Anima.safetensors",
            "anima_marian_queen2.safetensors": "models/loras/anima/Marian Queen 2 - Anima.safetensors",
            "anima_marian_queen3.safetensors": "models/loras/anima/Marian Queen 3 - Anima.safetensors",
            "anima_kisaki.safetensors": "models/loras/anima/Kisaki - Anima.safetensors",
            "anima_lion_alleyway.safetensors": "models/loras/anima/Lion Alleyway - Anima.safetensors",
            "anima_sora_spring_flight.safetensors": "models/loras/anima/Sora Spring Flight - Anima.safetensors",
            "xipaearly2026_AnimaB_v01-1.safetensors": "models/loras/anima_style/Xipa Early 2026 - AnimaB v01-1.safetensors",
            "anima_snowwhite2.safetensors": "models/loras/anima/Snow White 2 - Anima.safetensors",
            "anima_alice_marchen_dream.safetensors": "models/loras/anima/Alice Marchen Dream - Anima.safetensors",
            "anima_cure_white_honoka.safetensors": "models/loras/anima/Cure White Honoka - Anima.safetensors",
            "anima_smile_precure.safetensors": "models/loras/anima/Smile Precure - Anima.safetensors",
            "anima_leviathan.safetensors": "models/loras/anima/Leviathan - Anima.safetensors",
            "anima_bready_santa_stollen_v3.safetensors": "models/loras/anima/Bready Santa Stollen - Anima v3.safetensors",
            "anima_maxwell_chief_researcher.safetensors": "models/loras/anima/Maxwell Chief Researcher - Anima.safetensors",
            "anima_dorothy_goddess_dress2.safetensors": "models/loras/anima/Dorothy Goddess Dress - Anima v2.safetensors",
            "anima_quiry_blind_rudolph-Copy1.safetensors": "models/loras/anima/Quiry Blind Rudolph - Anima.safetensors",
            "anima_quiry_blind_rudolph_v2.safetensors": "models/loras/anima/Quiry Blind Rudolph - Anima v2.safetensors",
            "anima_alice_zzz.safetensors": "models/loras/anima/Alice ZZZ - Anima.safetensors",
            "anima_remielle.safetensors": "models/loras/anima/Remielle - Anima.safetensors",
            "anima_fionie.safetensors": "models/loras/anima/Fionie - Anima.safetensors",
            "anima_miyabi.safetensors": "models/loras/anima/Miyabi - Anima.safetensors",
            "ntrmix_style_anima_b1_v1.safetensors": "models/loras/style/NTRMix Style - Anima b1 v1.safetensors",
            "anima-base-1-flat-color-v3.safetensors": "models/loras/style/anima-base-1-flat-color-v3.safetensors",
        }

        for filename, path in expected.items():
            with self.subTest(filename=filename):
                url = f"https://huggingface.co/uwgm/nikke-loras/resolve/main/{filename}"
                matches = [model for model in models if model.get("url") == url]
                self.assertEqual(len(matches), 1)
                model = matches[0]
                self.assertEqual(model["path"], path)
                self.assertTrue(model["enabled"])
                self.assertFalse(model["required"])
                self.assertEqual(model["headers"]["Authorization"], "Bearer ${HF_TOKEN}")

        original_rapunzel = "models/loras/anima/Rapunzel - Anima.safetensors"
        self.assertTrue(any(model["path"] == original_rapunzel and model["enabled"] for model in models))
        self.assertTrue(all(original_rapunzel not in model.get("legacy_paths", []) for model in models))
        paths = [model["path"] for model in models]
        self.assertEqual(len(paths), len(set(paths)))

    def test_only_selected_loras_download_automatically(self):
        models = json.loads(MANIFEST.read_text(encoding="utf-8"))["models"]
        auto_loras = {model["name"] for model in models if model["path"].startswith("models/loras/")}

        self.assertEqual(
            auto_loras,
            {
                "Qwen Image Union Control LoRA (Canny / depth / pose)",
                "Anima Turbo LoRA v0.2 (speed / step-reduction)",
                "Skin Texture Detail LoRA",
                "Pixel Art Anima LoRA v2.1 (triggers: pixel art, pix_merge)",
                "Pixel Art r9e3 c4 Anima LoRA",
                "Xipa Early 2026 AnimaB v01-1 LoRA",
                "3DCGstyle DAAAA style LoRA",
                "Flat Color Anima LoRA v3",
                "Old Maxwell Anima LoRA (trigger: oldmaxwell)",
                "Marciana Anima LoRA (3) (trigger: m4rciana)",
                "Marciana Marine Study Anima LoRA",
                "Rapunzel Anima LoRA (trigger: r4punz3l)",
                "Rapunzel 2 Anima LoRA",
                "Scarlet Black Shadow Anima LoRA",
                "Scarlet Goddeath Anima LoRA",
                "Liberalio Anima LoRA",
                "Kotegawa Yui Anima LoRA",
                "Orihime Inoue Anima LoRA v2",
                "Maid Cinderella Anima LoRA",
                "Riruka Anima LoRA",
                "Kaguya 2D Anima LoRA",
                "Yukino S3 Anima LoRA",
                "Yui Yuigahama S3 Anima LoRA",
                "Rangiku TYBW Anima LoRA",
                "Kaoruko Waguri Anima LoRA",
                "Kotobuki Hisako Anima LoRA v2",
                "Subaru Hoshina Anima LoRA",
                "Yoruichi TYBW Anima LoRA",
                "Arisu Terui Anima LoRA",
                "Emilia Anima LoRA",
                "Nayuta Anima LoRA v2",
                "Michinoku Komaro Anima LoRA v2",
                "Cinderella Glass Courtesy Anima LoRA",
                "Cinderella Glass Courtesy 2 Anima LoRA",
                "Lillie Anima LoRA",
                "Momo Anima LoRA",
                "Red Shoes Anima LoRA",
                "Anis Star 4 Anima LoRA",
                "Anis Star 5 Anima LoRA",
                "Elesa Anima LoRA",
                "Serena Anima LoRA",
                "Chisato Anima LoRA",
                "Takina Anima LoRA",
                "Marin Anima LoRA",
                "Marin Cosplay Anima LoRA",
                "Penkun Anima LoRA",
                "Ram Anima LoRA",
                "Sajuna Anima LoRA",
                "Eris S3 Anima LoRA",
                "Marian Queen Anima LoRA",
                "Marian Last Affection 2 Anima LoRA",
                "Sylphie S3 Anima LoRA",
                "Marian Queen 2 Anima LoRA",
                "Marian Queen 3 Anima LoRA",
                "Kisaki Anima LoRA",
                "Lion Alleyway Anima LoRA",
                "Sora Spring Flight Anima LoRA",
                "Alice ZZZ Anima LoRA",
                "Alice Marchen Dream Anima LoRA",
                "Cure White Honoka Anima LoRA",
                "Smile Precure Anima LoRA",
                "Leviathan Anima LoRA",
                "Bready Santa Stollen Anima LoRA v3",
                "Quiry Blind Rudolph Anima LoRA",
                "Quiry Blind Rudolph Anima LoRA v2",
                "Remielle Anima LoRA",
                "Fionie Anima LoRA",
                "Miyabi Anima LoRA",
                "NTRMix Anima style LoRA b1 v1",
                "Flora Anima LoRA",
                "Red Hood Anima LoRA (trigger: r3dh00d)",
                "Red Hood Nonsense Red Anima LoRA",
                "Mint Anima LoRA (trigger: m1nt)",
                "Swimsuit Rapi Anima LoRA (trigger: swimsuitrapi)",
                "Swimsuit Elegg Anima LoRA (trigger: swimsuitelegg)",
                "Elegg Anima LoRA (trigger: elegg)",
                "Noir Anima LoRA (trigger: n0ir)",
                "Anis Star 3 Anima LoRA (trigger: an1sstar3)",
                "Rapi Anima LoRA v2",
                "Prika Anima LoRA (trigger: pr1ka)",
                "Siren Anima LoRA (trigger: s1ren)",
                "Cinderella Anima LoRA (trigger: c1nde)",
                "White Cinderella Anima LoRA (trigger: whitecinderella)",
                "Mast Romantic Maid Anima LoRA",
                "Maxwell Chief Researcher Anima LoRA",
                "Moran Anima LoRA (trigger: m0ran)",
                "Laplace Anima LoRA (trigger: l4place)",
                "Marciana Anima LoRA (trigger: m4rciana)",
                "Snow White Anima LoRA (trigger: sn0white)",
                "Snow White 2 Anima LoRA",
                "Blanc Anima LoRA (trigger: bl4nc)",
                "Privaty Anima LoRA (trigger: pr1vaty)",
                "Privaty Maid Anima LoRA",
                "Label Anima LoRA (trigger: l4bel)",
                "Ark Ranger Black Anima LoRA (trigger: 4rkblack)",
                "Little Mermaid Anima LoRA (trigger: l1m3rma1d)",
                "Arcana Fortune Mate Anima LoRA",
                "Dorothy Anima LoRA",
                "Dorothy Goddess Dress Anima LoRA v2",
                "Little Mermaid Shell Princess Anima LoRA",
                "Ain Anima LoRA (trigger: 41n)",
                "Bikini Cinderella Anima LoRA (trigger: b1k1c1nde)",
                "Laplace 2 Anima LoRA (trigger: l4pl4ce2)",
                "Phantom Anima LoRA (trigger: ph4nt0m)",
                "Guilty Anima LoRA",
                "Sin Anima LoRA",
            },
        )

    def test_marian_last_affection_2_replaces_original_and_preserves_queen_variants(self):
        models = json.loads(MANIFEST.read_text(encoding="utf-8"))["models"]
        on_demand = json.loads(ON_DEMAND.read_text(encoding="utf-8"))["models"]
        replacement = next(model for model in models if model["name"] == "Marian Last Affection 2 Anima LoRA")
        old_paths = {
            "models/loras/anima/Marian Last Affection - Anima.safetensors",
            "models/loras/anima/anima_marian_last_affection.safetensors",
        }
        preserved = {
            "models/loras/anima/Marian Queen - Anima.safetensors",
            "models/loras/anima/Marian Queen 2 - Anima.safetensors",
            "models/loras/anima/Marian Queen 3 - Anima.safetensors",
        }

        self.assertEqual(set(replacement["legacy_paths"]), old_paths)
        self.assertNotIn(replacement["path"], old_paths)
        self.assertTrue(preserved <= {model["path"] for model in models if model["enabled"]})
        for model in models + on_demand:
            self.assertNotIn(model["path"], old_paths)
            self.assertNotEqual(
                model["url"],
                "https://huggingface.co/uwgm/nikke-loras/resolve/main/anima_marian_last_affection.safetensors",
            )
            self.assertTrue(preserved.isdisjoint(model.get("legacy_paths", [])))

    def test_mast_romantic_maid_replaces_original_without_reusing_its_cached_path(self):
        models = json.loads(MANIFEST.read_text(encoding="utf-8"))["models"]
        on_demand = json.loads(ON_DEMAND.read_text(encoding="utf-8"))["models"]
        replacement = next(model for model in models if model["name"] == "Mast Romantic Maid Anima LoRA")
        old_paths = {
            "models/loras/anima/Mast - Anima.safetensors",
            "models/loras/anima/anima_mast.safetensors",
        }

        self.assertEqual(set(replacement["legacy_paths"]), old_paths)
        self.assertNotIn(replacement["path"], old_paths)
        for model in models + on_demand:
            self.assertNotIn(model["path"], old_paths)
            self.assertNotEqual(
                model["url"],
                "https://huggingface.co/uwgm/nikke-loras/resolve/main/anima_mast.safetensors",
            )

    def test_orihime_v2_replaces_v1_without_reusing_its_cached_path(self):
        models = json.loads(MANIFEST.read_text(encoding="utf-8"))["models"]
        on_demand = json.loads(ON_DEMAND.read_text(encoding="utf-8"))["models"]
        replacement = next(model for model in models if model["name"] == "Orihime Inoue Anima LoRA v2")
        old_paths = {
            "models/loras/anima/Orihime Inoue - Anima.safetensors",
            "models/loras/anima/anima_inoueorihime.safetensors",
        }

        self.assertEqual(set(replacement["legacy_paths"]), old_paths)
        self.assertNotIn(replacement["path"], old_paths)
        for model in models + on_demand:
            self.assertNotIn(model["path"], old_paths)
            self.assertNotEqual(
                model["url"],
                "https://huggingface.co/uwgm/nikke-loras/resolve/main/anima_inoueorihime.safetensors",
            )

    def test_nayuta_v2_replaces_v1_without_reusing_its_cached_path(self):
        models = json.loads(MANIFEST.read_text(encoding="utf-8"))["models"]
        on_demand = json.loads(ON_DEMAND.read_text(encoding="utf-8"))["models"]
        replacement = next(model for model in models if model["name"] == "Nayuta Anima LoRA v2")
        old_paths = {
            "models/loras/anima/Nayuta - Anima.safetensors",
            "models/loras/anima/anima_nayuta.safetensors",
        }

        self.assertEqual(set(replacement["legacy_paths"]), old_paths)
        self.assertNotIn(replacement["path"], old_paths)
        for model in models + on_demand:
            self.assertNotIn(model["path"], old_paths)
            self.assertNotEqual(
                model["url"],
                "https://huggingface.co/uwgm/nikke-loras/resolve/main/anima_nayuta.safetensors",
            )

    def test_startup_replacements_preserve_other_character_variants(self):
        models = json.loads(MANIFEST.read_text(encoding="utf-8"))["models"]
        entries = models + json.loads(ON_DEMAND.read_text(encoding="utf-8"))["models"]
        paths = {entry["path"] for entry in entries}
        urls = {entry["url"] for entry in entries}
        prefix = "https://huggingface.co/uwgm/nikke-loras/resolve/main/"
        for replacement, original, label in (
            ("anima_bready_santa_stollen_v3", "anima_bready_santa_stollen", "Bready Santa Stollen"),
            ("anima_maxwell_chief_researcher", "anima_maxwell", "Maxwell"),
            ("anima_dorothy_goddess_dress2", "anima_dorothy_goddess_dress", "Dorothy Goddess Dress"),
        ):
            with self.subTest(replacement=replacement):
                model = next(m for m in models if m["url"] == f"{prefix}{replacement}.safetensors")
                legacy = {f"models/loras/anima/{name}.safetensors" for name in (original, f"{label} - Anima")}
                self.assertEqual(set(model["legacy_paths"]), legacy)
                self.assertTrue(legacy.isdisjoint(paths))
                self.assertNotIn(f"{prefix}{original}.safetensors", urls)

        for label, source in (("Old Maxwell", "anima_oldmaxwell"), ("Dorothy", "anima_dorothy")):
            with self.subTest(preserved=label):
                path = f"models/loras/anima/{label} - Anima.safetensors"
                preserved = next(m for m in models if m["path"] == path)
                self.assertTrue(preserved["enabled"])
                self.assertEqual(preserved["url"], f"{prefix}{source}.safetensors")
                self.assertTrue(all(path not in m.get("legacy_paths", []) for m in entries))

    def test_rapi_v2_replaces_original_and_preserves_swimsuit_rapi(self):
        models = json.loads(MANIFEST.read_text(encoding="utf-8"))["models"]
        on_demand = json.loads(ON_DEMAND.read_text(encoding="utf-8"))["models"]
        replacement = next(model for model in models if model["name"] == "Rapi Anima LoRA v2")
        old_paths = {
            "models/loras/anima/Rapi - Anima.safetensors",
            "models/loras/anima/anima_rapi.safetensors",
        }
        swimsuit_path = "models/loras/anima/Swimsuit Rapi - Anima.safetensors"
        swimsuit = next(model for model in models if model["path"] == swimsuit_path)

        self.assertEqual(set(replacement["legacy_paths"]), old_paths)
        self.assertNotIn(replacement["path"], old_paths)
        self.assertTrue(swimsuit["enabled"])
        self.assertEqual(
            swimsuit["url"],
            "https://huggingface.co/uwgm/nikke-loras/resolve/main/anima_swimsuitrapi.safetensors",
        )
        for model in models + on_demand:
            self.assertNotIn(model["path"], old_paths)
            self.assertNotIn(swimsuit_path, model.get("legacy_paths", []))
            self.assertNotEqual(
                model["url"],
                "https://huggingface.co/uwgm/nikke-loras/resolve/main/anima_rapi.safetensors",
            )

    def test_new_cinderella_and_lillie_preserve_existing_variants(self):
        models = json.loads(MANIFEST.read_text(encoding="utf-8"))["models"]
        on_demand = json.loads(ON_DEMAND.read_text(encoding="utf-8"))["models"]
        preserved = {
            "models/loras/anima/Cinderella - Anima.safetensors",
            "models/loras/anima/Bikini Cinderella - Anima.safetensors",
            "models/loras/anima/White Cinderella - Anima.safetensors",
            "models/loras/anima/Maid Cinderella - Anima.safetensors",
            "models/loras/anima/Cinderella Glass Courtesy - Anima.safetensors",
            "models/loras/anima/Cinderella Glass Courtesy 2 - Anima.safetensors",
            "models/loras/anima/LilliePokemon_AnimaBaseV10_byKonan.safetensors",
        }
        entries = models + on_demand
        enabled_paths = {model["path"] for model in entries if model["enabled"]}
        self.assertTrue(preserved <= enabled_paths)
        for model in entries:
            self.assertTrue(preserved.isdisjoint(model.get("legacy_paths", [])))

    def test_anis_keeps_only_star_3_4_5_and_cleans_retired_versions_after_download(self):
        models = json.loads(MANIFEST.read_text(encoding="utf-8"))["models"]
        on_demand = json.loads(ON_DEMAND.read_text(encoding="utf-8"))["models"]
        preserved = {
            "models/loras/anima/Anis Star 3 - Anima.safetensors",
            "models/loras/anima/Anis Star 4 - Anima.safetensors",
            "models/loras/anima/Anis Star 5 - Anima.safetensors",
        }
        anis_paths = {
            model["path"] for model in models
            if model["enabled"] and model["name"].startswith("Anis ")
        }
        self.assertEqual(anis_paths, preserved)
        retired = {
            "models/loras/anima/Anis - Anima.safetensors",
            "models/loras/anima/anima_anis.safetensors",
            "models/loras/anima/Anis Star - Anima v2.safetensors",
            "models/loras/anima/anima_anisstar_v2.safetensors",
            "models/loras/anima/anima_anisstar (2).safetensors",
        }
        replacement = next(model for model in models if model["name"] == "Anis Star 5 Anima LoRA")
        self.assertEqual(set(replacement["legacy_paths"]), retired)
        for model in models + on_demand:
            self.assertTrue(preserved.isdisjoint(model.get("legacy_paths", [])))
            self.assertNotIn(model["path"], retired)
            self.assertNotIn(
                model["url"],
                {
                    "https://huggingface.co/uwgm/nikke-loras/resolve/main/anima_anis.safetensors",
                    "https://huggingface.co/uwgm/nikke-loras/resolve/main/anima_anisstar%20(2).safetensors",
                },
            )

    def test_v2_character_loras_keep_original_on_demand_loras(self):
        models = json.loads(MANIFEST.read_text(encoding="utf-8"))["models"]
        on_demand = json.loads(ON_DEMAND.read_text(encoding="utf-8"))["models"]
        originals = {
            "models/loras/anima/Kotobuki Hisako - Anima.safetensors": "anima_kotobukihisako.safetensors",
            "models/loras/anima/Michinoku Komaro - Anima.safetensors": "anima_michinokukomaro.safetensors",
        }

        for original_path, filename in originals.items():
            with self.subTest(path=original_path):
                original = next(model for model in on_demand if model["path"] == original_path)
                self.assertTrue(original["enabled"])
                self.assertEqual(
                    original["url"],
                    f"https://huggingface.co/uwgm/nikke-loras/resolve/main/{filename}",
                )
                for model in models + on_demand:
                    self.assertNotIn(original_path, model.get("legacy_paths", []))

    def test_other_loras_are_kept_in_the_on_demand_catalog(self):
        base = json.loads(MANIFEST.read_text(encoding="utf-8"))["models"]
        on_demand = json.loads(ON_DEMAND.read_text(encoding="utf-8"))["models"]
        base_paths = {model["path"] for model in base}
        on_demand_paths = {model["path"] for model in on_demand}

        self.assertEqual(len(on_demand), 13)
        self.assertTrue(all(path.startswith("models/loras/") for path in on_demand_paths))
        self.assertTrue(base_paths.isdisjoint(on_demand_paths))
        for moved_path in (
            "models/loras/anima/Mint - Anima.safetensors",
            "models/loras/anima/Swimsuit Rapi - Anima.safetensors",
            "models/loras/anima/Swimsuit Elegg - Anima.safetensors",
            "models/loras/anima_style/Pixel Art - Anima v2.1.safetensors",
        ):
            self.assertIn(moved_path, base_paths)
            self.assertNotIn(moved_path, on_demand_paths)
        self.assertEqual(
            on_demand_paths,
            {
                "models/loras/anima/Eris - Anima.safetensors",
                "models/loras/anima/Kotobuki Hisako - Anima.safetensors",
                "models/loras/anima/Michinoku Komaro - Anima.safetensors",
                "models/loras/anima/There's No Way I Can Have a Lover - Anima.safetensors",
                "models/loras/anima/Watajisai - Anima v1.safetensors",
                "models/loras/anima/T-Rex Studio Style - Anima v1.safetensors",
                "models/loras/anima/Togawagatame - Anima v1.safetensors",
                "models/loras/anima_pose/01 BallsDeep - Anima v1.safetensors",
                "models/loras/anima_pose/02 SuperPosition SexPose - Anima.safetensors",
                "models/loras/anima_pose/03 Female POV - Anima.safetensors",
                "models/loras/anima/LilliePokemon_AnimaBaseV10_byKonan.safetensors",
                "models/loras/anima/Tsurumaki Mizuka and Kawasumi Ouka - Anima v1.safetensors",
                "models/loras/anima_style/3D Animated Realistic Style - Anima.safetensors",
            },
        )

    def test_civitai_downloads_use_authenticated_signed_url_resolution(self):
        models = (
            json.loads(MANIFEST.read_text(encoding="utf-8"))["models"]
            + json.loads(ON_DEMAND.read_text(encoding="utf-8"))["models"]
        )
        by_path = {model["path"]: model for model in models}

        for path in (
            "models/diffusion_models/KPY3DMIXV2.safetensors",
            "models/loras/anima_style/3D Animated Realistic Style - Anima.safetensors",
            "models/loras/anima_style/Pixel Art - Anima v2.1.safetensors",
        ):
            model = by_path[path]
            self.assertEqual(
                model["headers"]["Authorization"],
                "Bearer ${CIVITAI_TOKEN}",
            )
            self.assertEqual(model["requires_env"], ["CIVITAI_TOKEN"])
            self.assertEqual(len(model["sha256"]), 64)

    def test_pixel_art_r9e3_c4_downloads_from_hugging_face(self):
        models = json.loads(MANIFEST.read_text(encoding="utf-8"))["models"]
        path = "models/loras/anima_style/Pixel Art r9e3 c4 - Anima.safetensors"
        matches = [model for model in models if model["path"] == path]

        self.assertEqual(len(matches), 1)
        model = matches[0]
        self.assertTrue(model["enabled"])
        self.assertFalse(model["required"])
        self.assertEqual(
            model["url"],
            "https://huggingface.co/uwgm/illustrious/resolve/main/Pixel%20Art%20r9e3%20c4.safetensors",
        )
        self.assertEqual(model["headers"]["Authorization"], "Bearer ${HF_TOKEN}")

    def test_civitai_startup_downloads_are_kpy_and_pixel_art(self):
        models = json.loads(MANIFEST.read_text(encoding="utf-8"))["models"]
        civitai = [
            model for model in models
            if model.get("enabled", True)
            and urlsplit(model["url"]).hostname in ("civitai.com", "civitai.red")
        ]
        self.assertEqual(len(civitai), 2)
        by_path = {model["path"]: model for model in civitai}
        kpy = by_path["models/diffusion_models/KPY3DMIXV2.safetensors"]
        self.assertEqual(kpy["url"], "https://civitai.red/api/download/models/3481462?fileId=3388249")
        self.assertFalse(kpy["required"])
        self.assertEqual(kpy["sha256"], "3c9ce84837bdcbc514b850fb1c4d05012e40f1619ed1ef34d10903d4edfca3fb")
        pixel = by_path["models/loras/anima_style/Pixel Art - Anima v2.1.safetensors"]
        self.assertEqual(pixel["url"], "https://civitai.red/api/download/models/2952565?fileId=2831870")
        self.assertFalse(pixel["required"])
        self.assertEqual(pixel["sha256"], "6736b6f754a8b50d6e3c867c6f76c63873cda0ba5457ef40b01f4260ffe40d82")

    def test_retired_checkpoints_are_cleaned_from_existing_storage(self):
        models = json.loads(MANIFEST.read_text(encoding="utf-8"))["models"]
        wai = next(model for model in models if model["name"] == "WAI-ANIMA checkpoint v1.0")

        self.assertIn(
            "models/diffusion_models/BASBetterAnimeStyleAnimaBase_baseV10.safetensors",
            wai["legacy_paths"],
        )
        self.assertIn(
            "models/diffusion_models/Miaomiao 3D Harem - Anima LH 3D 1.0.safetensors",
            wai["legacy_paths"],
        )
        self.assertIn(
            "models/diffusion_models/Miaomiao Harem Ani 2.5D - v1.0.safetensors",
            wai["legacy_paths"],
        )
        self.assertNotIn(
            "models/diffusion_models/nova3DCGAM_v10.safetensors",
            wai["legacy_paths"],
        )
        self.assertIn(
            "models/diffusion_models/Diving - Anima v40.safetensors",
            wai["legacy_paths"],
        )


if __name__ == "__main__":
    unittest.main()
