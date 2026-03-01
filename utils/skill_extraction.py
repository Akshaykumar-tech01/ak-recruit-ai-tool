import re

# --------------------------------------------------
# STOP WORDS (replaces spaCy's stop word list)
# --------------------------------------------------

STOP_WORDS = {
    "i", "me", "my", "myself", "we", "our", "ours", "ourselves", "you", "your",
    "yours", "yourself", "he", "him", "his", "himself", "she", "her", "hers",
    "herself", "it", "its", "itself", "they", "them", "their", "theirs",
    "themselves", "what", "which", "who", "whom", "this", "that", "these",
    "those", "am", "is", "are", "was", "were", "be", "been", "being", "have",
    "has", "had", "having", "do", "does", "did", "doing", "a", "an", "the",
    "and", "but", "if", "or", "because", "as", "until", "while", "of", "at",
    "by", "for", "with", "about", "against", "between", "into", "through",
    "during", "before", "after", "above", "below", "to", "from", "up", "down",
    "in", "out", "on", "off", "over", "under", "again", "further", "then",
    "once", "here", "there", "when", "where", "why", "how", "all", "both",
    "each", "few", "more", "most", "other", "some", "such", "no", "nor",
    "not", "only", "own", "same", "so", "than", "too", "very", "s", "t",
    "can", "will", "just", "don", "should", "now", "d", "ll", "m", "o",
    "re", "ve", "y", "ain", "aren", "couldn", "didn", "doesn", "hadn",
    "hasn", "haven", "isn", "ma", "mightn", "mustn", "needn", "shan",
    "shouldn", "wasn", "weren", "won", "wouldn", "also", "etc", "eg",
    "ie", "via", "within", "without", "across", "along", "although",
    "any", "around", "b", "c", "e", "f", "g", "h", "j", "k", "l",
    "n", "p", "q", "r", "u", "v", "w", "x", "z"
}

# --------------------------------------------------
# UNIVERSAL SKILL DATABASE (Expandable)
# --------------------------------------------------

UNIVERSAL_SKILLS = {
    # Languages
    "python", "java", "c++", "c#", "sql", "r", "scala", "go", "rust", "swift",
    "kotlin", "typescript", "php", "ruby", "perl", "matlab",
    # ML / AI
    "machine learning", "deep learning", "nlp", "natural language processing",
    "computer vision", "data science", "artificial intelligence",
    "tensorflow", "pytorch", "keras", "sklearn", "scikit-learn",
    "xgboost", "lightgbm", "opencv",
    # Web
    "html", "css", "javascript", "react", "angular", "vue",
    "node", "nodejs", "django", "flask", "fastapi", "spring", "express",
    # Data
    "pandas", "numpy", "matplotlib", "seaborn", "plotly",
    "power bi", "tableau", "excel", "looker",
    # Cloud & DevOps
    "aws", "azure", "gcp", "docker", "kubernetes", "terraform",
    "jenkins", "ci/cd", "linux", "bash",
    # Databases
    "git", "github", "mongodb", "mysql", "postgresql", "redis",
    "cassandra", "elasticsearch", "sqlite",
    # Other
    "rest api", "graphql", "microservices", "agile", "scrum"
}

# --------------------------------------------------
# Extract keywords without spaCy
# --------------------------------------------------

def extract_keywords(text):
    if not text:
        return []

    text = text.lower()
    # Remove punctuation except hyphens and slashes (for c++, ci/cd etc)
    text = re.sub(r'[^\w\s\+\#/]', ' ', text)

    words = text.split()
    keywords = set()

    for word in words:
        word = word.strip()
        if len(word) > 2 and word not in STOP_WORDS and not word.isdigit():
            keywords.add(word)

    return list(keywords)


# --------------------------------------------------
# Extract Skills (Dynamic + Universal)
# --------------------------------------------------

def extract_skills(text):
    if not text:
        return []

    text_lower = text.lower()

    # Match multi-word and single-word skills from universal list
    universal_found = [
        skill for skill in UNIVERSAL_SKILLS
        if skill in text_lower
    ]

    # Dynamic keyword extraction
    keywords = extract_keywords(text)

    # Combine both
    all_skills = set(universal_found + keywords)

    return list(all_skills)
