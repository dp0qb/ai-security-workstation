def time_eligible(age, maximum):
    return type(age) is int and 0 <= age <= maximum


def evidence_ready(records, requirements):
    return any(records.get(name) is True for name in requirements)
