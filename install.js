module.exports = {
  run: [{
    method: "shell.run",
    params: {
      path: ".",
      venv: "env",
      venv_python: "3.12",
      message: "python -c \"import platform; assert platform.system() == 'Darwin' and platform.machine() == 'arm64', 'Apple Silicon required'\" && rm -f env/.live-visuals-installed && uv pip install -r requirements-macos.txt && python -c \"import mlx_whisper, mlx_lm, mflux, aiohttp, matplotlib, av\" && touch env/.live-visuals-installed"
    }
  }]
}
