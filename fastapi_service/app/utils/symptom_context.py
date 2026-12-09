
import re

#NEGATED PATTERN FOR CONTEXT EXTRACTION
NEGATION_PATTERNS = [
    r"\bdenies\b",
    r"\bdenied\b",
    r"\bno\b",
    r"\bnot\b",
    r"\bwithout\b",
    r"\bdoes not have\b",
    r"\bdid not have\b",
    r"\bdid not experience\b",
    r"\bdo not have\b",
    r"\bdoesn't have\b",
    r"\bdon't have\b",
    r"\bhas not experienced\b",
    r"\bnever experienced\b",
    r"\bhaven't\b",
    r"\bhasn't\b",
    r"\bhas not\b",
    r"\bhave not\b",
    r"\bhadn't\b",
    r"\bdidn't\b",
    r"\bwasn't\b",
    r"\bweren't\b",
    r"\bcannot\b",
    r"\bcan't\b"
]


#rEPORTED PATTERN FOR CONTEXT EXTRACTION
REPORT_PATTERNS = [
    r"\breported\b",
    r"\breports\b",
    r"\bexperiencing\b",
    r"\bexperienced\b",
    r"\bsuffering from\b",
    r"\bcomplains of\b",
    r"\bcomplained of\b",
    r"\bbegan feeling\b",
    r"\bstarted feeling\b",
    r"\bstarted experiencing\b",
    r"\bdeveloped\b",
    r"\bfelt\b",
    r"\bfeeling\b",
    r"\bhas\b",
    r"\bhave\b",
    r"\bhad\b",
    r"\bnoticed\b",
    r"\bcaused\b",
    r"\bresulted in\b",
    r"\bled to\b",
    r"\boccurred\b",
    r"\bwas experiencing\b",
    r"\bwere experiencing\b",
    r"\bwas accompanied by\b",
    r"\bwas associated with\b",
    r"\bstarted having\b",
    r"\bbegan having\b",
    r"\bthere was\b",
    r"\bthere were\b"
]

# Historical indicators before or around a symptom
HISTORICAL_PATTERNS = [
    r"\bhistory of\b",
    r"\bpreviously experienced\b",
    r"\bprevious history of\b",
    r"\bused to have\b",
    r"\bformerly experienced\b",
    r"\bused to take\b",
    r"\bprevious\b",
    r"\bearlier\b",
    r"\bold event\b",
    r"\bwhile i was taking\b",
    r"\bduring the earlier\b",
    r"\bno longer\b",
    r"\bhave now resolved\b",
    r"\bhas now resolved\b",
    r"\bgradually settled\b",
    r"\bsettled during\b",
    r"\bbelonged to the earlier\b"
]


def detect_symptom_context(text: str, entity: dict):

    start = entity["start"]
    end = entity["end"]

    # Find sentence boundaries.
    # often inserts line breaks in the middle of sentences.
    sentence_start = max(
        text.rfind(".", 0, start),
        text.rfind("!", 0, start),
        text.rfind("?", 0, start)
    ) + 1

    sentence_end_candidates = [
        pos for pos in [
            text.find(".", end),
            text.find("!", end),
            text.find("?", end)
        ] if pos != -1
    ]

    sentence_end = (
        min(sentence_end_candidates)
        if sentence_end_candidates
        else len(text)
    )

    # Preserve character positions while normalizing PDF line breaks.
    sentence = text[
        sentence_start:sentence_end
    ].replace("\n", " ").replace("\r", " ").lower()

    entity_start = start - sentence_start
    entity_end = end - sentence_start

    # Check historical indicators before and after the symptom.
    for pattern in HISTORICAL_PATTERNS:

        for match in re.finditer(pattern, sentence):

            # Historical indicator before the symptom
            if match.end() <= entity_start:
                return "historical"

            # Historical/resolution indicator after the symptom
            if match.start() >= entity_end:
                return "historical"

    # Find negation indicators before the symptom.
    negation_matches = []

    for pattern in NEGATION_PATTERNS:

        for match in re.finditer(pattern, sentence):

            if match.end() <= entity_start:
                negation_matches.append(match.end())

    if negation_matches:

        closest_negation = max(negation_matches)

        text_between = sentence[
            closest_negation:entity_start
        ]

        # A new contrasting clause can end the negation scope.
        if not re.search(
            r"\bbut\b|\bhowever\b|\balthough\b|\bwhereas\b",
            text_between
        ):
            return "denied"

    # Find positive reporting indicators before the symptom.
    report_matches = []

    for pattern in REPORT_PATTERNS:

        for match in re.finditer(pattern, sentence):

            if match.end() <= entity_start:
                report_matches.append(match.end())

    if report_matches:
        return "reported"

    return "uncertain"
