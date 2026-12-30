# Linux packaging

## Development launcher

From the repository root, run these commands as your normal desktop user.

```sh
uv sync --extra all
.venv/bin/python packaging/install_desktop.py
```

Open **FASLR (Development)** from your application menu, or run
`.venv/bin/python -m faslr` from the repository root. The launcher uses
the checkout directly. Restart the app to pick up source edits. Run the
installer again if you move the checkout or change virtual environments.
The original `scripts/install_desktop.py` path also works.

The installer writes `com.faslr.FASLR.Devel.desktop` under
`$XDG_DATA_HOME/applications` (default `~/.local/share/applications`).
It backs up the previous `com.faslr.FASLR.desktop` as `.desktop.bak`
only when the file matches the old launcher for this checkout and Python
and the backup name is free. To uninstall the development launcher, remove
only `com.faslr.FASLR.Devel.desktop` from that directory.

## Keeping the two copies separate

| | Development checkout | Installed package |
| --- | --- | --- |
| Desktop ID | `com.faslr.FASLR.Devel` | `com.faslr.FASLR` |
| X11 window class | `FASLR-Dev` | `FASLR` |
| Settings | `faslr/faslr.ini` in the checkout | `$XDG_CONFIG_HOME/faslr/faslr.ini` |
| Log | `faslr/faslr.log` in the checkout | `$XDG_STATE_HOME/faslr/faslr.log` |

The installed package defaults to `~/.config` and `~/.local/state` for
configuration and state. Each copy remembers its own startup database.
Opening the same SQLite file in both copies still shares the underlying data.

## Debian

[Debian packaging notes](debian/README.md) and the existing package metadata
live in `packaging/debian/`. In a disposable source tree for a Debian build,
copy that directory to the build root as `debian/` before using Debian tools.
The development installer does not build or install a Debian package.
