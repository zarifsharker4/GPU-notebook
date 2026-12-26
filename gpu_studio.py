"""GPU Studio: one Kaggle/Colab session, work saved to your private GitHub repo.
Secrets needed: GH_TOKEN, GH_REPO (name/repo). Run in a notebook cell: %run gpu_studio.py
"""
import base64, datetime, os, subprocess

def secret(name):
    if os.environ.get(name):
        return os.environ[name]
    try:
        from kaggle_secrets import UserSecretsClient
        return UserSecretsClient().get_secret(name)
    except Exception:
        from google.colab import userdata
        return userdata.get(name)

TOKEN, REPO = secret("GH_TOKEN"), secret("GH_REPO")
REMOTE = os.environ.get("GH_URL") or f"https://github.com/{REPO}.git"
DIR = os.path.abspath("workspace")
auth = base64.b64encode(f"x-access-token:{TOKEN}".encode()).decode()
GIT_ENV = dict(os.environ, GIT_CONFIG_COUNT="1",
               GIT_CONFIG_KEY_0="http.https://github.com/.extraheader",
               GIT_CONFIG_VALUE_0=f"Authorization: Basic {auth}")

def git(*args, check=True):
    r = subprocess.run(["git", *args], env=GIT_ENV, capture_output=True, text=True,
                       cwd=DIR if os.path.isdir(DIR) else None)
    if check and r.returncode:
        raise RuntimeError(r.stderr.strip())
    return r

def load():
    if os.path.isdir(os.path.join(DIR, ".git")):
        git("pull", "--rebase", check=False)
    else:
        subprocess.run(["git", "clone", REMOTE, DIR], env=GIT_ENV, check=True)
    git("config", "user.name", "gpu-studio")
    git("config", "user.email", "gpu-studio@localhost")

def save(note="save"):
    big = []
    for root, dirs, files in os.walk(DIR):
        dirs[:] = [d for d in dirs if d != ".git"]
        for f in files:
            p = os.path.join(root, f)
            if os.path.isfile(p) and os.path.getsize(p) > 95 * 1024 * 1024:
                big.append(os.path.relpath(p, DIR))
    with open(os.path.join(DIR, ".git", "info", "exclude"), "w") as fh:
        fh.write("".join("/" + b + "\n" for b in big))
    for b in big:
        print("Too big for GitHub, skipped:", b)
    git("add", "-A")
    if git("diff", "--cached", "--quiet", check=False).returncode:
        git("commit", "-m", note)
    if git("rev-parse", "HEAD", check=False).returncode == 0:
        git("push", "-u", "origin", "HEAD")

def main():
    load()
    print("GPU Studio ready. Type a command. save = save now, log = history, exit = quit")
    logfile = os.path.join(DIR, "progress.md")
    while True:
        cmd = input("studio> ").strip()
        if not cmd:
            continue
        if cmd == "exit":
            break
        if cmd == "log":
            print(open(logfile).read() if os.path.exists(logfile) else "Nothing yet")
            continue
        if cmd != "save":
            code = subprocess.run(cmd, shell=True, cwd=DIR).returncode
            with open(logfile, "a") as fh:
                fh.write(f"- {datetime.datetime.now():%Y-%m-%d %H:%M} `{cmd}` -> {'ok' if code == 0 else 'error'}\n")
        try:
            save(cmd[:60])
        except RuntimeError as e:
            print("Save failed:", e)
    save("exit")

if __name__ == "__main__":
    main()
