"""Video with the default skill (blocky-town-shorts-luxen). Run again to continue.
  python video.py story3          render stories/story3/story.json
  python video.py story3 fast     faster, lower quality
"""
import os, subprocess, sys, urllib.request
import long

SCRIPTS = "skills/blocky_town_luxen/scripts"
URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"

def run(script, *args):
    r = subprocess.run([sys.executable, f"{SCRIPTS}/{script}", *args], capture_output=True, text=True)
    print((r.stdout + r.stderr)[-1500:])
    if r.returncode:
        sys.exit(f"{script} failed, see the message above")
    return r.stdout

def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "story3"
    quality = sys.argv[2] if len(sys.argv) > 2 else "clean"
    story = f"stories/{name}/story.json"
    if not os.path.exists(f"stories/{name}/voice_timing.json"):
        os.makedirs("kokoro_models", exist_ok=True)
        for f in ["kokoro-v1.0.fp16.onnx", "voices-v1.0.bin"]:
            if not os.path.exists(f"kokoro_models/{f}"):
                print("Downloading voice model:", f)
                urllib.request.urlretrieve(URL + f, f"kokoro_models/{f}.tmp")
                os.replace(f"kokoro_models/{f}.tmp", f"kokoro_models/{f}")
        run("voicegen_kokoro.py", story, "--model-dir", "kokoro_models")
    run("voice_check.py", story)
    while "DONE" not in run("render.py", story, "--quality", quality):
        long.backup(f"{name} render")
    run("assemble.py", story, "--quality", quality)
    long.backup(f"{name} done")

if __name__ == "__main__":
    main()
