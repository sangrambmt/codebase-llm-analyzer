import os

ALLOWED_EXTENSIONS = {
    ".java",
    ".xml",
    ".properties",
    ".yml",
    ".yaml",
    ".md"
}

IGNORED_DIRS = {
    ".git",
    "target",
    "build",
    ".idea",
    ".mvn",
    "__pycache__"
}


def collect_code_files(repo_path: str) -> list[dict]:
    collected_files = []

    for root, dirs, files in os.walk(repo_path):
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]

        for file_name in files:
            _, extension = os.path.splitext(file_name)

            if extension not in ALLOWED_EXTENSIONS:
                continue

            full_path = os.path.join(root, file_name)

            try:
                with open(full_path, "r", encoding="utf-8") as file:
                    content = file.read()
            except UnicodeDecodeError:
                continue

            collected_files.append({
                "path": full_path,
                "relative_path": os.path.relpath(full_path, repo_path),
                "content": content
            })

    return collected_files