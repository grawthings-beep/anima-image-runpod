"""Derive the opt-in interactive NIKKE workflow without rewriting the batch graph."""

import importlib.util
import json
import uuid
from graphlib import TopologicalSorter

from build_negpip_graphs import Graph, NAMESPACE, ROOT

DIRECTORY = ROOT / "workflows/graphs"
FILENAME = "anima_candidate_review_hiresfix.json"


def build():
    spec = importlib.util.spec_from_file_location("review", ROOT / "custom_nodes/ComfyUI-AnimaReview/__init__.py")
    review = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(review)
    g = Graph(json.loads((DIRECTORY / "anima_negpip_latent_2pass.json").read_text(encoding="utf-8")))
    g.remove([9, 15])
    graph_id = str(uuid.uuid5(NAMESPACE, FILENAME))
    plan = g.add("AnimaCandidatePlan", "候補設定: 共通プロンプト / カット (空行区切り)",
                 [review.COMMON, review.SHOTS, 2, "random", 42], outputs=zip(
                     review.AnimaCandidatePlan.RETURN_NAMES, review.AnimaCandidatePlan.RETURN_TYPES))
    small = g.add("ImageScaleBy", "一覧用サムネイルのみ縮小", ["area", 0.5],
                  [("image", "IMAGE")], [("IMAGE", "IMAGE")])
    batch = g.add("Batch from Image List", "候補をひとつの一覧に", [], [("images", "IMAGE")], [("image", "IMAGE")])
    gallery = g.add("Image Filter", "候補一覧: 不採用 / 採用を選ぶ",
                    # Frontend widget order is required first (including hidden graph_id), then optional.
                    [900, "send none", graph_id, "候補を確認して仕上げる枚数を確定",
                     "", "", "", 0, "", 1, "ding.mp3"],
                    [("images", "IMAGE"), ("latents", "LATENT"), ("masks", "MASK")],
                    [("images", "IMAGE"), ("latents", "LATENT"), ("masks", "MASK"),
                     ("extra1", "STRING"), ("extra2", "STRING"), ("extra3", "STRING"), ("indexes", "STRING")])
    g.node(gallery)["properties"]["anima_candidate_review"] = True
    pick = g.add("AnimaReviewSelection", "採用した元latent・プロンプト・seed", [],
                 [(k, v[0]) for k, v in review.AnimaReviewSelection.INPUT_TYPES()["required"].items()],
                 zip(review.AnimaReviewSelection.RETURN_NAMES, review.AnimaReviewSelection.RETURN_TYPES))
    for src, slot, dst, field in [
        (plan, 0, 4, "text"), (plan, 1, 7, "seed"),
        (8, 0, small, "image"), (small, 0, batch, "images"), (batch, 0, gallery, "images"),
        (gallery, 6, pick, "indexes"), (7, 0, pick, "latent"), (4, 0, pick, "positive"),
        (plan, 1, pick, "first_seed"), (plan, 2, pick, "candidate_id"),
        (pick, 0, 10, "samples"), (pick, 1, 11, "positive"), (pick, 2, 11, "seed"),
        (pick, 3, 13, "file_stems"), (pick, 4, 13, "archive_name"), (pick, 3, 20, "filename_prefix"),
    ]:
        g.connect(src, slot, dst, field)
    # One thumbnail must always correspond to exactly one prompt and one original latent.
    g.connect(plan, 3, 6, "batch_size", "INT", widget=True)
    g.node(6)["title"] = "1パス目のサイズ (解像度ノードで指定)"
    g.node(4)["title"] = "候補別 positive"
    g.node(5)["title"] = "共通 negative"
    g.node(20)["title"] = "選択した仕上がり PNG"
    g.node(13)["title"] = "選択した仕上がり ZIP"
    g.rebuild()
    # Positions leave room for the two text areas and for final image previews.
    columns = [
        (30, 360, [(1, 140), (2, 130), (3, 100), (21, 125)]),
        (450, 360, [(17, 135), (18, 135), (19, 135), (16, 130)]),
        (930, 455, [(plan, 450), (5, 220)]),
        (1450, 345, [(4, 180), (6, 140), (7, 320), (8, 100)]),
        (1920, 395, [(small, 120), (batch, 95), (gallery, 355), (pick, 185)]),
        (2440, 365, [(10, 125), (11, 320), (12, 100)]),
        (2870, 400, [(20, 400), (13, 165)]),
    ]
    for x, width, rows in columns:
        y = 110
        for node_id, height in rows:
            g.node(node_id).update(pos=[x, y], size=[width, height])
            y += height + 65
    order = TopologicalSorter({n["id"]: [s for _, s, _, t, _, _ in g.w["links"] if t == n["id"]]
                               for n in g.w["nodes"]})
    for i, node_id in enumerate(order.static_order()):
        g.node(node_id)["order"] = i
    groups = [(0, 840, "1. モデル / LoRA / 解像度"), (900, 925, "2. カット・候補数 / 1パス目"),
              (1890, 465, "3. 候補一覧 / 選択"), (2410, 900, "4. 採用分だけアップスケール / 保存")]
    g.w.update(id=graph_id, groups=[{"id": i, "title": title, "bounding": [x, 15, w, 1060],
                                     "color": "#39566b", "font_size": 24, "flags": {}}
                                    for i, (x, w, title) in enumerate(groups, 1)],
               extra={"linearMode": False, "frontendVersion": "1.54.8"}, last_node_id=pick,
               last_link_id=max(link[0] for link in g.w["links"]))
    return g.w


if __name__ == "__main__":
    (DIRECTORY / FILENAME).write_text(json.dumps(build(), ensure_ascii=False, indent=2) + "\n",
                                     encoding="utf-8", newline="\n")
