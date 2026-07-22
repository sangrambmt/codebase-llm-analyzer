import tiktoken

MAX_TOKENS = 3500
ENCODING = tiktoken.get_encoding("cl100k_base")


def count_tokens(text: str) -> int:
    return len(ENCODING.encode(text))


def chunk_files(files: list[dict]) -> list[dict]:
    chunks = []

    for file in files:
        content = file["content"]

        if count_tokens(content) <= MAX_TOKENS:
            chunks.append(file)
            continue

        lines = content.splitlines()
        current = []

        for line in lines:
            candidate = "\n".join(current + [line])

            if count_tokens(candidate) > MAX_TOKENS:
                chunks.append({
                    "path": file["path"],
                    "relative_path": file["relative_path"],
                    "content": "\n".join(current)
                })
                current = [line]
            else:
                current.append(line)

        if current:
            chunks.append({
                "path": file["path"],
                "relative_path": file["relative_path"],
                "content": "\n".join(current)
            })

    return chunks