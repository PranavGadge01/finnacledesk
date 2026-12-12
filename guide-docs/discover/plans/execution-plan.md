# Execution Plan - Module 2: RAG over the Handbook

## Files to Change

### 1. `build_index.py`
**Function to implement:** `split_into_rules(text: str) -> list[dict]`

**Current state:** Raises `NotImplementedError`

**Changes:**
- Use `RULE_ID_PATTERN` regex to find all rule headings (finds both ID and title in groups 1 and 2)
- Extract text between consecutive headings, ignoring section headers
- Strip leading/trailing whitespace from each rule's text
- Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: `rule_id`, `title`, `text`, `full_content`

**Why:** This parses the handbook into separate passages for embedding. Each rule becomes one entry in the vector database.

### 2. `handbook_search.py`
**Function to implement:** `search(question: str) -> List[dict]`

**Current state:** Raises `NotImplementedError`

**Changes:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Query the collection with the question embedding, requesting TOP_K results
- For each result, calculate score as `max(0, min(1, 1 - distance))`
- Build passage dicts with: `rule_id`, `title`, `text`, `source` (from metadata), and `score`
- Return passages sorted best-first (already sorted by Chroma)

**Why:** This finds the handbook rules most relevant to a question by semantic similarity. The score tells us how confident the match is.

### 3. `handbook_search.py`
**Function to implement:** `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`

**Current state:** Raises `NotImplementedError`

**Changes:**
- Extract all rule IDs from passages into a set for fast lookup
- Use the `RULE_ID` regex to find all rule IDs in the reply text, in order
- Filter to keep only IDs that appear in the passages set
- Remove duplicates while preserving first-occurrence order
- Return the filtered list

**Why:** This prevents fabricated rule IDs from appearing as sources. If Gemini invents FIN-099, it won't be shown as a citation because the search never found it.

## Tests to Write

**No new test files needed.** The locked test file `tests/test_module2.py` already has comprehensive tests for all three functions:

- `test_the_handbook_splits_into_its_12_rules()` - Checks we get 12 rules with valid IDs
- `test_each_rule_has_its_id_title_and_text()` - Checks FIN-001 has correct boundaries
- `test_the_closest_rule_comes_first()` - Checks search returns best match first
- `test_passages_are_best_first_with_all_their_fields()` - Checks all passage fields and scores
- `test_only_rule_ids_the_search_found_are_kept()` - Checks filtering logic
- `test_a_made_up_rule_is_never_shown_as_a_source()` - Integration test with handler

## Tests to Run

After implementing the functions:

1. `uv run pytest tests/test_module2.py` - All tests pass (live test skipped)
2. `uv run build_index.py` - Ends with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` - Cites FIN-001
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` - No citation for FIN-099
5. `uv run check.py` - All checks pass

## What Will Not Be Done

- **No changes to the given parts:** `handler.py`, `main.py`, `ui/`, the download/embedding/storage in `build_index.py`, or the helper functions in `handbook_search.py` remain unchanged
- **No new dependencies:** Using only the existing libraries (chromadb 1.5.9, google-genai, etc.)
- **No configuration changes:** Keys stay in `.env`, Chroma settings unchanged
- **No additional features:** Only the three required functions, no extras like caching, ranking tweaks, or multi-language support

## Order of Implementation

1. **First:** `split_into_rules()` - Needed to build the index
2. **Second:** `search()` - Needed to query the index  
3. **Third:** `found_rule_ids()` - Filters the search results for display

This order follows the data flow: parse handbook → index it → search it → filter citations.
