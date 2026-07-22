import os
import shutil
from git import Repo


def clone_repo(repo_url: str, target_dir: str = "workspace/repo") -> str:
    if os.path.exists(target_dir):
        shutil.rmtree(target_dir)

    os.makedirs("workspace", exist_ok=True)
    Repo.clone_from(repo_url, target_dir)

    return target_dir