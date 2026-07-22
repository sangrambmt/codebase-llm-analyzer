import json
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

llm = ChatAnthropic(
    model="claude-sonnet-5",
    max_tokens=16000
)

CHUNK_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are a senior software architect. Analyze code and return only valid JSON."
    ),
    (
        "user",
        "Analyze the following code file.\n\n"
        "File path:\n{path}\n\n"
        "Code:\n{code}\n\n"
        "Return JSON with these fields:\n"
        "- file_path\n"
        "- purpose\n"
        "- classes\n"
        "- methods\n"
        "- annotations\n"
        "- api_endpoints\n"
        "- dependencies\n"
        "- noteworthy_aspects\n\n"
        "Only return valid JSON. Do not include markdown."
    )
])

FINAL_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are a senior software architect. Merge code analysis outputs into one clean JSON document."
    ),
    (
        "user",
        "Merge the following partial analyses and complexity information into one final structured JSON.\n\n"
        "Partial analyses:\n{partial_analyses}\n\n"
        "Complexity:\n{complexity}\n\n"
        "Return JSON with these fields:\n"
        "- project_overview\n"
        "- technology_stack\n"
        "- architecture\n"
        "- modules\n"
        "- classes\n"
        "- methods\n"
        "- api_endpoints\n"
        "- complexity_summary\n"
        "- noteworthy_aspects\n"
        "- limitations\n\n"
        "Only return valid JSON. Do not include markdown."
    )
])


def extract_text(content) -> str:
    if isinstance(content, str):
        return content

    return "".join(
        block.get("text", "")
        for block in content
        if isinstance(block, dict) and block.get("type") == "text"
    )


def safe_json_loads(text: str) -> dict:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        cleaned = text.strip()

        if cleaned.startswith("```json"):
            cleaned = cleaned.replace("```json", "").replace("```", "").strip()
        elif cleaned.startswith("```"):
            cleaned = cleaned.replace("```", "").strip()

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            return {"raw_response": text}


MAX_CONCURRENCY = 5

CHUNK_CHAIN = CHUNK_PROMPT | llm
FINAL_CHAIN = FINAL_PROMPT | llm


def extract_knowledge(chunks: list[dict], complexity: dict) -> dict:
    total = len(chunks)
    inputs = [
        {"path": chunk["relative_path"], "code": chunk["content"]}
        for chunk in chunks
    ]

    print(f"Analyzing {total} chunk(s) with concurrency={MAX_CONCURRENCY}...")

    results_by_index = {}
    done = 0

    for index, response in CHUNK_CHAIN.batch_as_completed(
        inputs, config={"max_concurrency": MAX_CONCURRENCY}
    ):
        done += 1
        parsed_response = safe_json_loads(extract_text(response.content))

        if "file_path" not in parsed_response:
            parsed_response["file_path"] = chunks[index]["relative_path"]

        results_by_index[index] = parsed_response
        print(f"[{done}/{total}] analyzed {chunks[index]['relative_path']}")

    partial_results = [results_by_index[i] for i in range(total)]

    print("Merging partial analyses into final report...")

    accumulated = ""
    for token in FINAL_CHAIN.stream({
        "partial_analyses": json.dumps(partial_results, indent=2),
        "complexity": json.dumps(complexity, indent=2)
    }):
        accumulated += extract_text(token.content)
        print(".", end="", flush=True)

    print()

    return safe_json_loads(accumulated)
