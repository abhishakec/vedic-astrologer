# Contributing

Useful help: a wrong date or placement, a rule you can source, clearer wording, a new language, a layout bug, or a prompt where the skill goes wrong.

## Ground rules

- **No real birth details** in issues, tests or samples. Use made-up people.
- **Every rule needs a source.** Tables differ between schools, so link the one you used.
- **No softening, no scaring.** The page states what the calculation shows and points to real help. Changes that hide severe results, or that predict death, illness, infertility or divorce, will not be merged.

## Set up and check

```bash
pip install -r requirements.txt playwright
python3 evals/regress.py                # needs Chrome or Chromium
python3 evals/regress.py --no-browser   # calculations and build only
```

Every pull request must pass `evals/regress.py`.
