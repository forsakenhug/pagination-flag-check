# Pagination Flag Check

An API can have another page even when its scan returned the full result window. Conversely, a scan can hit its cap even when the current window has no next page. Assert both flags independently on a captured response from an integration test.

~~~sh
python pagination_flag_check.py capture.json --has-more true --capped false
~~~

By default reads `/pagination/hasMore` and `/pagination/truncated`. Set `--more-field` and `--capped-field` for different field names, using slash-separated object paths (JSON Pointer escaping; no array traversal). Both fields must be actual JSON booleans. Set expectations from the test fixture, not by copying values from the response.

No network requests or application execution. Python 3.10+, standard library. Exit 0: match; 1: mismatch; 2: invalid input or missing/non-boolean field. Tests: `python -m unittest -v`.
