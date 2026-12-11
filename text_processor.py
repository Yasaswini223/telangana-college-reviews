import re

# Comprehensive Engineering College domain dictionary and typo map
DOMAIN_TYPO_MAP = {
    "facalty": "faculty",
    "faculties": "faculty",
    "feculty": "faculty",
    "facuty": "faculty",
    "plcement": "placement",
    "placementss": "placements",
    "placment": "placement",
    "plcmnt": "placement",
    "campuus": "campus",
    "campas": "campus",
    "infrasructure": "infrastructure",
    "infrastucture": "infrastructure",
    "infrastrucure": "infrastructure",
    "labratories": "laboratories",
    "labrotary": "laboratory",
    "librery": "library",
    "libary": "library",
    "hostal": "hostel",
    "hostell": "hostel",
    "collegee": "college",
    "colleg": "college",
    "goodd": "good",
    "goode": "good",
    "exellent": "excellent",
    "excellant": "excellent",
    "wost": "worst",
    "dispointing": "disappointing",
    "disapointing": "disappointing",
    "managemeent": "management",
    "managment": "management",
    "transpotation": "transportation",
    "transportn": "transportation",
    "sporst": "sports",
    "techer": "teacher",
    "profeser": "professor",
    "professer": "professor",
    "unversity": "university",
    "univercity": "university",
    "syllbus": "syllabus",
    "cantine": "canteen",
    "projectt": "project",
    "opportunty": "opportunity",
    "oppurtunity": "opportunity"
}

def correct_spelling_and_grammar(text):
    """
    Automatically detects and corrects spelling mistakes, punctuation,
    and repeated spacing without altering the core sentiment of the review.
    """
    if not text:
        return text

    # Step 1: Clean excessive repeated characters (3+ consecutive duplicate chars down to 2)
    cleaned_text = re.sub(r'(.)\1{2,}', r'\1\1', text)

    # Step 2: Apply domain specific word corrections
    words = cleaned_text.split()
    corrected_words = []
    
    for word in words:
        clean_w = re.sub(r'[^\w\s]', '', word).lower()
        
        if clean_w in DOMAIN_TYPO_MAP:
            replacement = DOMAIN_TYPO_MAP[clean_w]
            if word.isupper():
                replacement = replacement.upper()
            elif word[0].isupper():
                replacement = replacement.capitalize()
            prefix = re.match(r'^[^\w\s]+', word)
            suffix = re.search(r'[^\w\s]+$', word)
            p_prefix = prefix.group(0) if prefix else ''
            p_suffix = suffix.group(0) if suffix else ''
            corrected_words.append(f"{p_prefix}{replacement}{p_suffix}")
        else:
            corrected_words.append(word)

    res = " ".join(corrected_words)
    # Capitalize first letter of sentences
    res = re.sub(r'([.!?]\s+|\A)([a-z])', lambda m: m.group(1) + m.group(2).upper(), res)
    return res

def is_spam_review(text, min_length=15):
    """
    Detects fake or spam reviews based on:
    - Character smashing (e.g., AAAAAA, asdfghjkl)
    - Repeated words (e.g., "Good Good Good Good", "Nice Nice")
    - Extremely short review texts (< 15 chars or < 3 words)
    - Lack of meaningful words
    
    Returns tuple: (is_spam: bool, reason: str)
    """
    if not text or not text.strip():
        return True, "Please write a genuine review."

    clean = text.strip()

    # 1. Extremely short review check
    if len(clean) < min_length:
        return True, "Please write a genuine review."

    words = [w.strip(',.!?').lower() for w in clean.split() if w.strip(',.!?')]
    if len(words) < 3:
        return True, "Please write a genuine review."

    # 2. Repeated words check (e.g. "good good good good", "nice nice nice")
    unique_words = set(words)
    if len(words) >= 4 and len(unique_words) <= 2:
        return True, "Please write a genuine review."

    # 3. Keyboard smashing / Character duplication (e.g., AAAAAAA, asdfghjklqwerty)
    for word in words:
        if re.search(r'(.)\1{4,}', word):
            return True, "Please write a genuine review."
        
        if word in ['asdfghjkl', 'qwertyuiop', 'zxcvbnm', 'asdfghjk', 'qwertyu']:
            return True, "Please write a genuine review."

    # 4. Check word repetition ratio
    from collections import Counter
    counts = Counter(words)
    most_common_word, max_count = counts.most_common(1)[0]
    if len(words) >= 5 and (max_count / len(words)) > 0.5:
        return True, "Please write a genuine review."

    return False, ""
