import re
import string
from collections import Counter

def normalize_text(text):
    text = text.lower()

    text = "".join(char for char in text if char not in string.punctuation)
    text = re.sub(r"\b(a|an|the)\b"," ",text)

    return " ".join(text.split())

def exact_match(prediction, reference_answers):
    normalized_prediction = normalize_text(prediction)

    scores = []
    for answer in reference_answers:
        normalized_answer = normalize_text(answer)
        scores.append(
            normalized_prediction == normalized_answer
        )
    return int(any(scores))

def token_f1(prediction, reference_answers):
    prediction_tokens = normalize_text(prediction).split()

    scores = []
    for answer in reference_answers:
        reference_tokens = normalize_text(answer).split()
        common = Counter(prediction_tokens) & Counter(reference_tokens)
        num_same = sum(common.values())

        if not prediction_tokens or not reference_tokens:
            f1 = int(prediction_tokens == reference_tokens)

        elif num_same == 0:
            f1 = 0.0

        else:
            precision = num_same / len(prediction_tokens)
            recall = num_same / len(reference_tokens)
            f1 = 2 * precision * recall / (precision + recall)

        scores.append(f1)
    return max(scores, default=0.0)