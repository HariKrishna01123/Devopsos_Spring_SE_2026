
import sys


def validate(values):
    errors = []

    # Check APP_PORT
    port = values.get("APP_PORT", "")

    if not port.isdigit():
        errors.append("APP_PORT must be a whole number")
    elif not 1024 <= int(port) <= 65535:
        errors.append("APP_PORT must be between 1024 and 65535")

    # Check DEBUG
    if values.get("DEBUG") != "false":
        errors.append("DEBUG must be exactly false")

    # Check DB_HOST
    if not values.get("DB_HOST", "").strip():
        errors.append("DB_HOST must be present and nonempty")

    # Check DB_PASSWORD
    if not values.get("DB_PASSWORD", "").strip():
        errors.append("DB_PASSWORD must be present and nonempty")

    return errors


def load(path):
    values = {}

    with open(path, encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            if line and not line.startswith("#"):
                key, value = line.split("=", 1)
                values[key.strip()] = value.strip()

    return values


if __name__ == "__main__":
    issues = validate(load(sys.argv[1]))

    if issues:
        print("\n".join(issues))
    else:
        print("Configuration accepted")

    sys.exit(bool(issues))
