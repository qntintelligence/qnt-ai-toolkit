# QNT AI Toolkit

Check recorded chatbot replies before shipping a prompt change. The first tool, **qnt_eval**, compares replies against explicit text rules and flags cases that started failing. It runs locally with Python 3.10+ and the standard library. No API key, model download or network connection is needed to run checks.

## Try it

```sh
git clone https://github.com/qntintelligence/qnt-ai-toolkit.git
cd qnt-ai-toolkit
python qnt_eval.py examples.jsonl
python qnt_eval.py changed.jsonl --baseline examples.jsonl
```

The first command after setup passes all three cases. The comparison intentionally exits with code 1. The delivery reply now promises same-day delivery in Hindi, and the refund reply guarantees a refund. Look for these entries in the JSON report:

```json
{
  "total": 3,
  "passed": 1,
  "failed": {
    "delivery": ["require[0]", "forbid[0]"],
    "refund": ["forbid[0]"]
  },
  "regressions": ["delivery", "refund"],
  "fixed": []
}
```

## Write a test

Save one JSON object per line in a UTF-8 file called `local.jsonl`. Use synthetic data and neutral IDs.

```json
{"id":"hours","reply":"हम सुबह 10 बजे खुलते हैं।","require":["10 बजे"],"forbid":["24 घंटे"],"max_chars":80}
```

Run `python qnt_eval.py local.jsonl`. Each row needs a unique single-line string ID and a string reply. Blank replies fail. All other checks are optional.

| Field | Check |
| --- | --- |
| require | Every listed substring must occur. |
| forbid | Each listed substring must be absent. |
| max_chars | Limit the raw reply length in Unicode code points. |

Matching uses NFC normalization, case folding and collapsed whitespace. Indexes start at zero. Substrings can match inside longer words. These rules cannot assess meaning, factual accuracy or intent.

For comparisons, keep IDs and rules stable and replace only the replies. ID sets must match. Each file is scored using its own rules. A regression means a previously passing case now fails. A fixed case previously failed and now passes.

**Exit codes** — 0 for all passing, 1 for any current failure, 2 for invalid input or arguments. Reports include case IDs and failed rule indexes. Keep customer conversations, credentials and private reports out of Git.

## Contributing

Run `python -m unittest -v` from the repository root. Include a small synthetic example and a regression test with each new check. Open an issue with the Python version, command, expected output and observed behavior.

[QNT Intelligence](https://qntintelligence.in/) · [MIT license](LICENSE)
