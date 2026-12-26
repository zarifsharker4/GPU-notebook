"""Videos up to 20 minutes, rendered in parts. Run again to continue after a stop.
  python long.py            render all parts and join them
  python long.py --upto 7   first 7 parts only (preview)
  python long.py pack       make a backup file
  python long.py unpack     restore from the backup file
  python long.py status     show progress
"""
import hashlib, importlib, json, os, subprocess, sys, zipfile
import imageio.v2 as imageio
import imageio_ffmpeg
import numpy as np
from PIL import Image

ROOT = os.getcwd()
sys.path[:0] = [ROOT, os.path.dirname(os.path.abspath(__file__))]
W, H, FPS, MAX_SEC, PART_SEC = 720, 1280, 24, 20 * 60, 60

def backup(note):
    try:
        import gpu_studio
        gpu_studio.DIR = ROOT
        gpu_studio.save(note)
    except Exception as e:
        print("GitHub save skipped:", e)

def frames(scene):
    if "video" in scene:  # ready-made AI clip
        with imageio.get_reader(scene["video"]) as r:
            src = r.get_meta_data()["fps"]
            done = 0
            for i, f in enumerate(r):
                while done < (i + 1) * FPS / src:
                    yield np.asarray(Image.fromarray(f).resize((W, H)))
                    done += 1
    else:
        skill = importlib.import_module("skills." + scene["skill"])
        for n in range(int(FPS * scene["seconds"])):
            yield skill.frame(scene, n / FPS)

def part_path(i, scene):
    text = json.dumps(scene, sort_keys=True)
    src = scene.get("video") or f"skills/{scene['skill']}.py"
    key = hashlib.md5(text.encode() + open(src, "rb").read()).hexdigest()[:8]
    return f"parts/{i:03d}_{key}.mp4"

def pack():
    with zipfile.ZipFile("project_backup.zip", "w") as z:
        status()
        for top in ["story.json", "skills", "parts", "clips", "assets", "progress.md", "stories", "video.py"]:
            if os.path.isfile(top):
                z.write(top)
            for root, _, files in os.walk(top):
                for f in files:
                    if "__pycache__" not in root:
                        z.write(os.path.join(root, f))
    print("Done: project_backup.zip")

def unpack():
    with zipfile.ZipFile("project_backup.zip") as z:
        z.extractall(ROOT)
    print("Project restored")
    status()
    backup("unpack")

def status():
    story = json.load(open("story.json", encoding="utf-8"))
    def length(s):
        return s.get("seconds", PART_SEC)
    done = sum(length(s) for i, s in enumerate(story, 1) if os.path.exists(part_path(i, s)))
    print(f"Progress: {100 * done / sum(map(length, story)):.0f}%")

def main():
    if sys.argv[1:] == ["pack"]:
        return pack()
    if sys.argv[1:] == ["unpack"]:
        return unpack()
    if sys.argv[1:] == ["status"]:
        return status()
    story = json.load(open("story.json", encoding="utf-8"))
    total = sum(s.get("seconds", 0) for s in story)
    if total > MAX_SEC or any(s.get("seconds", 0) > PART_SEC for s in story):
        sys.exit("Limit: 20 minutes total, 60 seconds per part")
    upto = int(sys.argv[2]) if sys.argv[1:2] == ["--upto"] else len(story)
    os.makedirs("parts", exist_ok=True)
    done = []
    for i, scene in enumerate(story[:upto], 1):
        path = part_path(i, scene)
        if not os.path.exists(path):
            print(f"Rendering part {i}/{upto}...")
            tmp = path[:-4] + ".tmp.mp4"
            with imageio.get_writer(tmp, fps=FPS) as out:
                for f in frames(scene):
                    out.append_data(f)
            os.replace(tmp, path)
            backup(f"part {i}")
        done.append(path)
    with open("list.txt", "w") as fh:
        fh.write("".join(f"file '{p}'\n" for p in done))
    out = "final.mp4" if upto >= len(story) else "preview.mp4"
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "concat",
                    "-safe", "0", "-i", "list.txt", "-c", "copy", out], check=True)
    print("Done:", out)

if __name__ == "__main__":
    main()
