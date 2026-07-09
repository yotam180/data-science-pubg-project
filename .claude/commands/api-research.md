**# Research External API**  
  
  
Your job is to research an external API described, provided, or referenced by the user.  
  
  
**## Phase 1: Documentation Gathering**  
  
  
1. Find 3-5 official documentation sources (REST API reference, authentication guide, rate limits, SDKs, etc.)  
2. Identify the authentication method (OAuth, API Key, Basic Auth, etc.)  
3. Note any SDK/client libraries available  
  
  
**## Phase 2: Entity Discovery**  
  
  
For each core entity the user asks about:  
  
  
1. **Endpoint**: What's the REST endpoint? (GET /api/v1/tickets, etc.)  
2. **Parameters**: What query parameters are available?  
- Filtering: What fields can be filtered? What operators?  
- Pagination: Offset/limit? Cursor-based? Page numbers?  
- Sorting: What fields can be sorted?  
- Field selection: Can you request specific fields?  
3. **Response structure**: Document the response shape with REAL examples  
4. **Rate limits**: What are the limits? How are they communicated?  
  
  
**## Phase 3: Live API Exploration (if credentials provided)**  
  
  
If the user provides credentials or a test environment:  
  
  
1. Write exploration scripts in `src/play/explore_{integration}_{entity}.py`  
2. Run via Docker: `docker compose exec backend python -m play.explore_{integration}_{entity}`  
3. Document the ACTUAL response structure (not just what docs say)  
4. Note any discrepancies between docs and reality  
5. Test edge cases: empty responses, pagination boundaries, error responses  
  
  
**## Phase 4: Data Analysis**  
  
  
For each entity type, analyze like a data analyst:  
  
  
1. **Field population analysis**: Which fields are actually populated vs always null?  
2. **Value examples**: Show 3-5 real values for each important field  
3. **Relationships**: How does this entity relate to others? What foreign keys exist?  
4. **Statistics**: How many records? Date ranges? Common values?  
  
  
**## Phase 5: Related APIs & Recommendations**  
  
  
1. **Related entities**: What other entities does this connect to?  
2. **Core entities to implement first**: What's the MVP?  
3. **Field mapping**: Which API fields map to which Vyper fields?  
4. **Sync strategy**: Full sync? Incremental? Webhooks available?  
5. **Permission requirements**: What API scopes/roles are needed?  
  
  
**## Output Format**  
  
  
Write results to `docs/research/{api-name-or-slug}.md`:  
  
  
````markdown  
**# {API Name} Research**  
  
  
**## Overview**  
  
  
- Base URL:  
- Authentication:  
- Rate Limits:  
- Documentation: [link1], [link2], ...  
  
  
**## Entities**  
  
  
**### {Entity Name}**  
  
  
**Endpoint**: `GET /api/v1/{entity}`  
  
  
**Query Parameters**:  
| Parameter | Type | Description | Example |  
|-----------|------|-------------|---------|  
| ... | ... | ... | ... |  
  
  
**Response Example** (REAL, not hypothetical):  
  
  
```json  
{ actual response here }  
```  
````  
  
  
**Field Analysis**:  
| Field | Type | Population Rate | Example Values |  
|-------|------|-----------------|----------------|  
| ... | ... | 95% | "value1", "value2" |  
  
  
**Accessibility**: ✅ Confirmed working / ❌ 403 Forbidden (needs X role)  
  
  
**## Related APIs**  
  
  
- {Related API 1}: ...  
- {Related API 2}: ...  
  
  
**## Recommendations**  
  
  
- Priority entities: ...  
- Required permissions: ...  
- Sync approach: ...  
  
  
```  
  
  
## Critical Rules  
  
  
1. **PROOF REQUIRED**: Every field you document must have evidence from an actual API call  
2. **NO HALLUCINATIONS**: If you can't verify a field exists, say "unverified from docs"  
3. **SHOW YOUR WORK**: Include the actual commands you ran and their output  
4. **ACCESSIBILITY MATTERS**: Clearly mark what we CAN access vs what requires elevated permissions  
  
  
---  
  
  
⚠️ **CRITICAL SAFETY WARNING** ⚠️  
  
  
NEVER make any requests that perform WRITE/MODIFY operations - the API keys belong to REAL CUSTOMERS, so we cannot, under any circumstance, change, modify, or interfere with their day-to-day experience with their product.  
  
  
I cannot stress enough how IMPORTANT this is.  
  
  
```