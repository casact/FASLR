"""Remove this checkout's per-user Linux development launcher."""

from install_desktop import (
    ROOT,
    launcher_path,
)


def uninstall_launcher() -> None:
    launcher = launcher_path()
    if launcher.is_symlink():
        raise SystemExit(f"Refusing to remove a symlink at {launcher}")
    if not launcher.exists():
        print(f"Already uninstalled: {launcher}")
        return
    if not launcher.is_file():
        raise SystemExit(f"Expected a desktop file at {launcher}")

    lines = launcher.read_text(encoding="utf-8").splitlines()
    if f"Path={ROOT}" not in lines or "StartupWMClass=FASLR-Dev" not in lines:
        raise SystemExit(f"Launcher does not belong to this checkout: {launcher}")

    launcher.unlink()
    print(f"Uninstalled {launcher}")


if __name__ == "__main__":
    uninstall_launcher()
