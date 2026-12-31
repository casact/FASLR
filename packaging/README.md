# Linux packaging

FASLR currently provides a per-user development launcher that runs from
a source checkout. A system-wide Linux package is planned but is not yet
available.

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

The installer writes `com.faslr.FASLR.Devel.desktop` under
`$XDG_DATA_HOME/applications` (default `~/.local/share/applications`).

## Uninstall the development launcher

Run this from the same checkout as your normal desktop user.

```sh
python3 packaging/uninstall_desktop.py
```

This removes only the application menu entry for this checkout. It leaves
the virtual environment, settings and databases in place. The script also
works after you remove the virtual environment.

## Planned system installation

The planned system package will use a separate desktop ID and settings
directory so you can run it alongside the development checkout.

| | Development checkout | Future system installation |
| --- | --- | --- |
| Desktop ID | `com.faslr.FASLR.Devel` | `com.faslr.FASLR` |
| X11 window class | `FASLR-Dev` | `FASLR` |
| Settings | `faslr/faslr.ini` in the checkout | `$XDG_CONFIG_HOME/faslr/faslr.ini` |
| Log | `faslr/faslr.log` in the checkout | `$XDG_STATE_HOME/faslr/faslr.log` |

The planned defaults are `~/.config` for configuration and `~/.local/state`
for logs. Each copy will remember its own startup database. Opening the
same SQLite file in both copies will still share the underlying data.
