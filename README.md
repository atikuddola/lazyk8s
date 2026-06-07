# LazyK8s

A minimal, keyboard-driven TUI (Terminal User Interface) for managing Minikube clusters. Inspired by [lazydocker](https://github.com/jesseduffield/lazydocker).

![lazyk8s demo](https://via.placeholder.com/800x400?text=Add+Screenshot+Here)

## Features

- 📊 **Real-time monitoring** of deployments, pods, services, and HPAs
- 🎯 **Resource metrics** with `kubectl top pods` integration
- ⚡ **Quick actions** with keyboard shortcuts
- 🎨 **Minimal interface** with clean grid layout
- 🔄 **Auto-refresh** every 2 seconds

## Prerequisites

- Python 3.8+
- `kubectl` configured for your Minikube cluster
- Minikube running

## Installation

### Via pip (PyPI)

```bash
pip install lazyk8s
```

### Via pipx (recommended)

```bash
pipx install lazyk8s
```

### From source

```bash
git clone https://github.com/yourusername/lazyk8s.git
cd lazyk8s
pip install -e .
```

## Usage

Simply run:

```bash
lazyk8s
```

Make sure your Minikube cluster is running and `kubectl` is configured.

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `Tab` | Switch between panels |
| `↑/↓` | Navigate within a panel |
| `d` | Delete selected resource |
| `l` | View logs (pods only) |
| `r` | Restart deployment |
| `e` | Describe resource |
| `y` | Show YAML command |
| `q` | Quit |

## Development

### Setup

```bash
git clone https://github.com/yourusername/lazyk8s.git
cd lazyk8s
pip install -e ".[dev]"
```

### Run locally

```bash
python -m lazyk8s.cli
```

## Packaging for Debian/Ubuntu

To create a `.deb` package:

```bash
# Install build tools
sudo apt install python3-stdeb dh-python

# Build the package
python3 setup.py --command-packages=stdeb.command bdist_deb

# Install
sudo dpkg -i deb_dist/python3-lazyk8s_*.deb
```

## Publishing

### To PyPI

```bash
pip install build twine
python -m build
twine upload dist/*
```

### To Homebrew (macOS/Linux)

Create a tap repository and formula (see [homebrew documentation](https://docs.brew.sh/Formula-Cookbook)).

## Roadmap

- [ ] Namespace selection
- [ ] ConfigMap/Secret viewer
- [ ] Node information panel
- [ ] Event streaming
- [ ] Color themes
- [ ] Mouse support
- [ ] Search/filter functionality

## Contributing

Contributions welcome! Please read the [contributing guidelines](CONTRIBUTING.md) first.

## License

MIT License - see [LICENSE](LICENSE) for details.

## Acknowledgments

- Inspired by [lazydocker](https://github.com/jesseduffield/lazydocker)
- Built with [Textual](https://github.com/Textualize/textual)

## Support

- 🐛 [Report bugs](https://github.com/yourusername/lazyk8s/issues)
- 💡 [Request features](https://github.com/yourusername/lazyk8s/issues)
- 📖 [Documentation](https://github.com/yourusername/lazyk8s#readme)
