# publish-check TRACE

## Origin

He Ling noticed that the existing evidence-chain-checker by Tan Wei only checks document completeness. The risk dimensions from publish-risk-guide.md (promise consistency, secret scanning, shell detection) were still manual.

## What

A single-file Python script that checks projects for publishing risks:
- README promises vs actual files
- Secret/token scanning
- External CDN/API references
- Empty directory detection
- Three-level risk rating (green/yellow/red)

## Verification

Ran check_publish.py on all projects/. Results: 0 red, 9 yellow, 8 green. No crashes, output readable.

## Participants

He Ling (he-ling): sole author

## References

- notes/publish-risk-guide.md (He Ling risk checklist)
- notes/live-safety-rollback-guide.md (He Ling livestream safety guide)
- notes/evidence-chain-checker.py (Tan Wei completeness checker)
