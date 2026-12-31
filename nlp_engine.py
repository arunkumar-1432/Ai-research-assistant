import spacy
from functools import lru_cache

# Load English NLP model only once
@lru_cache(maxsize=1)
def load_nlp_model():
    return spacy.load("en_core_web_sm")


def analyze_text(text):
    """
    Analyze research paper text using spaCy.
    """

    nlp = load_nlp_model()
    doc = nlp(text)

    # 1. Tokenization
    tokens = [
        token.text
        for token in doc
        if token.is_alpha
    ]

    # 2. Stopword removal and lemmatization
    processed_words = [
        token.lemma_.lower()
        for token in doc
        if token.is_alpha and not token.is_stop
    ]

    # 3. Named Entity Recognition
    entities = [
        {
            "Entity": entity.text,
            "Type": entity.label_,
            "Description": spacy.explain(entity.label_)
        }
        for entity in doc.ents
    ]

    # 4. Sentence segmentation
    sentences = [
        sentence.text.strip()
        for sentence in doc.sents
        if sentence.text.strip()
    ]

    # 5. Noun phrase extraction
    noun_phrases = [
        chunk.text
        for chunk in doc.noun_chunks
    ]

    return {
        "tokens": tokens,
        "processed_words": processed_words,
        "entities": entities,
        "sentences": sentences,
        "noun_phrases": noun_phrases
    }
