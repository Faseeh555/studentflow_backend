import re


def clean_text(text: str) -> str:
    text = str(text).lower()
    # keep + and # so that c++ and c# survive
    text = re.sub(r"[^a-z0-9+#. ]", " ", text)
    # drop full stops at the end of words, but keep node.js and .net
    text = re.sub(r"\.(?=\s|$)", " ", text)
    return re.sub(r"\s+", " ", text).strip()
