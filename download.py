import io
import tarfile
import urllib.request
from pathlib import Path

RAILS_VERSION = "v8.1.4.1"
URL = f"https://codeload.github.com/rails/rails/tar.gz/refs/tags/{RAILS_VERSION}"
STRONG_MIGRATIONS_URL = "https://raw.githubusercontent.com/ankane/strong_migrations/v3.0.0/README.md"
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
    with urllib.request.urlopen(STRONG_MIGRATIONS_URL, timeout=60) as response:
        (GUIDES_DIR / "strong_migrations.md").write_bytes(response.read())
    print(f"Saved {count} guides from Rails {RAILS_VERSION}")


if __name__ == "__main__":
    main()
