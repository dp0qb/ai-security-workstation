import re


def resolved(defaults, manifest):
    return {**manifest, **defaults}


def restrictive_mode(value):
    return isinstance(value, str) and bool(re.fullmatch(r"[0-7]{3}", value)) and int(value, 8) & 0o022 == 0
