## Target Concrete Model

- Profile ID (e.g. `qwen-3.5-coder-32b`):
- Concrete model display name:

## Evidence Checklist

- [ ] Targets a single concrete model (no catch-all family regexes that misroute other generations)
- [ ] Official documentation sources cited in both `profiles.json` (`sources.official`) and `references/<family>.md`
- [ ] Community / empirical practices separated cleanly under `sources.community`
- [ ] Added positive + anti-misrouting test cases in `tests/test_profiles.py`
- [ ] Passed `python -B -X utf8 scripts/validate_profiles.py` and `python -B -X utf8 -m unittest discover -s tests -p "test_*.py"`
