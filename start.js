module.exports = async (kernel) => {
  const port = await kernel.port()
  return {
    daemon: true,
    run: [{
      method: "shell.run",
      params: {
        path: ".",
        venv: "env",
        venv_python: "3.12",
        env: {
          LIVE_VISUALS_BACKEND: "mlx",
          ANIMATE_SCENES: "0",
          HOST: "127.0.0.1",
          PORT: String(port),
          PYTHONUNBUFFERED: "1"
        },
        message: "python web_app.py",
        on: [{event: "/(http:\\/\\/127\\.0\\.0\\.1:[0-9]+)/", done: true}]
      }
    }, {method: "local.set", params: {url: "{{input.event[1]}}"}}]
  }
}
