# =============================================================================
# Matching Service — TF-IDF Similarity for Big Rocks
# =============================================================================
#
# DECISION: TF-IDF + Cosine Similarity
# This service finds Big Rocks from other users that are similar to a given
# user's Big Rocks, enabling collaboration and reducing duplicated effort.
#
# HOW TF-IDF WORKS (Term Frequency - Inverse Document Frequency):
# 1. Term Frequency (TF): How often a word appears in a document.
#    "improve customer onboarding" → {"improve": 1, "customer": 1, "onboarding": 1}
#
# 2. Inverse Document Frequency (IDF): How rare a word is across ALL documents.
#    Common words like "the", "and" get low IDF scores.
#    Rare, domain-specific words like "onboarding" get high IDF scores.
#
# 3. TF-IDF = TF × IDF: Words that are frequent in one document but rare
#    overall are the most important for distinguishing that document.
#
# 4. Cosine Similarity: Measures the angle between two TF-IDF vectors.
#    cos(θ) = (A · B) / (||A|| × ||B||)
#    Result ranges from 0 (completely different) to 1 (identical).
#    Advantage: Insensitive to document length (unlike Euclidean distance).
#
# ALTERNATIVES CONSIDERED:
# - Word embeddings (Word2Vec, GloVe): Capture semantic meaning (e.g.,
#   "dog" is similar to "puppy"). But requires downloading pre-trained
#   models (100MB-1GB) or training on domain data.
#
# - Sentence transformers (SBERT): State-of-the-art for sentence similarity.
#   Produces dense embeddings that capture nuanced meaning. But requires
#   torch (~700MB) and a model download (~100MB). Overkill for short titles.
#
# - Claude API semantic matching: Most accurate understanding of intent.
#   But costs money per request, adds latency, and requires API key.
#   Would be the best choice if budget allows.
#
# - Jaccard similarity (word overlap): |A ∩ B| / |A ∪ B|
#   Simple but misses synonyms entirely. "improve UX" and "enhance user
#   experience" would have 0% overlap.
#
# - Levenshtein distance: Character-level edit distance. Good for typo
#   detection but useless for semantic similarity.
#
# TF-IDF is the sweet spot for this use case:
# ✓ No external dependencies beyond scikit-learn
# ✓ No model downloads or API calls
# ✓ Handles synonyms partially (via n-grams)
# ✓ Fast enough for real-time matching
# ✓ Well-understood and educational
# =============================================================================

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.config import settings


# --- Vectorizer Configuration ---
# DECISION: Shared vectorizer instance
# We create a new vectorizer for each matching operation rather than
# maintaining a persistent one. This ensures the vocabulary is always
# up-to-date with the current set of Big Rocks.
#
# ALTERNATIVE: Maintain a persistent vectorizer and incrementally update it.
# More efficient for large datasets but adds complexity (when to retrain?)
# and risks stale vocabulary. For our scale (hundreds of rocks, not millions),
# rebuilding is fast enough.


def find_similar_rocks(target_text: str, candidate_rocks: list[dict], threshold: float | None = None) -> list[dict]:
    """
    Find Big Rocks similar to the target text using TF-IDF cosine similarity.

    Parameters:
    - target_text: The Big Rock title + description to match against
    - candidate_rocks: List of dicts with 'id', 'text', 'title', 'user_name',
      'user_id', 'rock_date' keys
    - threshold: Minimum similarity score (0-1) to include in results

    Returns:
    - List of candidate_rocks with added 'similarity_score' key, sorted by
      score descending. Only includes rocks above the threshold.

    EXAMPLE:
    target = "Improve customer onboarding flow"
    candidates = [
        {"id": 1, "text": "Redesign user onboarding experience", ...},
        {"id": 2, "text": "Quarterly budget review", ...},
        {"id": 3, "text": "Streamline new customer setup process", ...},
    ]
    Results: [candidate 1 (0.45), candidate 3 (0.22)]
    Candidate 2 has no relevant terms and falls below threshold.
    """
    if not candidate_rocks:
        return []

    threshold = threshold or settings.SIMILARITY_THRESHOLD

    # Combine target with all candidates for TF-IDF vectorization
    # The first document is always the target (index 0)
    texts = [target_text] + [rock["text"] for rock in candidate_rocks]

    # --- TfidfVectorizer Parameters Explained ---
    # DECISION: Vectorizer tuning for short texts
    #
    # stop_words='english': Remove common English words ("the", "is", "and")
    #   that don't carry meaning. Keeps domain-specific terms.
    #   ALTERNATIVE: Custom stop words list for business jargon.
    #
    # ngram_range=(1, 2): Consider both single words AND pairs of words.
    #   "customer onboarding" as a bigram captures more meaning than
    #   "customer" and "onboarding" separately.
    #   TRADE-OFF: (1, 3) would catch trigrams too but creates a much larger
    #   vocabulary matrix, slower for minimal benefit on short texts.
    #
    # max_features=5000: Limit vocabulary size to top 5000 terms by frequency.
    #   Prevents memory issues with very large datasets. For our scale
    #   (hundreds of rocks), we'll never hit this limit.
    #
    # sublinear_tf=True: Apply log(1 + tf) instead of raw term frequency.
    #   This dampens the effect of term frequency — a word appearing 10 times
    #   isn't 10x more important than appearing once. Important for longer
    #   descriptions where some words might repeat.
    vectorizer = TfidfVectorizer(
        stop_words='english',
        ngram_range=(1, 2),
        max_features=5000,
        sublinear_tf=True,
    )

    # Fit and transform: Build vocabulary from ALL texts, then convert each
    # text into a TF-IDF vector. The result is a sparse matrix where each
    # row is a document and each column is a term's TF-IDF weight.
    try:
        tfidf_matrix = vectorizer.fit_transform(texts)
    except ValueError:
        # If all texts are empty or contain only stop words, TF-IDF fails.
        # Return empty results rather than crashing.
        return []

    # --- Cosine Similarity Calculation ---
    # Compare the target (row 0) against all candidates (rows 1+).
    # cosine_similarity returns a matrix; we want the first row (target vs all).
    # Result shape: (1, n_candidates) — similarity scores for each candidate.
    similarities = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:])[0]

    # --- Filter and Sort Results ---
    results = []
    for i, score in enumerate(similarities):
        if score >= threshold:
            rock = candidate_rocks[i].copy()
            rock["similarity_score"] = round(float(score), 4)
            results.append(rock)

    # Sort by similarity score, highest first
    results.sort(key=lambda x: x["similarity_score"], reverse=True)
    return results
