# Requirements - Module 2: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook as the source of truth instead of Gemini's general knowledge. The desk must search the handbook, find relevant rules by semantic meaning, provide those rules as context to Gemini, and show only real rule IDs as sources—never fabricated ones.

## Functional Requirements

### FR1: Parse handbook into separate rules
**What:** The `split_into_rules()` function splits the handbook text into individual rules, with each rule extracted as a separate passage for embedding.

**Details:**
- Each rule starts with a heading matching the pattern `### **[RULE_ID] [Title]**` (e.g., `### **FIN-001 Meals**`)
- A rule's text includes everything from the end of its heading to the start of the next rule's heading
- Section headers (like `## Expense rules`) between rules are ignored—not included in any rule's text
- Each rule is returned as a dict with: `rule_id`, `title`, `text` (trimmed of leading/trailing whitespace), and `full_content` (formatted as `"{rule_id} {title}\n\n{text}"`)
- The handbook contains exactly 12 rules

**Test:** `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` pass, confirming 12 rules are extracted with correct boundaries.

### FR2: Search handbook by semantic similarity
**What:** The `search()` function finds the TOP_K (5) handbook passages closest to a question by meaning, using embeddings and cosine similarity.

**Details:**
- Takes a question string as input
- Embeds the question using `embed_question()` (Gemini with RETRIEVAL_QUERY task type)
- Queries the Chroma collection using `open_collection()` with the question embedding
- Returns up to TOP_K passages, sorted by relevance (best match first)
- Each passage dict includes: `rule_id`, `title`, `text`, `source` (from metadata), and `score` (0 to 1)
- Score is calculated as `1 - cosine_distance`, clamped to [0, 1] range
- If fewer than TOP_K matches are found, returns whatever was found (0 to TOP_K-1 items)

**Test:** `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` pass, confirming correct ordering and score calculation.

### FR3: Filter citations to real rule IDs only
**What:** The `found_rule_ids()` function extracts rule IDs that appear in Gemini's reply AND were actually found by the search, preventing fabricated citations.

**Details:**
- Takes two inputs: the reply text from Gemini, and the list of passages the search found
- Scans the reply for all rule IDs matching the pattern `[A-Z]+-\d{3}` (e.g., FIN-001, AUTO-001)
- Returns only the rule IDs that appear in BOTH the reply AND the passages list
- If a rule ID appears multiple times in the reply, includes it only once at its first occurrence
- Matching is case-sensitive (FIN-001 only, not fin-001)
- Returns IDs in the order they first appear in the reply
- No AI call—pure Python string processing and filtering

**Test:** `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()` pass, confirming fabricated IDs are filtered out.

## Guardrails

### GR1: No fabricated sources
**Risk:** Gemini might generate plausible-sounding but nonexistent rule IDs (e.g., FIN-099) in its answer, misleading users who trust the citations.

**Enforcement:** The `found_rule_ids()` function acts as a filter, checking every rule ID in the reply against the passages the search actually found. Only IDs present in the search results are returned to `handler.py` for display as citations. This is enforced in code—no reliance on Gemini to "follow instructions."

**Test:** Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify no citation appears for FIN-099 in the response JSON.

### GR2: No rule text overlap
**Risk:** If rule text boundaries are wrong, one rule might include the next rule's content, causing the wrong rule to be cited or indexed.

**Enforcement:** The `split_into_rules()` function uses the RULE_ID_PATTERN to find heading positions and extracts text only between consecutive headings. Each rule's text ends where the next rule's heading begins. Section headers between rules are skipped, not included in any rule.

**Test:** `test_each_rule_has_its_id_title_and_text()` checks that FIN-001 text contains "2,500" (its own limit) but not "FIN-003" (the next rule's ID).

### GR3: Stable score range
**Risk:** If Chroma returns unexpected distance values (negative, > 2), unclamped scores could break the confidence calculation or cause UI errors.

**Enforcement:** The `search()` function clamps every score to [0, 1] using `max(0, min(1, 1 - distance))`, ensuring scores are always valid even if floating-point rounding causes edge cases.

**Test:** `test_passages_are_best_first_with_all_their_fields()` verifies all scores are between 0 and 1.

## How Requirements Are Tested

| Requirement | Test Method |
|-------------|-------------|
| FR1: Parse rules | `pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` and `::test_each_rule_has_its_id_title_and_text` |
| FR2: Search by similarity | `pytest tests/test_module2.py::test_the_closest_rule_comes_first` and `::test_passages_are_best_first_with_all_their_fields` |
| FR3: Filter citations | `pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` and `::test_a_made_up_rule_is_never_shown_as_a_source` |
| GR1: No fabricated sources | Manual: `uv run ask.py "What does rule FIN-099 say?" --as E012` - verify no FIN-099 citation |
| GR2: No text overlap | Covered by `test_each_rule_has_its_id_title_and_text` |
| GR3: Stable scores | Covered by `test_passages_are_best_first_with_all_their_fields` |
| Integration | `uv run build_index.py` ends with "Rules indexed: 12" |
| Integration | `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 only |
| Integration | `uv run check.py` all checks pass |
