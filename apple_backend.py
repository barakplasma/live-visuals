"""Native Apple Silicon adapters. No CUDA or PyTorch imports."""
import os
import secrets
import tempfile
from pathlib import Path
from types import SimpleNamespace


def enabled():
    return os.environ.get("LIVE_VISUALS_BACKEND") == "mlx"


def smoke_enabled():
    return os.environ.get("LIVE_VISUALS_BACKEND") == "smoke"


class SmokeRenderer:
    """Deterministic CPU-only placeholder for installation and transport tests."""
    def render_image(self, prompt):
        from PIL import Image, ImageDraw
        image = Image.new('RGB', (768, 432), '#17283a')
        ImageDraw.Draw(image).text((24, 24), 'SMOKE TEST (no model)\n' + prompt[:100], fill='white')
        return image


class WhisperAdapter:
    def __init__(self):
        import mlx_whisper
        self.whisper = mlx_whisper
        self.model = os.environ.get("MLX_ASR_MODEL", "mlx-community/whisper-turbo")

    def transcribe(self, audio, *, task, language, hotwords, **kwargs):
        result = self.whisper.transcribe(
            audio, path_or_hf_repo=self.model, task=task, language=language,
            initial_prompt=hotwords or None, verbose=None,
            condition_on_previous_text=False,
        )
        segments = [SimpleNamespace(text=s["text"],
                     no_speech_prob=s.get("no_speech_prob", 0),
                     avg_logprob=s.get("avg_logprob", 0))
                    for s in result["segments"]]
        return segments, SimpleNamespace(language=result.get("language", language or "en"))


class Router:
    def __init__(self):
        from mlx_lm import load
        model_id = os.environ.get("MLX_ROUTER_MODEL", "mlx-community/Qwen3-4B-Instruct-2507-4bit")
        self.model, self.tokenizer = load(model_id)

    def chat(self, system, user, max_tokens):
        from mlx_lm import generate
        messages = [{"role": "system", "content": system},
                    {"role": "user", "content": user}]
        prompt = self.tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True)
        return generate(self.model, self.tokenizer, prompt=prompt,
                        max_tokens=max_tokens, verbose=False).strip()


class ImageRenderer:
    def __init__(self):
        from mflux.models.common.config import ModelConfig
        from mflux.models.z_image import ZImageTurbo
        self.model = ZImageTurbo(
            model_config=ModelConfig.z_image_turbo(),
            model_path=os.environ.get("MLX_IMAGE_MODEL", "filipstrand/Z-Image-Turbo-mflux-4bit"),
        )

    def render_image(self, prompt):
        from PIL import Image
        image = self.model.generate_image(
            seed=secrets.randbits(32), prompt=prompt,
            num_inference_steps=int(os.environ.get("MLX_IMAGE_STEPS", "9")),
            width=int(os.environ.get("MLX_IMAGE_WIDTH", "768")),
            height=int(os.environ.get("MLX_IMAGE_HEIGHT", "432")),
        )
        # MFLUX's documented save API is stable across its image wrappers.
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "scene.png"
            image.save(str(path))
            with Image.open(path) as rendered:
                return rendered.convert("RGB")
