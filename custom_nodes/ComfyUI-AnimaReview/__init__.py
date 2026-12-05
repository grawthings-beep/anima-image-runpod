"""Keep the candidate gallery, original latents and shot conditioning in lockstep."""

import re
import secrets

SEED_SPACE = 1 << 50  # Safely representable in the frontend and PNG filenames.
MAX_CANDIDATES = 16
COMMON = "masterpiece, best quality, 1girl, detailed anime illustration"
SHOTS = ("wide shot, walking through a research laboratory, side view, rows of workbenches\n\n"
         "close-up, looking up from a microscope, three-quarter view, soft window light")


class AnimaCandidatePlan:
    CATEGORY = "Anima/review"
    FUNCTION = "expand"
    RETURN_TYPES = ("STRING", "INT", "STRING", "INT")
    RETURN_NAMES = ("positive_prompt", "first_seed", "candidate_id", "one_image")
    OUTPUT_IS_LIST = (True, True, True, False)

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "common_prompt": ("STRING", {"multiline": True, "default": COMMON}),
            "shots": ("STRING", {"multiline": True, "default": SHOTS}),
            "per_shot": ("INT", {"default": 2, "min": 1, "max": 8}),
            "seed_mode": (["random", "fixed"],),
            "fixed_seed": ("INT", {"default": 42, "min": 0, "max": SEED_SPACE - 1,
                                   "control_after_generate": False}),
        }}

    @classmethod
    def IS_CHANGED(cls, seed_mode, **kwargs):
        return float("nan") if seed_mode == "random" else seed_mode

    def expand(self, common_prompt, shots, per_shot, seed_mode, fixed_seed):
        common = common_prompt.strip()
        scenes = [s.strip() for s in re.split(r"\n\s*\n", shots.replace("\r\n", "\n").strip()) if s.strip()] or [""]
        if not (common or any(scenes)):
            raise ValueError("Enter a common prompt or at least one shot.")
        if not (1 <= per_shot <= 8 and len(scenes) * per_shot <= MAX_CANDIDATES):
            raise ValueError(f"Use 1-8 candidates per shot and at most {MAX_CANDIDATES} per review.")
        base = secrets.randbelow(SEED_SPACE) if seed_mode == "random" else fixed_seed
        prompts, seeds, labels = [], [], []
        for scene, shot in enumerate(scenes, 1):
            for variant in range(1, per_shot + 1):
                prompts.append(", ".join(part for part in (common, shot) if part))
                seeds.append((base + 2 * len(seeds)) % SEED_SPACE)
                labels.append(f"s{scene:02d}_c{variant:02d}")
        return prompts, seeds, labels, 1


class AnimaReviewSelection:
    CATEGORY = "Anima/review"
    FUNCTION = "select"
    INPUT_IS_LIST = True
    RETURN_TYPES = ("LATENT", "CONDITIONING", "INT", "STRING", "STRING")
    RETURN_NAMES = ("latent", "positive", "second_seed", "file_stem", "archive_name")
    OUTPUT_IS_LIST = (True, True, True, True, False)

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "indexes": ("STRING", {"forceInput": True}), "latent": ("LATENT",),
            "positive": ("CONDITIONING",), "first_seed": ("INT", {"forceInput": True}),
            "candidate_id": ("STRING", {"forceInput": True}),
        }}

    def select(self, indexes, latent, positive, first_seed, candidate_id):
        count = len(latent)
        if not count or any(len(x) != count for x in (positive, first_seed, candidate_id)):
            raise ValueError("Gallery and candidate lists must have matching lengths.")
        if len(indexes) != 1 or not re.fullmatch(r"\s*\d+(?:\s*,\s*\d+)*\s*", indexes[0]):
            raise ValueError("Select at least one candidate in the gallery.")
        picks = [int(i) for i in indexes[0].split(",")]
        if len(set(picks)) != len(picks) or max(picks) >= count:
            raise ValueError("Invalid or duplicate gallery index.")
        return ([latent[i] for i in picks], [positive[i] for i in picks],
                [(first_seed[i] + 1) % SEED_SPACE for i in picks],
                [f"Anima_review_{candidate_id[i]}_seed_{first_seed[i]}" for i in picks],
                f"Anima_review_picks_{first_seed[0]}")


NODE_CLASS_MAPPINGS = {cls.__name__: cls for cls in (AnimaCandidatePlan, AnimaReviewSelection)}
