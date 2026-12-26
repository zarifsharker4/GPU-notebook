# GPU Studio

A phone-friendly video workspace for Kaggle or Colab. Your work is saved to your private GitHub repo.

## Rule
Each person uses their own single Kaggle and single Colab account. Using several accounts to get more quota breaks those services' rules.

## Setup
1. **Use this template → Create a new repository → Private**.
2. Make a fine-grained token for that repo only (Contents: Read and write).
3. Add `GH_TOKEN` and `GH_REPO` (`name/repo`) to Kaggle/Colab Secrets. Never put a token in code.
4. Run in a notebook cell (change NAME/REPO):

```
from kaggle_secrets import UserSecretsClient
t = UserSecretsClient().get_secret("GH_TOKEN")
!git clone -q https://x-access-token:{t}@github.com/NAME/REPO.git app
!git -C app remote set-url origin https://github.com/NAME/REPO.git
%cd app
!pip install -q -U -r requirements.txt
%run gpu_studio.py
```

On Colab, replace the first two lines with: `from google.colab import userdata; t = userdata.get("GH_TOKEN")`

## Default skill: blocky-town-shorts-luxen
- `python video.py story3` renders the video. If it stops, run it again.
- Output: `stories/story3/final.mp4`
- New story: add `stories/NAME/story.json`. Ask an AI to read `skills/blocky_town_luxen/SKILL.md` and write it.

## Long videos (up to 20 minutes)
- List the parts in `story.json` (60 seconds max each), then run `python long.py`.
- `python long.py --upto 7` previews the first 7 parts.
- Your own style: a file in `skills/` with `frame(scene, t)` returning a 720x1280 picture.
- Add an AI clip: `{"video": "clips/ai_123.mp4"}`

## Other commands
- `python animate.py "text"` : 30-second animation (CPU)
- `python ai_video.py "scene"` : short AI clip (GPU)
- `log`, `save`, `exit`

## Saving your work
- **GitHub (automatic):** saved as you go when GitHub is connected.
- **Your own copy:** `python long.py pack`, download `project_backup.zip`. Later upload it, run `python long.py unpack`, then continue.
- Only open backup files from people you trust (they contain code).
- Files over 95 MB are not sent to GitHub; browser uploads are limited to 25 MB.
