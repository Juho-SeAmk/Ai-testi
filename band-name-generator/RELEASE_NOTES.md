# Release v1.0.0 — Band Name Generator

Date: 2025-12-27

## Highlights
- Initial complete implementation of the Band Name Generator (Flask)
- Google AI Studio integration implemented (uses `GOOGLE_AI_API_KEY` env var)
- Robust fallback generator when API or key are missing
- Prompt design and validation rules (≤3 words, ≤30 chars, uniqueness)
- Web UI with copy-to-clipboard per-name, "Copy all" and "Download .txt" features
- Unit test suite (10 tests) — all passing locally
- Dockerfile included for containerized deployment

## Notes for release
- PLEASE revoke any API keys you pasted into chat or committed accidentally and create a new restricted key. Store the new key in your environment or a secrets manager.
- To create a GitHub release (locally):

```bash
# commit all changes
git add .
git commit -m "chore(release): v1.0.0"
# tag and push
git tag -a v1.0.0 -m "Release v1.0.0"
git push && git push --tags
```

- Consider adding a GitHub Release with the tag `v1.0.0` and attaching `report.pdf` if you generate it.

## Next actions suggested
- Create `report.pdf` from `REPORT.md` for course submission
- Configure deployment (Cloud Run / Heroku) and use a secret store for the API key
- Add rate limiting and usage metrics if the app is going to be used publicly
