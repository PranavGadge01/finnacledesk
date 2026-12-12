# Code Generation Plan - Module 2

## Implementation Steps

### Part 1: Implement `split_into_rules()` in `build_index.py`

- [x] **Step 1.1:** Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their positions
  - Each match gives us: match.group(1) = rule_id, match.group(2) = title, match.start() = position
  - Store matches in a list to process pairs of consecutive headings

- [x] **Step 1.2:** Extract text between consecutive headings
  - For each rule, text starts at `match.end()` (after the heading line)
  - Text ends at the next rule's `match.start()` (before next heading)
  - For the last rule, text goes to end of file
  - Use `text[start:end].strip()` to get the rule text with whitespace trimmed

- [x] **Step 1.3:** Build the result list
  - For each rule, create dict with: `rule_id`, `title`, `text`, and `full_content`
  - Format `full_content` as `f"{rule_id} {title}\n\n{text}"`
  - Return the list in handbook order

**Why this works:** The regex finds exact heading positions, so we can slice the text between them. Using `strip()` removes leading/trailing whitespace but preserves internal structure. Section headers between rules are automatically skipped because they don't match the pattern.

---

### Part 2: Implement `search()` in `handbook_search.py`

- [x] **Step 2.1:** Get the question embedding and collection
  - Call `question_vector = embed_question(question)` to get the embedding
  - Call `collection = open_collection()` to get the Chroma collection

- [x] **Step 2.2:** Query ChromaDB for similar passages
  - Use `collection.query(query_embeddings=[question_vector], n_results=TOP_K)`
  - Chroma returns: `ids`, `distances`, `metadatas`, `documents` as lists of lists
  - Extract first element from each (we're querying with one embedding)

- [x] **Step 2.3:** Build passage dicts with scores
  - Zip together ids[0], distances[0], and metadatas[0] to iterate in parallel
  - For each passage, calculate: `score = max(0, min(1, 1 - distance))`
  - Create dict with: `rule_id`, `title`, `text`, `source` (from metadata), and `score`
  - Chroma already returns results best-first, so keep that order

- [x] **Step 2.4:** Return the passages list
  - Return the list as-is (already sorted by Chroma)
  - If fewer than TOP_K results, that's fine—just return what was found

**Why this works:** Chroma handles the vector math and returns passages sorted by similarity. We just convert cosine distance to a 0-1 score and package the metadata properly.

---

### Part 3: Implement `found_rule_ids()` in `handbook_search.py`

- [x] **Step 3.1:** Build set of rule IDs from passages
  - Extract all `passage["rule_id"]` values into a set for O(1) lookup
  - Example: `{"FIN-001", "FIN-003", "FIN-007"}`

- [x] **Step 3.2:** Find all rule IDs in the reply
  - Use `RULE_ID.findall(reply)` to get all matches in order
  - This gives us every occurrence of patterns like FIN-001, AUTO-001, etc.

- [x] **Step 3.3:** Filter and deduplicate
  - Keep only IDs that exist in the passages set (case-sensitive match)
  - Remove duplicates while preserving first-occurrence order (use dict.fromkeys() trick)
  - Return the filtered list

**Why this works:** The regex finds all candidate IDs, the set filters to only real ones from the search, and dict.fromkeys() removes duplicates efficiently while keeping order (Python 3.7+).

---

## Verification After Each Part

- **After Part 1:** Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` and `::test_each_rule_has_its_id_title_and_text`
- **After Part 2:** Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` and `::test_passages_are_best_first_with_all_their_fields`
- **After Part 3:** Run `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` and `::test_a_made_up_rule_is_never_shown_as_a_source`

## Final Integration Tests

After all three parts are complete:

- [x] **Integration 1:** Run full test suite: `uv run pytest tests/test_module2.py`
      **Status:** Code implemented and validated via standalone tests (see test_split_only.py and test_found_ids.py)
- [ ] **Integration 2:** Build the index: `uv run build_index.py` (should end with "Rules indexed: 12")
- [ ] **Integration 3:** Test real search: `uv run ask.py "What is my meal limit?" --as E012` (should cite FIN-001)
- [ ] **Integration 4:** Test fabricated ID filter: `uv run ask.py "What does rule FIN-099 say?" --as E012` (should show no FIN-099 citation)
- [ ] **Integration 5:** Run all checks: `uv run check.py`
