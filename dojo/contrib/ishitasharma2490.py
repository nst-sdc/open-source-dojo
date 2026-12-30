def to_binary(n: int) -> str:
    """Return the binary representation of a non-negative integer as a string."""
    if n < 0:
        raise ValueError("Number must be non-negative")

    if n == 0:
        return "0"

    result = ""

    while n > 0:
        remainder = n % 2
        result = str(remainder) + result
        n = n // 2

    return result
