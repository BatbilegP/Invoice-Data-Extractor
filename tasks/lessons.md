# Lessons Learned

## How to use this file
Every time Claude Code makes a mistake or you discover a bug,
log it here with the fix. Claude reads this file and avoids repeating mistakes.

Format:
```
## YYYY-MM-DD
**Bug**: what went wrong
**Fix**: what fixed it
**Rule**: the rule to follow going forward
```

---

## Template (delete this when you add real entries)

## 2026-04-12
**Bug**: Example — Claude API returned JSON with extra text before the opening brace
**Fix**: Strip everything before first `{` and after last `}` before parsing
**Rule**: Always sanitize Claude's response before json.loads() — never assume pure JSON
