# RunPod Anima ComfyUI

RunPod ComfyUI template for Anima / WAI-ANIMA image generation with reusable LoRA downloads.

The NIKKE image installs regular ComfyUI node graphs only. For batch prompts
and two-pass latent upscale, open `anima_negpip_latent_2pass.json` under Workflows.
The seven former App Mode presets are no longer bundled or opened automatically.
On existing volumes only byte-identical NIKKE releases in `Anima Apps/` are removed;
edited and user-created workflows are preserved. Old `INSTALL_ANIMA_APPS=1` settings
do not reinstall them. Models are downloaded into `/workspace/comfyui/models`.

## 候補を選んで仕上げる（NIKKE・通常グラフ）

Workflows → `anima_candidate_review_hiresfix.json`。全画像を自動で仕上げる従来の
`anima_negpip_latent_2pass.json` もそのまま使えます。モデル・LoRA・サンプラーの初期値は共通です。

1. **候補設定**の上段にキャラ・衣装などの共通プロンプト、下段にカット別の構図を空行区切りで入力。
   下段は空でも可。`per_shot` は各カットの候補数（1〜8、全体で最大16枚）。初期値は2カット×2枚。
2. **実行**は1回。`seed_mode=random` が初期値で、毎回新しいseedから別々の候補を生成します。
3. 一覧は毎回 **不採用を選ぶ** で開き、最初は全枚採用です。不要な画像だけタップすると「×」、もう一度タップで元に戻ります。
   **残り○枚を仕上げる** で確定。何もタップせずに確定すれば全枚、全てに×を付けて **0枚で終了** なら仕上げません。
   少数だけ採用する場合は一覧の **採用を選ぶ** に切り替え、「✓」を付けた画像だけを仕上げます。
   同じ一覧の中ではそれぞれのモードの選択を保持し、確定時に表示中のモードだけを使用します。
   残った候補の元latentとpositiveだけが1.5倍のアップスケール・2パス目・PNG/ZIP保存に進みます。
   **キャンセル** または15分の時間切れなら、どちらのモードでも仕上げは0枚です。操作中はグラフを開いたままにしてください。
4. 固定して比較するには `seed_mode=fixed`。採用PNGの名前に1パス目のseedが入ります。
   同じモデル・設定・共通文と対象カットだけで `per_shot=1` にし、その値を `fixed_seed` に入れると同じseedで再試行できます。
   2パス目は候補のseed + 1（上限で折り返し）です。

