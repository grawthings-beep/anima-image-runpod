import importlib.util
import json
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_candidate_review as builder

spec = importlib.util.spec_from_file_location("review", ROOT / "custom_nodes/ComfyUI-AnimaReview/__init__.py")
review = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)


class CandidateReviewTests(unittest.TestCase):
    def test_new_queue_randomizes_once_but_fixed_can_replay_any_candidate(self):
        node = review.AnimaCandidatePlan()
        with patch.object(review.secrets, "randbelow", side_effect=[200, 500]) as random:
            prompts, seeds, labels, one = node.expand("common", "wide\r\n \r\nclose", 2, "random", 0)
            other = node.expand("common", "wide\n\nclose", 2, "random", 0)
        self.assertEqual(random.call_count, 2)
        self.assertEqual(prompts, ["common, wide"] * 2 + ["common, close"] * 2)
        self.assertEqual((seeds, labels, one), ([200, 202, 204, 206], ["s01_c01", "s01_c02", "s02_c01", "s02_c02"], 1))
        self.assertEqual(other[1], [500, 502, 504, 506])
        self.assertEqual(node.expand("common", "close", 1, "fixed", 204)[:2], ([prompts[2]], [seeds[2]]))
        self.assertTrue(math.isnan(node.IS_CHANGED("random")))
        self.assertEqual(node.IS_CHANGED("fixed"), node.IS_CHANGED("fixed"))

    def test_bounds_and_common_only(self):
        node = review.AnimaCandidatePlan()
        self.assertEqual(node.expand("common", "", 2, "fixed", review.SEED_SPACE - 1)[1], [review.SEED_SPACE - 1, 1])
        for common, shots, n in [("", "", 1), ("a", "", 0), ("a", "", 9), ("a", "a\n\nb\n\nc", 8)]:
            with self.assertRaises(ValueError):
                node.expand(common, shots, n, "fixed", 2)

    def test_selected_order_identity_and_reject_mismatches(self):
        node = review.AnimaReviewSelection()
        latent = [{"samples": object(), "noise_mask": object()} for _ in range(4)]
        cond = [[object()] for _ in latent]
        args = (latent, cond, [12, 14, 16, 18], ["s01_c01", "s01_c02", "s02_c01", "s02_c02"])
        out = node.select(["3, 0"], *args)
        self.assertIs(out[0][0], latent[3])
        self.assertIs(out[0][1], latent[0])
        self.assertIs(out[1][0], cond[3])
        self.assertEqual(out[2:], ([19, 13], ["Anima_review_s02_c02_seed_18", "Anima_review_s01_c01_seed_12"],
                                  "Anima_review_picks_12"))
        for bad in ([], [""], ["-1"], ["0,4"], ["2,2"], ["a"], ["0", "1"]):
            with self.assertRaises(ValueError):
                node.select(bad, *args)
        with self.assertRaises(ValueError):
            node.select(["0"], latent, cond[:1], *args[2:])

    def test_published_graph_routes_only_reviewed_originals_into_pass_two(self):
        graph = json.loads((builder.DIRECTORY / builder.FILENAME).read_text(encoding="utf-8"))
        self.assertEqual(graph, builder.build())
        nodes = {n["id"]: n for n in graph["nodes"]}
        sources = {(dst, nodes[dst]["inputs"][inp]["name"]): (src, slot)
                   for _, src, slot, dst, inp, _ in graph["links"]}
        plan, small, batch, gallery, pick = (next(n["id"] for n in nodes.values() if n["type"] == kind)
             for kind in ("AnimaCandidatePlan", "ImageScaleBy", "Batch from Image List", "Image Filter", "AnimaReviewSelection"))
        expected = {(4,"text"):(plan,0), (6,"batch_size"):(plan,3), (7,"seed"):(plan,1),
                    (small,"image"):(8,0), (batch,"images"):(small,0), (gallery,"images"):(batch,0),
                    (pick,"indexes"):(gallery,6), (pick,"latent"):(7,0), (pick,"positive"):(4,0),
                    (pick,"first_seed"):(plan,1), (pick,"candidate_id"):(plan,2),
                    (10,"samples"):(pick,0), (11,"positive"):(pick,1), (11,"seed"):(pick,2),
                    (11,"latent_image"):(10,0), (12,"samples"):(11,0), (13,"images"):(12,0),
                    (20,"images"):(12,0), (13,"file_stems"):(pick,3), (13,"archive_name"):(pick,4),
                    (20,"filename_prefix"):(pick,3)}
        self.assertEqual({key: sources[key] for key in expected}, expected)
        original = json.loads((builder.DIRECTORY / "anima_negpip_latent_2pass.json").read_text(encoding="utf-8"))
        for n in original["nodes"]:
            if n["type"] in ("UNETLoader", "KSampler", "LatentUpscaleBy", "AnimaAppLoRA", "AnimaAppResolution"):
                self.assertEqual(nodes[n["id"]]["widgets_values"], n["widgets_values"])
        self.assertEqual(nodes[gallery]["widgets_values"][1], "send none")
        self.assertTrue(nodes[gallery]["properties"]["anima_candidate_review"])
        self.assertFalse(graph["extra"]["linearMode"])
