"""Reel videos ko alag 'media' branch me rakhta hai jisme hamesha sirf ek commit hota hai,
taaki purane videos git history me jama na hon. static.yml is branch ko Pages par jodta hai."""
import glob
import os
import shutil
import subprocess
import tempfile
import time

BRANCH = "media"


def _git(*args, env=None):
    r = subprocess.run(["git", *args], capture_output=True, text=True,
                       env={**os.environ, **(env or {})})
    if r.returncode != 0:
        raise RuntimeError(f"git {args[0]}: {(r.stderr or r.stdout)[-200:]}")
    return r.stdout.strip()


def _publish_once(video_path, rel, keep):
    # ls-remote fail ho to exception: purane video bina dekhe kabhi overwrite nahi karne
    old = _git("ls-remote", "origin", f"refs/heads/{BRANCH}").split()
    old = old[0] if old else ""
    shutil.rmtree("media", ignore_errors=True)
    if old:
        _git("fetch", "-q", "--depth", "1", "origin", BRANCH)
        _git("restore", f"--source={old}", "--worktree", "--", "media")
    os.makedirs("media", exist_ok=True)
    shutil.copyfile(video_path, rel)
    for f in sorted(glob.glob("media/reel_*.mp4"))[:-keep]:
        os.remove(f)
    with tempfile.TemporaryDirectory() as tmp:
        index = {"GIT_INDEX_FILE": os.path.join(tmp, "index")}
        _git("add", "-f", "media", env=index)
        tree = _git("write-tree", env=index)
    commit = _git("-c", "user.name=reels-bot", "-c", "user.email=reels-bot@users.noreply.github.com",
                  "commit-tree", tree, "-m", f"reel media {os.path.basename(rel)}")
    # lease: beech me kisi aur ne branch badli ho to push ruk jata hai
    _git("push", f"--force-with-lease=refs/heads/{BRANCH}:{old}", "origin", f"{commit}:refs/heads/{BRANCH}")


def publish(video_path, keep=20):
    """Video ko media branch par daalta hai aur uska repo wala path (media/...) deta hai."""
    rel = f"media/reel_{int(time.time())}.mp4"
    for attempt in range(3):
        try:
            _publish_once(video_path, rel, keep)
            return rel
        except RuntimeError:
            if attempt == 2:
                raise
            time.sleep(5)
