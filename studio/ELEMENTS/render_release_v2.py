"""Build the track-title edition of the ELEMENTS release video."""
import json
import math
from pathlib import Path
import shutil

from PIL import Image, ImageDraw, ImageFont
from pilot import ROOT, decode, digest, gain, measure, run, save

EXPORTS = ROOT / "exports"
KIT = EXPORTS / "youtube-release-kit"
MIXES = EXPORTS / "album-immersive-02"
OUT = EXPORTS / "youtube-release-kit-02"
FONTS = Path("/System/Library/Fonts/Supplemental")
TITLES = (
    ("Gravity", "Keys of the Earth"), ("Wildfire", "Strings of Embers"),
    ("Tidal Force", "The Bow and the Tide"), ("Thunderborn", "Skin of the Sky"),
    ("Weightless", "Air Without Wings"), ("Obsidian", "Black Glass"),
    ("Aurora", "Glass in Motion"), ("Supernova", "Solar Strings"),
)


def render_aurora():
    report = json.loads((MIXES / "Aurora - report.json").read_text())
    original = ROOT / "originals" / report["source"]
    if digest(original) != report["source_sha256"]:
        raise ValueError("Aurora source differs from the approved mix input")
    length = report["seconds"] + 1
    music = decode(original, length=length)
    element = decode(MIXES / "Aurora - Element layer.wav", length=length)
    if music.shape != element.shape or len(music) != report["frames"]:
        raise ValueError("Aurora source and element layer are misaligned")
    updated = (music + element * gain(-10)) * gain(report["gain_db"])
    wav = OUT / "Aurora - Immersive Soft.wav"
    if not wav.exists():
        save(wav, updated)
    lufs, peak = measure(decode(wav, length=length))
    if peak > -1:
        raise ValueError("Unexpected peak after reducing the element layer")
    (OUT / "Aurora-adjustment.json").write_text(json.dumps(dict(
        element_gain_change_db=-10, music_gain_db=report["gain_db"], lufs=lufs,
        dbtp=peak, frames=len(music), sha256=digest(wav)), indent=2)+"\n")
    return wav


def layout():
    base = Image.new("RGB", (1920, 1080), "#101112")
    draw = ImageDraw.Draw(base)
    draw.text((120, 410), "E L E M E N T S", fill="#f0e6ce",
              font=ImageFont.truetype(str(FONTS/"Georgia.ttf"), 79))
    draw.text((125, 526), "theMoon follower", fill="#d3c6ac",
              font=ImageFont.truetype(str(FONTS/"Arial.ttf"), 35))
    base.save(OUT/"background.png")
    art = Image.open(KIT/"artwork.png").convert("RGBA").resize((850,850), Image.Resampling.LANCZOS)
    alpha = Image.new("L", art.size)
    alpha.putdata([round(255*max(0,min(1,(420-math.hypot(x-425,y-458))/70)))
                   for y in range(850) for x in range(850)])
    art.putalpha(alpha)
    art.save(OUT/"orbit.png")


def main():
    OUT.mkdir(exist_ok=True)
    aurora = render_aurora()
    layout()
    files = []
    starts = [0.]
    for title, subtitle in TITLES:
        if title == "Aurora":
            path = aurora
        elif title == "Tidal Force":
            path = EXPORTS/"tidal-force-full-01/Tidal Force - Immersive.wav"
        else:
            path = MIXES/f"{title} - Immersive.wav"
        files.append(path)
        duration = float(run("ffprobe","-v","error","-show_entries","format=duration",
                             "-of","csv=p=0",str(path)).stdout)
        starts.append(starts[-1]+duration)
        label = Image.new("RGBA", (500, 110))
        draw = ImageDraw.Draw(label)
        draw.text((0, 0), title, fill="#f0e6ce",
                  font=ImageFont.truetype(str(FONTS/"Georgia.ttf"), 47))
        draw.text((1, 65), subtitle, fill="#bdb6a8",
                  font=ImageFont.truetype(str(FONTS/"Arial.ttf"), 28))
        label.save(OUT/f"track-{len(files)}.png")
    labels = ["ffconcat version 1.0"]
    for i in range(8):
        labels.extend([f"file track-{i+1}.png", "option framerate 24",
                       f"duration {starts[i+1]-starts[i]:.9f}"])
    labels.extend(["file track-8.png", "option framerate 24"])
    (OUT/"track-labels.ffconcat").write_text("\n".join(labels)+"\n")
    for name in ("YouTube-title.txt","YouTube-description.txt","YouTube-tags.txt",
                 "Pinned-comment.txt","Audio-credits.txt","ELEMENTS-cover.jpg","ELEMENTS-thumbnail.jpg"):
        shutil.copyfile(KIT/name, OUT/name)
    # FFmpeg uses the same timeline for the rotating image and the track labels.
    chains = ["[1:v]format=rgba,rotate=angle=2*PI*t/180:fillcolor=none:ow=iw:oh=ih[art]",
              "[0:v][art]overlay=x=945:y=115[base]",
              "[base][2:v]overlay=x=125:y=665[video]",
              "".join(f"[{i}:a]" for i in range(3,11))+"concat=n=8:v=0:a=1[a]"]
    args = ["ffmpeg","-n","-hide_banner","-loglevel","error","-loop","1","-framerate","24",
            "-i","background.png","-loop","1","-framerate","24","-i","orbit.png",
            "-f","concat","-safe","0","-i","track-labels.ffconcat"]
    for path in files:
        args.extend(["-i",str(path)])
    args += ["-filter_complex_threads","4","-filter_complex",";".join(chains),
             "-map","[video]","-map","[a]","-t",str(starts[-1]),"-c:v","libx264","-preset","ultrafast",
             "-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","320k","-movflags","+faststart",
             "ELEMENTS-Full-Album-v2.mp4"]
    import subprocess
    subprocess.run(args, cwd=OUT, check=True)
    (OUT/"timeline.json").write_text(json.dumps(dict(rotation_seconds=180,
        starts=[dict(title=t[0],seconds=s) for t,s in zip(TITLES,starts)],
        total_seconds=starts[-1]), indent=2)+"\n")


if __name__ == "__main__":
    main()