同梱の [Image Filter](https://github.com/chrisgoringe/cg-image-filter) に、この候補一覧専用の切替を追加しています。
画像が1枚でも、タップだけで送信されることはありません。他のグラフの Image Filter 設定は変更しません。
追加のモデルや環境変数は不要です。

## NegPiP at CFG 1

`anima_negpip_basic.json` and `anima_negpip_latent_2pass.json` are ordinary
node workflows. These and the ordinary LLLite/PPM graph have an
**Anima NegPiP (ON/OFF)** toggle, initially OFF. Turn it on and put negative
weights in the **positive** prompt, e.g. `(text:-0.5), (watermark:-0.5)`.
The normal negative field still has no effect at CFG 1. No extra model download
or sampler/LoRA default changes are required. See [NEGPIP.md](NEGPIP.md) for
wiring, old-ComfyUI compatibility, comparison steps, and unverified GPU behavior.

## Anima LLLite Regional ControlNet

**Ordinary graph, matching the article's inference architecture:** open
`anima_lllite_regional_ppm.json` in the regular workflow list (not Anima Apps).
It uses PreviewBridge RGB editing, KJNodes ColorToMask, real PPM Attention Couple,
and Anima LLLite with one KSampler. No LoRA hooks or App Mode bindings are used.
The four pinned node packs are bundled at image build time. See
[REGIONAL_PPM_WORKFLOW.md](REGIONAL_PPM_WORKFLOW.md) for painting, setup and limits,
including the article author's unpublished PreviewBridge patch.

The pinned LLLite node is bundled. Its public regional weights are downloaded
to `models/controlnet/` at startup with SHA-256 verification.

## Container Image

After pushing this repo to GitHub, GitHub Actions builds:

```text
ghcr.io/YOUR_GITHUB_USER/YOUR_REPO:cuda12.8
```

For your account, if the repo is named `anima-image-runpod`:

```text
ghcr.io/grawthings-beep/anima-image-runpod:cuda12.8
```

## RunPod Template

Use:

```text
Type: Pod
Compute type: Nvidia GPU
Container image: ghcr.io/grawthings-beep/anima-image-runpod:cuda12.8
Container disk: 40 GB
Volume disk: 100 GB+
Volume mount path: /workspace
Expose HTTP ports: 8188
```

Environment variables:

```text
PORT=8188
LISTEN=0.0.0.0
WORKSPACE_DIR=/workspace/comfyui
MODEL_ROOT=/workspace/comfyui
DOWNLOAD_MODELS=1
DOWNLOAD_OPTIONAL_MODELS=1
MODEL_DOWNLOAD_JOBS=4
CUDA_PREFLIGHT=1
CUDA_NORMALIZE_VISIBLE_DEVICES=1
CUDA_STARTUP_ATTEMPTS=12
CUDA_STARTUP_DELAY_SECONDS=5
INSTALL_EASY_USE=0
INSTALL_RGTHREE=0
INSTALL_CONTROLNET_AUX=0
INSTALL_OPENPOSE_EDITOR=0
INSTALL_ANIMA_REGIONAL_GRAPH=1
FIX_TORCHAUDIO_CUDA=1
RUN_DEP_CHECK=0
HF_TOKEN={{ RUNPOD_SECRET_HF_TOKEN }}
CIVITAI_TOKEN={{ RUNPOD_SECRET_CIVITAI_TOKEN }}
COMFYUI_ARGS=--reserve-vram 3
```

Keep tokens in RunPod Secrets. Do not paste raw tokens into a public template.

The default manifest downloads WAI-ANIMA, Anima Aesthetic v1.1, Nova 3D CGAM,
KPY 3D FEEL v2.0, MeMAX 6 Noob v-pred,
every bundled NIKKE character LoRA, Kotegawa Yui, Orihime Inoue v2, Riruka,
Kaguya 2D, Yukino S3, Yui Yuigahama S3, Rangiku TYBW, Kaoruko Waguri,
Kotobuki Hisako v2, Subaru Hoshina, Yoruichi TYBW, Arisu Terui, Emilia, Nayuta v2,
Michinoku Komaro v2, Lillie, Momo, Elesa, Serena, Chisato, Takina, Marin, Marin Cosplay, Penkun,
Ram, Sajuna, Eris S3, Marian Queen, Marian Last Affection 2, Marian Queen 2, Marian Queen 3,
Scarlet Goddeath, Kisaki, Lion Alleyway, Sora Spring Flight, Alice ZZZ, Remielle, Fionie,
Miyabi, Sylphie S3, Alice Marchen Dream, Snow White 2, Cure White Honoka, Smile Precure, Leviathan,
Bready Santa Stollen v3, Maxwell Chief Researcher, Old Maxwell, Dorothy Goddess Dress v2,
Quiry Blind Rudolph, Quiry Blind Rudolph v2,
Qwen Image Union Control, Anima Turbo, Skin Texture Detail, Pixel Art v2.1, Pixel Art r9e3 c4, 3DCGstyle DAAAA,
Flat Color v3, NTRMix Style b1 v1, Xipa Early 2026 AnimaB v01-1, and Anima LLLite Regional ControlNet exp v3.
The remaining non-NIKKE character, style, and pose LoRAs stay in the bundled
on-demand catalog.
KPY 3D FEEL v2.0 and Pixel Art v2.1 download at startup only when `CIVITAI_TOKEN` is set.
The separate Pixel Art r9e3 c4 Anima LoRA is fetched from Hugging Face using
`HF_TOKEN`.
Other Civitai-hosted files, including 3D Animated Realistic Style, are downloaded
only on request so their transfers cannot delay startup.
Downloads run in parallel. aria2 is preferred when available, using
`ARIA2_CONNECTIONS` and `ARIA2_SPLITS` per file, while
`MODEL_DOWNLOAD_JOBS` controls how many files download at once. Existing
manifest entries use aria2 even when their fallback method is `curl`; set
`use_aria2` to `false` only when a source does not support ranged downloads.

`CUDA_PREFLIGHT=1` verifies that PyTorch can read GPU memory before any model
downloads or optional node setup. It retries for about one minute by default,
which covers normal GPU initialization delays without repeating the expensive
startup work. If every attempt fails, fully stop and restart the Pod or choose
another GPU host.

The image is based on RunPod ComfyUI's pinned CUDA 12.8 build for RTX 50-series
support. `CUDA_NORMALIZE_VISIBLE_DEVICES=1` also repairs a stale or invalid
single-GPU visibility value before PyTorch initializes CUDA. Startup logs print
the GPU driver and PyTorch CUDA build so host-side GPU failures can be
distinguished from image compatibility problems.

The default startup does not install ControlNet Aux, OpenPose Editor, Easy-Use,
or rgthree. The bundled Anima workflows use the Anima custom node, ComfyUI
core nodes, and the pinned LLLite node, without these preprocessors.
The ordinary LLLite/PPM graph additionally uses build-time bundled Impact Pack,
KJNodes and PPM.
Set `INSTALL_CONTROLNET_AUX=1` only when you need DWPose/OpenPose/depth/canny
preprocessors, `INSTALL_OPENPOSE_EDITOR=1` only when you want the editor UI,
and `INSTALL_EASY_USE=1` or `INSTALL_RGTHREE=1` only for your own legacy
workflows that reference those nodes.

LoRA and checkpoint downloads are unaffected by those install flags.
`FIX_TORCHAUDIO_CUDA=1` repairs a TorchAudio CUDA wheel mismatch before ComfyUI
starts. Leave it enabled if logs show PyTorch and TorchAudio were compiled with
different CUDA versions.

## Model Layout

Startup downloads:

```text
/workspace/comfyui/models/controlnet/anima-lllite-regional-exp-v3.safetensors
/workspace/comfyui/models/diffusion_models/waiANIMA_v10Base10.safetensors
/workspace/comfyui/models/diffusion_models/anima-aesthetic-v1.1.safetensors
/workspace/comfyui/models/diffusion_models/nova3DCGAM_v10.safetensors
/workspace/comfyui/models/diffusion_models/KPY3DMIXV2.safetensors
/workspace/comfyui/models/checkpoints/MeMax6-noob-vpred.safetensors
/workspace/comfyui/models/text_encoders/qwen_3_06b_base.safetensors
/workspace/comfyui/models/vae/qwen_image_vae.safetensors
/workspace/comfyui/models/upscale_models/4x-AnimeSharp.pth
/workspace/comfyui/models/loras/qwen_image_union_diffsynth_lora.safetensors
/workspace/comfyui/models/loras/anima-turbo-lora-v0.2.safetensors
/workspace/comfyui/models/loras/anima/Skin Texture Detail.safetensors
/workspace/comfyui/models/loras/anima_style/Pixel Art - Anima v2.1.safetensors
/workspace/comfyui/models/loras/anima_style/Pixel Art r9e3 c4 - Anima.safetensors
/workspace/comfyui/models/loras/anima_style/Xipa Early 2026 - AnimaB v01-1.safetensors
/workspace/comfyui/models/loras/style/3DCGstyle_DAAAA.safetensors
/workspace/comfyui/models/loras/style/anima-base-1-flat-color-v3.safetensors
/workspace/comfyui/models/loras/style/NTRMix Style - Anima b1 v1.safetensors
/workspace/comfyui/models/loras/anima/Old Maxwell - Anima.safetensors
/workspace/comfyui/models/loras/anima/Marciana - Anima v3.safetensors
/workspace/comfyui/models/loras/anima/Marciana Marine Study - Anima.safetensors
/workspace/comfyui/models/loras/anima/Rapunzel - Anima.safetensors
/workspace/comfyui/models/loras/anima/Rapunzel 2 - Anima.safetensors
/workspace/comfyui/models/loras/anima/Scarlet Black Shadow - Anima.safetensors
/workspace/comfyui/models/loras/anima/Scarlet Goddeath - Anima.safetensors
/workspace/comfyui/models/loras/anima/Liberalio - Anima.safetensors
/workspace/comfyui/models/loras/anima/Kotegawa Yui - Anima.safetensors
/workspace/comfyui/models/loras/anima/Orihime Inoue - Anima v2.safetensors
/workspace/comfyui/models/loras/anima/Riruka - Anima.safetensors
/workspace/comfyui/models/loras/anima/Kaguya 2D - Anima.safetensors
/workspace/comfyui/models/loras/anima/Yukino S3 - Anima.safetensors
/workspace/comfyui/models/loras/anima/Yui Yuigahama S3 - Anima.safetensors
/workspace/comfyui/models/loras/anima/Rangiku TYBW - Anima.safetensors
/workspace/comfyui/models/loras/anima/Kaoruko Waguri - Anima.safetensors
/workspace/comfyui/models/loras/anima/Kotobuki Hisako - Anima v2.safetensors
/workspace/comfyui/models/loras/anima/Subaru Hoshina - Anima.safetensors
/workspace/comfyui/models/loras/anima/Yoruichi TYBW - Anima.safetensors
/workspace/comfyui/models/loras/anima/Arisu Terui - Anima.safetensors
/workspace/comfyui/models/loras/anima/Emilia - Anima.safetensors
/workspace/comfyui/models/loras/anima/Nayuta - Anima v2.safetensors
/workspace/comfyui/models/loras/anima/Michinoku Komaro - Anima v2.safetensors
/workspace/comfyui/models/loras/anima/Lillie - Anima.safetensors
/workspace/comfyui/models/loras/anima/Momo - Anima.safetensors
/workspace/comfyui/models/loras/anima/Elesa - Anima.safetensors
/workspace/comfyui/models/loras/anima/Serena - Anima.safetensors
/workspace/comfyui/models/loras/anima/Chisato - Anima.safetensors
/workspace/comfyui/models/loras/anima/Takina - Anima.safetensors
/workspace/comfyui/models/loras/anima/Marin - Anima.safetensors
/workspace/comfyui/models/loras/anima/Marin Cosplay - Anima.safetensors
/workspace/comfyui/models/loras/anima/Penkun - Anima.safetensors
/workspace/comfyui/models/loras/anima/Ram - Anima.safetensors
/workspace/comfyui/models/loras/anima/Sajuna - Anima.safetensors
/workspace/comfyui/models/loras/anima/Eris S3 - Anima.safetensors
/workspace/comfyui/models/loras/anima/Marian Queen - Anima.safetensors
/workspace/comfyui/models/loras/anima/Marian Last Affection 2 - Anima.safetensors
/workspace/comfyui/models/loras/anima/Marian Queen 2 - Anima.safetensors
/workspace/comfyui/models/loras/anima/Marian Queen 3 - Anima.safetensors
/workspace/comfyui/models/loras/anima/Kisaki - Anima.safetensors
/workspace/comfyui/models/loras/anima/Lion Alleyway - Anima.safetensors
/workspace/comfyui/models/loras/anima/Sora Spring Flight - Anima.safetensors
/workspace/comfyui/models/loras/anima/Alice ZZZ - Anima.safetensors
/workspace/comfyui/models/loras/anima/Alice Marchen Dream - Anima.safetensors
/workspace/comfyui/models/loras/anima/Cure White Honoka - Anima.safetensors
/workspace/comfyui/models/loras/anima/Smile Precure - Anima.safetensors
/workspace/comfyui/models/loras/anima/Leviathan - Anima.safetensors
/workspace/comfyui/models/loras/anima/Bready Santa Stollen - Anima v3.safetensors
/workspace/comfyui/models/loras/anima/Quiry Blind Rudolph - Anima.safetensors
/workspace/comfyui/models/loras/anima/Quiry Blind Rudolph - Anima v2.safetensors
/workspace/comfyui/models/loras/anima/Remielle - Anima.safetensors
/workspace/comfyui/models/loras/anima/Fionie - Anima.safetensors
/workspace/comfyui/models/loras/anima/Miyabi - Anima.safetensors
/workspace/comfyui/models/loras/anima/Sylphie S3 - Anima.safetensors
/workspace/comfyui/models/loras/anima/Red Shoes - Anima.safetensors
/workspace/comfyui/models/loras/anima/Flora - Anima.safetensors
/workspace/comfyui/models/loras/anima/Red Hood - Anima.safetensors
/workspace/comfyui/models/loras/anima/Red Hood Nonsense Red - Anima.safetensors
/workspace/comfyui/models/loras/anima/Mint - Anima.safetensors
/workspace/comfyui/models/loras/anima/Swimsuit Rapi - Anima.safetensors
/workspace/comfyui/models/loras/anima/Swimsuit Elegg - Anima.safetensors
/workspace/comfyui/models/loras/anima/Elegg - Anima.safetensors
/workspace/comfyui/models/loras/anima/Noir - Anima.safetensors
/workspace/comfyui/models/loras/anima/Anis Star 3 - Anima.safetensors
/workspace/comfyui/models/loras/anima/Anis Star 4 - Anima.safetensors
/workspace/comfyui/models/loras/anima/Anis Star 5 - Anima.safetensors
/workspace/comfyui/models/loras/anima/Rapi - Anima v2.safetensors
/workspace/comfyui/models/loras/anima/Prika - Anima.safetensors
/workspace/comfyui/models/loras/anima/Siren - Anima.safetensors
/workspace/comfyui/models/loras/anima/Cinderella - Anima.safetensors
/workspace/comfyui/models/loras/anima/Maid Cinderella - Anima.safetensors
/workspace/comfyui/models/loras/anima/White Cinderella - Anima.safetensors
/workspace/comfyui/models/loras/anima/Cinderella Glass Courtesy - Anima.safetensors
/workspace/comfyui/models/loras/anima/Cinderella Glass Courtesy 2 - Anima.safetensors
/workspace/comfyui/models/loras/anima/Mast Romantic Maid - Anima.safetensors
/workspace/comfyui/models/loras/anima/Maxwell Chief Researcher - Anima.safetensors
/workspace/comfyui/models/loras/anima/Moran - Anima v1.safetensors
/workspace/comfyui/models/loras/anima/Laplace - Anima.safetensors
/workspace/comfyui/models/loras/anima/Marciana - Anima.safetensors
/workspace/comfyui/models/loras/anima/Snow White - Anima v1.safetensors
/workspace/comfyui/models/loras/anima/Snow White 2 - Anima.safetensors
/workspace/comfyui/models/loras/anima/Blanc - Anima.safetensors
/workspace/comfyui/models/loras/anima/Privaty - Anima.safetensors
/workspace/comfyui/models/loras/anima/Privaty Maid - Anima.safetensors
/workspace/comfyui/models/loras/anima/Label - Anima.safetensors
/workspace/comfyui/models/loras/anima/Ark Ranger Black - Anima.safetensors
/workspace/comfyui/models/loras/anima/Little Mermaid - Anima.safetensors
/workspace/comfyui/models/loras/anima/Arcana Fortune Mate - Anima.safetensors
/workspace/comfyui/models/loras/anima/Dorothy - Anima.safetensors
/workspace/comfyui/models/loras/anima/Dorothy Goddess Dress - Anima v2.safetensors
/workspace/comfyui/models/loras/anima/Little Mermaid Shell Princess - Anima.safetensors
/workspace/comfyui/models/loras/anima/Ain - Anima.safetensors
/workspace/comfyui/models/loras/anima/Bikini Cinderella - Anima.safetensors
/workspace/comfyui/models/loras/anima/Laplace 2 - Anima.safetensors
/workspace/comfyui/models/loras/anima/Phantom - Anima.safetensors
/workspace/comfyui/models/loras/anima/Guilty - Anima.safetensors
/workspace/comfyui/models/loras/anima/Sin - Anima.safetensors
```

MeMAX is stored as a checkpoint under `models/checkpoints/`, not as an Anima
diffusion-only model or LoRA. Select it with a checkpoint loader in a compatible
workflow. 3DCGstyle DAAAA is kept separately from Anima character LoRAs under
`models/loras/style/`. These downloads do not change the bundled Anima workflows;
compatibility with those workflows has not been verified.

Rapunzel 2 is an additional download; the original Rapunzel remains available.
Flat Color v3 uses the same `models/loras/style/anima-base-1-flat-color-v3.safetensors`
path as the temporary download command, so an existing valid file is reused.

Kotobuki Hisako v2 and Michinoku Komaro v2 are additional startup downloads.
Their original versions remain in the on-demand catalog and are not removed
from model storage.

Nayuta v2 replaces the original Nayuta. It uses a separate versioned filename;
the old readable/raw filenames are removed only after the replacement passes
the downloader's file checks.

Mast Romantic Maid replaces the original Mast startup LoRA. It uses a distinct
filename so a cached original cannot skip the new download. The old readable
and original filenames are removed only after the replacement passes the
downloader's file checks. Existing workflows using the old Mast filename must
select `anima/Mast Romantic Maid - Anima.safetensors`.

Marian Last Affection 2 replaces the original Last Affection LoRA using a
distinct filename. The old readable/raw filenames are removed only after
the replacement passes the downloader's file checks. Marian Queen, Queen 2,
and Queen 3 remain unchanged. Saved workflows using the old filename must
select `anima/Marian Last Affection 2 - Anima.safetensors`.
Sylphie S3 is an additional startup download.

Cinderella Glass Courtesy, Glass Courtesy 2, and Lillie are additional startup downloads, not
replacements. Other Cinderella variants remain available, and the separate
`LilliePokemon_AnimaBaseV10_byKonan.safetensors` stays in the on-demand catalog.

Momo and Red Shoes are additional character LoRAs. NTRMix Style b1 v1 is
stored separately under `models/loras/style/`. All three download at startup;
these additions do not change workflow defaults or remove existing LoRAs.

Only Anis Star 3, 4, and 5 remain in the startup catalog. The original Anis and
Anis Star v2 entries are retired; their readable/raw filenames are removed only
after Anis Star 5 passes the downloader's file checks. Anis Star 3 and 4 are
preserved. Saved workflows using a retired Anis filename must select one of
the retained versions. Elesa and Serena remain unchanged.

Chisato and Takina are additional startup downloads. Rapi v2 replaces the
original Rapi using `Rapi - Anima v2.safetensors`; the old readable/raw filenames
are removed only after the replacement passes the downloader's file checks.
Swimsuit Rapi remains unchanged. Saved workflows that select the original Rapi
filename need to select the new v2 filename.

List the 14 on-demand LoRAs:

```bash
python3 /opt/runpod-anima-image/scripts/download_on_demand.py --list
```

Download one by its saved filename:

```bash
python3 /opt/runpod-anima-image/scripts/download_on_demand.py "Eris - Anima.safetensors"
```

The command uses the same `HF_TOKEN` / `CIVITAI_TOKEN`, model root, and
accelerated aria2 settings as startup. Character-first filenames keep
ComfyUI's LoRA selector readable. Moving a LoRA to the on-demand catalog does
not delete an already downloaded file.

Pose/action LoRAs are stored separately in `models/loras/anima_pose/` when they
are downloaded on demand. On startup, the downloader removes retired BAS,
Miaomiao, and Diving checkpoint files from persistent model storage once
WAI-ANIMA is available.

Guilty replaces the previous Guilty Mighty Bunny LoRA. Its old readable and
original filenames are removed only after the new Guilty file is available
and passes the configured download checks.

Orihime Inoue v2 replaces the original Orihime LoRA. It has a distinct v2
filename so an existing v1 file cannot skip the new download. The old readable
and original filenames are removed only after v2 passes the configured download
checks. Saved workflows selecting the old file need to select the v2 filename.

Additional LoRAs can be added at Pod startup without rebuilding the Docker image. Put a small manifest in `EXTRA_MODEL_MANIFEST_JSON` or host it somewhere and set `EXTRA_MODEL_MANIFEST_URL`.

Example for a future Velvet LoRA:

```text
EXTRA_MODEL_MANIFEST_JSON={"models":[{"name":"Velvet Anima LoRA","enabled":true,"required":false,"method":"curl","url":"https://huggingface.co/uwgm/nikke-loras/resolve/main/YOUR_VELVET_LORA.safetensors","path":"models/loras/anima/velvet_anima.safetensors","headers":{"Authorization":"Bearer ${HF_TOKEN}"},"min_bytes":1048576}]}
```

## ComfyUI

Open RunPod Connect for port `8188`.

The container installs or refreshes the custom variation node on every startup
and installs these three original workflows in ComfyUI's normal Workflows list:

```text
anima_hiresfix_latent_2pass.json
anima_two_character_hooks_hiresfix.json
anima_two_character_inpaint_hiresfix.json
```

The dedicated ESRGAN 2-pass workflow is excluded. An existing saved copy is
archived outside the active workflow list at startup.

The inpaint workflow builds the composition, redraws Character A inside a
mask, then redraws Character B and finishes with AnimeSharp and a low-denoise
pass. Paint the character masks using the regular Mask Editor.

The workflow uses current ComfyUI core inpaint nodes and the bundled readable
character selector. It does not require ControlNet Aux, OpenPose, or another
inpaint node pack.

Use the official Anima ComfyUI workflow or any native Anima/Qwen Image workflow, then select:

```text
Diffusion model: waiANIMA_v10Base10.safetensors
Text encoder: qwen_3_06b_base.safetensors
VAE: qwen_image_vae.safetensors
Upscale model: 4x-AnimeSharp.pth
Control LoRA: qwen_image_union_diffsynth_lora.safetensors
Speed LoRA: anima-turbo-lora-v0.2.safetensors
```

Suggested settings from the Anima model card:

```text
Resolution: about 1MP, e.g. 1024x1024, 896x1152, 1152x896
Steps: 30-50
CFG: 4-5
```

## Sources

- Anima official model card: https://huggingface.co/circlestone-labs/Anima
- WAI-ANIMA model page: https://civitai.red/models/2544636/wai-anima?modelVersionId=2859702
- ComfyUI Anima workflow: https://www.comfy.org/ja/workflows/image_anima_preview/
