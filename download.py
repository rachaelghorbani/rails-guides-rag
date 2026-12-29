import io
import tarfile
import urllib.request
from pathlib import Path

RAILS_VERSION = "v8.1.4.1"
URL = f"https://codeload.github.com/rails/rails/tar.gz/refs/tags/{RAILS_VERSION}"
GUIDES_DIR = Path(__file__).parent / "data" / "guides"


def main():
    GUIDES_DIR.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(URL, timeout=60) as response:
        archive = tarfile.open(fileobj=io.BytesIO(response.read()))
    count = 0
    for file in archive:
        path = Path(file.name)
        # path looks like rails-8.1.4.1/guides/source/routing.md
        if file.isfile() and path.parts[1:3] == ("guides", "source") and len(path.parts) == 4 and path.suffix == ".md":
            (GUIDES_DIR / path.name).write_bytes(archive.extractfile(file).read())
            count += 1
    print(f"Saved {count} guides from Rails {RAILS_VERSION}")


if __name__ == "__main__":
    main()
