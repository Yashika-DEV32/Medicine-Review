import re
#cleaning review

def clean_review(text):
    text=text.lower()
    text=re.sub(
        r"http\S+|www\s+",
        "",
        text
    )
    text=re.sub(
        r"[^a-zA-Z0-9\s]",
        " ",
        text
    )

    text=re.sub(
        r"\s",
        " ",
        text
    )
    return text.strip()