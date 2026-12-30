import os, pathlib
def repo_root():
    env = os.environ.get("HUEWIZPI_REPO")
    if env: return pathlib.Path(env).resolve()
    here = pathlib.Path(__file__).resolve()
    for cand in [here.parent.parent, here.parent.parent / "src"]:
        if (cand / "docker-compose.yml").exists(): return cand
    return here.parent.parent
