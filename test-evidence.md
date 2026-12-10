# Class 02 — Configuration Validation Test Evidence

**Run date:** 2026-12-10 · **Python 3.12.1** · **Windows 11 (Command Prompt)**

## Exit codes

| Code | Meaning |
|---:|---|
| `0` | Configuration accepted |
| `1` | Configuration rejected (one or more validation rules broken) |

## How a peer can reproduce the tests

From the repository root, run the following commands:

```powershell
py validator.py valid.env.example
echo %ERRORLEVEL%

py validator.py messy.env
echo %ERRORLEVEL%

py validator.py bad-port.env
echo %ERRORLEVEL%

py validator.py bad-debug.env
echo %ERRORLEVEL%
```

Expected exit codes:

- Valid configuration: `0`
- Invalid configurations: `1`

A successful test means the validator produced the expected result. Invalid configurations must be rejected, and valid configurations must be accepted.

## Manual test results: 1 success, 3 failures

### Test 1 — Valid configuration

```text
> py validator.py valid.env.example
Configuration accepted

> echo %ERRORLEVEL%
0
```

**Expected:** Configuration accepted, exit code 0.

**Result: PASS**

### Test 2 — Original broken configuration

```text
> py validator.py messy.env
APP_PORT must be a whole number
DEBUG must be exactly false
DB_PASSWORD must be present and nonempty

> echo %ERRORLEVEL%
1
```

**Expected:** Invalid configuration rejected, exit code 1.

**Result: PASS**

### Test 3 — Invalid port

```text
> py validator.py bad-port.env
APP_PORT must be between 1024 and 65535

> echo %ERRORLEVEL%
1
```

**Input:** APP_PORT=80

**Expected:** Port outside the permitted range rejected, exit code 1.

**Result: PASS**

### Test 4 — Invalid debug setting

```text
> py validator.py bad-debug.env
DEBUG must be exactly false

> echo %ERRORLEVEL%
1
```

**Input:** DEBUG=true

**Expected:** Debug setting rejected, exit code 1.

**Result: PASS**

## Test summary

| File | What it tests | Expected | Actual | Result |
|---|---|---:|---:|---|
| `valid.env.example` | All four rules satisfied | 0 | 0 | PASS |
| `messy.env` | Multiple configuration defects | 1 | 1 | PASS |
| `bad-port.env` | Port 80 outside permitted range | 1 | 1 | PASS |
| `bad-debug.env` | DEBUG=true | 1 | 1 | PASS |

**Result: 4/4 tests passed.**

## Secret handling

- Password validation errors identify `DB_PASSWORD` without displaying its value.
- Dummy values are used in example configuration files.
- No real database credentials should be committed to Git.
- Error messages must never expose passwords.

## Peer review



- **Reviewer:**
- **Date:**
- **Negative test reproduced:**
- **Comment:**
- **My response / follow-up improvement:**
- **Follow-up commit:**

## Conclusion

The configuration validator successfully accepts valid configuration and rejects invalid configuration.

All four manually executed test cases produced the expected results and exit codes. The validator identifies configuration problems without exposing password values.