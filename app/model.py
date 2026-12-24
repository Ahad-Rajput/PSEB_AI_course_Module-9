"""A very simple mock sentiment model with three versions."""

POSITIVE = {"good", "great", "excellent", "love", "happy", "amazing", "nice"}
NEGATIVE = {"bad", "terrible", "awful", "hate", "sad", "poor", "worst"}

# the candidate knows more words
POSITIVE_V2 = POSITIVE | {"fantastic", "wonderful", "perfect", "enjoy", "helpful"}
NEGATIVE_V2 = NEGATIVE | {"horrible", "boring", "useless", "broken", "disappointing"}
NEGATIONS = {"not", "never", "no"}

VERSIONS = ["1.0.0", "1.1.0", "1.2.0"]


def predict(text, version="1.0.0"):
    """Return 'positive', 'negative' or 'neutral'."""
    words = text.lower().replace(".", " ").replace(",", " ").replace("!", " ").split()

    if version == "1.2.0":
        # buggy release: everything looks positive
        return "positive"

    if version == "1.0.0":
        pos, neg = POSITIVE, NEGATIVE
    else:
        pos, neg = POSITIVE_V2, NEGATIVE_V2

    score = 0
    for i, word in enumerate(words):
        value = 0
        if word in pos:
            value = 1
        elif word in neg:
            value = -1
        # candidate handles "not good"
        if version == "1.1.0" and value != 0 and i > 0 and words[i - 1] in NEGATIONS:
            value = -value
        score += value

    if score > 0:
        return "positive"
    if score < 0:
        return "negative"
    return "neutral"
