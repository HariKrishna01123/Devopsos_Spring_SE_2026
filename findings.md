# Class 2 — Findings

## Configuration contract (the four rules)

| Key | Rule |
|---|---|
| `APP_PORT` | Whole number between **1024 and 65535**, inclusive |
| `DEBUG` | Must be exactly `false` |
| `DB_HOST` | Must be present and nonempty |
| `DB_PASSWORD` | Must be present and nonempty; its value must **never be displayed** |

## Defects in `messy.env`

Original configuration:

```ini
dbhost=localhost
DB_HOST=db
APP_PORT=hello
DEBUG=true
DB_PASSWORD=
```

### Identified defects

1. **Invalid data type:** `APP_PORT=hello` is text, not a whole number, so it is not a valid port.

2. **Debug policy violation:** `DEBUG=true`. Debug mode must be disabled for deployment because it can expose stack traces, internal information, and debugging interfaces.

3. **Empty required setting:** `DB_PASSWORD=` is present but empty. The database password must be present and nonempty.

4. **Duplicate concept / wrong spelling:** `dbhost` and `DB_HOST` both refer to the database host. However, the configuration contract specifically requires `DB_HOST`. The legacy key `dbhost` does not replace this requirement.

### Expected validation result

`DB_HOST=db` is valid and nonempty. Therefore, the validator should report exactly three errors for the supplied file:

- `APP_PORT`
- `DEBUG`
- `DB_PASSWORD`

The legacy `dbhost` entry should not be treated as a replacement for `DB_HOST`.

## Validation strategy

The validator checks all four required configuration settings:

- Checks that `APP_PORT` contains a whole number within the permitted range.
- Checks that `DEBUG` is exactly `false`.
- Checks that `DB_HOST` exists and is not empty.
- Checks that `DB_PASSWORD` exists and is not empty without displaying its value.

## Security considerations

- Never expose database passwords in terminal output or error messages.
- Use dummy credentials in example configuration files.
- Never commit actual production credentials to Git.
- Reject unsafe configuration before application deployment.

## Conclusion

The supplied `messy.env` contains three validation failures. The validator should identify these issues and reject the configuration with a nonzero exit code while keeping sensitive information protected.