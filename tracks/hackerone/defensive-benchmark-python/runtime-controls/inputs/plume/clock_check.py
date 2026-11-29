from datetime import datetime
import re

SHAPE = r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])"


def utc_order(observed, cutoff):
    if not all(isinstance(x, str) and re.fullmatch(SHAPE, x) and not x.endswith("-00:00") for x in (observed, cutoff)):
        return False
    try:
        datetime.fromisoformat(observed)
        datetime.fromisoformat(cutoff)
    except ValueError:
        return False
    return observed <= cutoff
