import subprocess
from pathlib import Path


def main():
    fname = "2025-09-01-15.json.gz"
    out_path = Path(__file__).parents[2] / "data" / f"gh_archive_{fname}"
    unzip_out_path = out_path.with_suffix("")

    source = f"https://data.gharchive.org/{fname}"
    print(out_path)
    if not out_path.exists():
        _ = subprocess.run(["curl", source, "-o", out_path.as_posix()])

    if not unzip_out_path.exists():
        _ = subprocess.run(["gunzip", unzip_out_path.as_posix()])


if __name__ == "__main__":
    main()
