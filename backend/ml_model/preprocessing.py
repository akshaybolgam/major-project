import re
from typing import List

import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

_lemmatizer = WordNetLemmatizer()


def _ensure_nltk_resources() -> None:
    """
    Ensure required NLTK resources are available.

    This is intentionally quiet and defensive so that the project
    behaves well on fresh machines. Missing resources are downloaded
    at runtime.
    """
    try:
        nltk.data.find("corpora/stopwords")
    except LookupError:
        nltk.download("stopwords")

    try:
        nltk.data.find("corpora/wordnet")
    except LookupError:
        nltk.download("wordnet")


def clean_text(text: str) -> str:
    """
    Apply standard NLP preprocessing:
    - lowercase
    - remove URLs, mentions, hashtags
    - remove punctuation and non-alphanumeric chars
    - remove stopwords
    - lemmatize
    """
    if not isinstance(text, str):
        return ""

    _ensure_nltk_resources()

    text = text.lower()
    text = re.sub(r"http\S+|www\.\S+", " ", text)  # URLs
    text = re.sub(r"@\w+", " ", text)  # mentions
    text = re.sub(r"#\w+", " ", text)  # hashtags
    text = re.sub(r"[^a-z0-9\s]", " ", text)  # punctuation / symbols
    text = re.sub(r"\s+", " ", text).strip()

    stop_words = set(stopwords.words("english"))
    tokens: List[str] = []
    for tok in text.split():
        if tok in stop_words:
            continue
        lemma = _lemmatizer.lemmatize(tok)
        tokens.append(lemma)

    return " ".join(tokens)


def build_profile_text(username: str, bio: str, tweets: str) -> str:
    """
    Combine available textual fields into a single string
    that will be passed through the NLP pipeline.
    """
    parts = []
    if isinstance(username, str):
        parts.append(username)
    if isinstance(bio, str):
        parts.append(bio)
    if isinstance(tweets, str):
        parts.append(tweets)
    return " ".join(parts)

