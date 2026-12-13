import re


def tiktoken_counter(encoding="o200k_base"):
    import tiktoken
    enc = tiktoken.get_encoding(encoding)
    return lambda text: len(enc.encode(text))


# rough fallback so nothing breaks without tiktoken
def word_counter(text):
    return len(re.findall(r"\w+|[^\w\s]", text))


def default_counter():
    try:
        return tiktoken_counter()
    except Exception:
        return word_counter
