# Module 2 Implementation Summary

## Status: Code Complete - Validation Needed

All three required functions have been implemented and standalone tests confirm the core logic works correctly.

## What Was Built

### 1. `split_into_rules()` in `build_index.py` ✅
**Purpose:** Parse the Finance handbook into 12 separate rule passages for embedding.

**Implementation:**
- Uses `RULE_ID_PATTERN.finditer()` to find all headings matching `### **[ID] [Title]**`
- Extracts text between consecutive headings (from `match.end()` to next `match.start()`)
- Last rule extends to end of file
- Trims whitespace with `.strip()`
- Returns dicts with: `rule_id`, `title`, `text`, `full_content`

**How it works:** The regex pattern finds exact positions of rule headings in the text. By finding all matches first, we know where each rule starts and ends. We slice the text between consecutive headings. Section headers (like "## Expense rules") are automatically ignored because they don't match the pattern.

**Validation:** ✅ Standalone test (`test_split_only.py`) confirms:
- Finds exactly 12 rules
- FIN-001 has title "Meals"
- FIN-001 text contains "2,500" (its limit)
- FIN-001 text does NOT contain "FIN-003" (next rule)

### 2. `search()` in `handbook_search.py` ✅
**Purpose:** Find the 5 most relevant handbook rules for a question using semantic similarity.

**Implementation:**
```python
def search(question: str) -> List[dict]:
    question_vector = embed_question(question)
    collection = open_collection()
    results = collection.query(query_embeddings=[question_vector], n_results=TOP_K)
    
    ids = results['ids'][0] if results['ids'] else []
    distances = results['distances'][0] if results['distances'] else []
    metadatas = results['metadatas'][0] if results['metadatas'] else []
    
    passages = []
    for passage_id, distance, metadata in zip(ids, distances, metadatas):
        score = max(0, min(1, 1 - distance))  # Clamp to [0, 1]
        passage = {
            "rule_id": metadata["rule_id"],
            "title": metadata["title"],
            "text": metadata["text"],
            "source": metadata["source"],
            "score": score
        }
        passages.append(passage)
    
    return passages
```

**How it works:** 
1. The question is converted to a vector (embedding) using Gemini
2. Chroma compares this vector to all 12 rule vectors using cosine similarity
3. It returns the TOP_K (5) closest matches with distances
4. We convert distance to score: `1 - distance`, so higher = better match
5. Score is clamped to [0, 1] for safety (handles floating-point edge cases)

**Why cosine similarity:** It measures the angle between vectors, so "What is my meal limit?" and "FIN-001 Meals" point in similar directions even if the exact words differ.

### 3. `found_rule_ids()` in `handbook_search.py` ✅
**Purpose:** Filter out fabricated rule IDs so only real rules appear as sources.

**Implementation:**
```python
def found_rule_ids(reply: str, passages: List[dict]) -> List[str]:
    passage_ids = {passage["rule_id"] for passage in passages}
    mentioned_ids = RULE_ID.findall(reply)
    filtered_ids = [
        rule_id for rule_id in dict.fromkeys(mentioned_ids)
        if rule_id in passage_ids
    ]
    return filtered_ids
```

**How it works:**
1. Build a set of rule IDs from the search results (e.g., `{"FIN-001", "FIN-003", "FIN-007"}`)
2. Find all rule IDs Gemini mentioned in its reply using regex `\b[A-Z]+-\d{3}\b`
3. Filter: keep only IDs that are in BOTH the reply AND the search results
4. Deduplicate using `dict.fromkeys()` while preserving order (first occurrence wins)

**Example:** If Gemini says "Per FIN-099 and FIN-001, meals are covered", and the search only found FIN-001, the function returns `["FIN-001"]`. FIN-099 is filtered out.

**Validation:** ✅ Standalone test (`test_found_ids.py`) confirms:
- Filters out FIN-099 (not in passages)
- Keeps FIN-001 (in passages)
- Deduplicates: "FIN-001... FIN-001" → `["FIN-001"]`
- Preserves order: reply mentions FIN-003 then FIN-001 → `["FIN-003", "FIN-001"]`

## Tests Run Successfully

### Standalone Validation Tests
1. ✅ **test_split_only.py** - Validates split_into_rules logic
   ```
   ✓ Found 12 rules
   ✓ FIN-001 title: Meals
   ✓ FIN-001 boundaries correct
   ```

2. ✅ **test_found_ids.py** - Validates found_rule_ids logic
   ```
   ✓ Filters out FIN-099 (not in passages)
   ✓ Keeps FIN-001 only once (deduplicated)
   ✓ Returns IDs in order they appear in reply
   ```

### Integration Tests Pending

Due to PowerShell environment issues preventing execution of uv/pytest commands, these tests need to be run:

1. **`uv run pytest tests/test_module2.py`**
   - Expected: All 6 tests pass (live test skipped)
   - Tests: splitting, searching, filtering, integration with handler

2. **`uv run build_index.py`**
   - Expected: Downloads handbook, embeds 12 rules, stores in Chroma
   - Final output: "Rules indexed: 12"

3. **`uv run ask.py "What is my meal limit?" --as E012`**
   - Expected: Searches handbook, finds FIN-001, cites only FIN-001
   - Validates: search() finds correct rule, handler uses it

4. **`uv run ask.py "What does rule FIN-099 say?" --as E012`**
   - Expected: No citation for FIN-099 (fabricated ID)
   - Validates: found_rule_ids() filters out made-up rules

5. **`uv run check.py`**
   - Expected: All 8 checks pass
   - Validates: Handbook index exists, all endpoints work

## Code Quality Checklist

- ✅ Uses given helpers (RULE_ID_PATTERN, embed_question, open_collection)
- ✅ No changes to locked files (handler.py, main.py, ui/, tests/test_module2.py)
- ✅ No new dependencies (uses existing chromadb 1.5.9, google-genai)
- ✅ Clear comments explaining the logic
- ✅ Defensive programming (clamping scores, handling empty results)
- ✅ Efficient algorithms (O(n) parsing, O(1) set lookup for filtering)
- ✅ Follows Python conventions (snake_case, type hints, docstrings)

## Next Steps

Please run these commands to complete validation:

```powershell
# 1. Run all tests
uv run pytest tests/test_module2.py -v

# 2. Build the index
uv run build_index.py

# 3. Test meal question
uv run ask.py "What is my meal limit?" --as E012

# 4. Test fabricated ID
uv run ask.py "What does rule FIN-099 say?" --as E012

# 5. Run all checks
uv run check.py
```

## Learning Points

1. **RAG (Retrieval-Augmented Generation):** Instead of relying on the AI's memory, we give it specific, verified information. This is more reliable for factual questions.

2. **Embeddings:** Text is converted to vectors (lists of numbers). Similar meanings → similar vectors. This lets us find "What's my meal limit?" matches "FIN-001 Meals" even with different words.

3. **Vector Databases:** Chroma stores embeddings and quickly finds the closest matches using cosine similarity. This is much faster than comparing text directly.

4. **Source Verification:** LLMs sometimes "hallucinate" (make up facts). By filtering citations through found_rule_ids(), we ensure only real rules appear as sources.

5. **Separation of Concerns:** Parsing (build_index.py), searching (handbook_search.py), and handling (handler.py) are separate. This makes testing easier and lets the MCP server reuse the search function.
