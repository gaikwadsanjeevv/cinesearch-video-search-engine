# Architecture and design decisions

## Data flow
At import, FastAPI loads the JSON catalog and builds a read-only index. Requests tokenize query text and traverse each term's postings list, filter eligible genre IDs, accumulate BM25 contributions, sort by score descending then title/ID, and slice the requested page. Blank queries browse the catalog alphabetically. Unknown nonblank queries return no matches.

## Ranking
For term t and document d:
`IDF(t) = ln(1 + (N - df(t) + 0.5)/(df(t) + 0.5))`.
Contribution = `IDF(t) * tf*(k1+1)/(tf+k1*(1-b+b*dl/avgdl))`.
Defaults k1=1.5 and b=0.75. Title text is indexed twice to increase its term frequency; this is a simple heuristic, not BM25F. Query terms are deduplicated; match semantics are OR. Genre is a filter, not a change to corpus statistics.

## Complexity
Build O(T) for T indexed tokens. Search scans the catalog to build the eligible ID set, visits matching postings, then sorts M matched documents: O(N + P + M log M), memory O(N + M) per request. Autocomplete scans titles O(N) plus sorting matches; a trie or edge n-gram index would improve larger catalogs.

## Reliability and security
Input limits bound individual query size and response page size. Render API values as text nodes, not HTML. The static catalog avoids network dependencies. No user data is collected. The service is unauthenticated and does not implement rate limiting or production observability.

## Testing strategy
Unit tests cover tokenizer, ranking and deterministic behavior. API tests verify filters, pagination, autocomplete, validation, health and static assets. No browser automation or load benchmark is claimed. Next: labeled relevance queries with precision@k/nDCG, typo handling, index refresh and distributed storage.
