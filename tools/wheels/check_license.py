#!/usr/bin/env python
import pathlib
import sys

def check_windows_text(text):
    # Windows wheels vendor the MSVC C++ runtime (delvewheel renames it to
    # msvcp140-<hash>.dll). Make sure the notice added by
    # tools/wheels/LICENSE_win32.txt survives into the wheel.
    return "msvcp140" in text.lower()


def main():
    # Find module path
    __import__("scipy")
    mod = sys.modules["scipy"]

    # LICENSE.txt is installed in the .dist-info directory, so find it there
    sitepkgs = pathlib.Path(mod.__file__).parent.parent
    distinfo_path = next(iter(sitepkgs.glob("scipy-*.dist-info")))

    # Check license text
    print(distinfo_path)
    license_txt = distinfo_path / "licenses" / "LICENSE.txt"
    with open(license_txt, encoding="utf-8") as f:
        text = f.read()

    try:
        assert "Copyright (c)" in text and "SciPy Developers" in text
        assert "libscipy_openblas*" in text             # bundled openblas
        assert "Libgfortran is free software" in text   # bundled gfortran
    except AssertionError:
        print("Wheel doesn't contain contain the scipy license")
        sys.exit(1)

    if sys.platform == "win32" and not check_windows_text(text):
        print(
            f"ERROR: License text {license_txt} does not mention the bundled "
            "MSVC runtime (msvcp140)\n"
        )
        print(text)
        sys.exit(1)

    try:
        dir_path = distinfo_path / "licenses" / "LICENSES"
        assert dir_path.is_dir()
        dir_path = distinfo_path / "licenses" / "subprojects"
        assert dir_path.is_dir()
    except AssertionError:
        print(f"Bundled LICENSES directory does not exist: {dir_path}")
        sys.exit(1)

    try:
        readme_path = distinfo_path / "licenses" / "LICENSES" / "README.txt"
        assert readme_path.is_file()
    except AssertionError:
        print(f"Bundled license file does not exist: {readme_path}")
        sys.exit(1)

    sys.exit(0)


if __name__ == "__main__":
    main()
