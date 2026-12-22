def reject_null(cls, value):
    if value is None:
        raise ValueError("must not be null")
    return value
