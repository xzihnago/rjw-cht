from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import subprocess

MAX_WORKERS = 4
mod_dir = Path(__file__).parent.parent.parent.resolve()
repos = [p for p in mod_dir.iterdir() if p.is_dir() and (p / ".git").exists()]


def run_git_gc(repo: Path):
    result = subprocess.run(
        ["git", "gc", "--aggressive", "--prune"],
        cwd=repo,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return repo.name, result.returncode, result.stderr.strip()


with ThreadPoolExecutor(MAX_WORKERS) as executor:
    futures = [executor.submit(run_git_gc, repo) for repo in repos]
    for future in as_completed(futures):
        name, returncode, err = future.result()
        if returncode == 0:
            print(f"[OK] {name}")
        else:
            print(f"[FAIL] {name}: {err}")
