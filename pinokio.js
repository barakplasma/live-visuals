module.exports = {
  version: "7.0",
  title: "Live Visuals (Apple Silicon)",
  description: "Local speech and text to fullscreen visuals, powered by MLX.",
  menu: (kernel, info) => {
    if (info.running("install.js")) return [{default: true, text: "Installing", href: "install.js"}]
    if (info.running("start.js")) {
      const local = info.local("start.js")
      if (local && local.url) return [
        {default: true, text: "Open app", href: local.url},
        {text: "Fullscreen viewer", href: local.url + "/viewer"},
        {text: "Terminal / stop", href: "start.js"}
      ]
      return [{default: true, text: "Starting", href: "start.js"}]
    }
    if (!info.exists("env/.live-visuals-installed")) return [{default: true, text: "Install", href: "install.js"}]
    return [{default: true, text: "Start", href: "start.js"}, {text: "Reinstall dependencies", href: "install.js"}]
  }
}
