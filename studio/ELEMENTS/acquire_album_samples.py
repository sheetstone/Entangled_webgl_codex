"""Download the specific Commons recordings reviewed for the ELEMENTS mixes."""
import hashlib
import json
from pathlib import Path
import urllib.request

from pilot import digest, run

ROOT = Path(__file__).resolve().parent
PD = "Public domain dedication by author"
PD_URL = "https://commons.wikimedia.org/wiki/Template:PD-author"
RECORDINGS = {
    "stone": ("Assorted_gravel_rock_and_stones.ogg", "stephan", PD, PD_URL,
              "44386d77bb47312514713df663d9ca1bc535414f"),
    "fire": ("Campfire_sound_ambience.ogg", "Glaneur de sons", "CC BY 3.0 Unported",
             "https://creativecommons.org/licenses/by/3.0/", "17eb9ec419bc0f02148bca8c27472bb696ece1e2"),
    "thunder": ("Rain_and_thunder.ogg", "Caesar", PD, PD_URL, None),
    "wind": ("Howling_wind.ogg", "Tvabutzku1234", "CC0 1.0",
             "https://creativecommons.org/publicdomain/zero/1.0/", None),
    "glass": ("Ticking_glass.ogg", "Marble Toast", "CC0 1.0",
              "https://creativecommons.org/publicdomain/zero/1.0/", None),
}

if __name__ == "__main__":
    records = {}
    for role, (name, artist, license_name, license_url, sha1) in RECORDINGS.items():
        prefix = hashlib.md5(name.encode()).hexdigest()
        url = f"https://upload.wikimedia.org/wikipedia/commons/{prefix[0]}/{prefix[:2]}/{name}"
        source = f"https://commons.wikimedia.org/wiki/File:{name}"
        path = ROOT / "samples" / name
        if not path.exists():
            request = urllib.request.Request(url, headers={"User-Agent": "ELEMENTS-Studio/1.0 (local audio production)"})
            with urllib.request.urlopen(request, timeout=30) as response:
                data = response.read()
            if sha1 and hashlib.sha1(data).hexdigest() != sha1:
                raise ValueError(f"Commons checksum mismatch for {name}")
            path.write_bytes(data)
        if sha1 and digest(path, "sha1") != sha1:
            raise ValueError(f"Commons checksum mismatch for {name}")
        probe = json.loads(run("ffprobe", "-v", "error", "-show_streams",
                               "-show_format", "-of", "json", str(path)).stdout)
        stream = next(s for s in probe["streams"] if s["codec_type"] == "audio")
        records[role] = dict(file=name, creator=artist, license=license_name, license_url=license_url,
                             source=source, download=url, reviewed_date="2026-12-08",
                             sha256=digest(path), commons_sha1=sha1,
                             channels=stream["channels"], sample_rate=int(stream["sample_rate"]),
                             seconds=float(probe["format"]["duration"]),
                             attribution=f"{name} by {artist}, {license_name}. {source} {license_url}")
    (ROOT / "album-sources.json").write_text(json.dumps(records, indent=2)+"\n")
