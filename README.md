# Codebase LLM Analyzer

Clones a repo, chunks the source files, sends them to Claude for analysis, and writes a
single structured JSON report describing the project.

## Pipeline

1. `repo_loader.py` — clones the target repo into `workspace/repo`.
2. `file_filter.py` — walks the repo, keeps `.java`, `.xml`, `.properties`, `.yml`, `.yaml`,
   `.md` files, skips `.git`, `target`, `build`, `.idea`, `.mvn`, `__pycache__`.
3. `code_chunker.py` — splits any file over ~3500 tokens into smaller chunks so nothing
   sent to the model exceeds its context comfortably. Token counts here are estimated with
   `tiktoken` (OpenAI's tokenizer) as a cheap local proxy — it's not Claude's actual
   tokenizer, so chunk boundaries are approximate, not exact.
4. `complexity_analyzer.py` — parses each `.java` file with `javalang` and computes
   cyclomatic complexity per method/constructor by counting decision points (`if`, `for`,
   `while`, `do`, `switch` case, `catch`, ternary, `&&`/`||`).
5. `llm_extractor.py` — sends each chunk to Claude (via `langchain-anthropic`) with a prompt
   asking for structured JSON (purpose, classes, methods, endpoints, dependencies, etc.),
   then does a second pass that merges all the partial results plus the complexity data into
   one final JSON document.
6. `json_writer.py` — writes the result to `outputs/analysis_output.json`.

Run with:

```sh
venv/bin/python src/main.py --repo <github-url> --output outputs/analysis_output.json
```

If `--repo` is omitted, you're prompted for a URL at runtime; pressing enter without typing
one falls back to `https://github.com/codejsha/spring-rest-sakila`.

## Model

Claude Sonnet 5 (`claude-sonnet-5`), invoked through LangChain's `ChatAnthropic`. Chosen for
a good balance of code comprehension quality and cost/latency over per-file, high-volume
calls. Requires `ANTHROPIC_API_KEY` in `.env`.

## Best practices applied

- Chunking keeps individual LLM requests within token limits instead of truncating files.
- Per-chunk analysis calls run concurrently (`max_concurrency=5` via
  `chain.batch_as_completed`) instead of one at a time, with progress printed per file.
- The final merge call is streamed so long-running requests don't look hung.
- LLM output is expected to be raw JSON; `safe_json_loads` strips markdown code fences if
  the model wraps its answer in them, and falls back to `{"raw_response": ...}` rather than
  crashing if the response still isn't valid JSON.

## Known limitations

- Chunk token counts are estimated with `tiktoken`, not Claude's own tokenizer, so they're
  approximate.
- The final merge step sends all partial per-file analyses to the model in one request. On a
  large repo this can itself become a large prompt; there's no secondary chunking of the
  merge step.
- No retry/backoff logic beyond what the Anthropic SDK does by default — a single failed
  chunk request will surface as an exception and stop the run.
- No tests.
