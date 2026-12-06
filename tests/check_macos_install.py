"""Inspect installed adapter APIs without importing Metal or loading weights."""
import ast
from importlib.metadata import distribution
import platform

assert platform.system() == "Darwin" and platform.machine() == "arm64"
for name in ("mlx-whisper", "mlx-lm", "mflux", "aiohttp", "numpy", "pillow",
             "matplotlib", "av", "imageio", "imageio-ffmpeg"):
    package = distribution(name)
    print(name, package.version)
mflux = distribution("mflux")
sources = [f for f in mflux.files or [] if str(f).startswith("mflux/models/z_image/") and str(f).endswith(".py")]
classes = []
for file in sources:
    tree = ast.parse(mflux.locate_file(file).read_text())
    classes.extend(node for node in ast.walk(tree) if isinstance(node, ast.ClassDef))
turbo = next(node for node in classes if node.name == "ZImageTurbo")
method = next(node for node in turbo.body if isinstance(node, ast.FunctionDef) and node.name == "generate_image")
args = {arg.arg for arg in method.args.args + method.args.kwonlyargs}
assert {"seed", "prompt", "num_inference_steps", "width", "height"} <= args, args
print("MFLUX Turbo generation API present")
