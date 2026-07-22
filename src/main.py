import argparse
from repo_loader import clone_repo
from file_filter import collect_code_files
from code_chunker import chunk_files
from complexity_analyzer import analyze_complexity
from llm_extractor import extract_knowledge
from json_writer import save_json


DEFAULT_REPO = "https://github.com/codejsha/spring-rest-sakila"


def main():
    parser = argparse.ArgumentParser(description="LLM Codebase Analyzer")
    parser.add_argument(
        "--repo",
        default=None,
        help="GitHub repository URL. If omitted, you'll be prompted for it."
    )
    parser.add_argument(
        "--output",
        default="outputs/analysis_output.json",
        help="Output JSON path"
    )

    args = parser.parse_args()

    repo_url = args.repo
    if not repo_url:
        repo_url = input(f"GitHub repository URL [{DEFAULT_REPO}]: ").strip()
        if not repo_url:
            repo_url = DEFAULT_REPO

    repo_path = clone_repo(repo_url)
    files = collect_code_files(repo_path)
    chunks = chunk_files(files)
    complexity = analyze_complexity(files)
    result = extract_knowledge(chunks, complexity)

    save_json(result, args.output)
    print(f"Analysis completed. Output saved to {args.output}")


if __name__ == "__main__":
    main()