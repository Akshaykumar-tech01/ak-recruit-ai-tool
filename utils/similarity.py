import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from utils.skill_extraction import extract_skills


class UniversalMatcher:

    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            max_features=5000
        )

    def calculate_score(self, job_text, resume_text):
        if not job_text or not resume_text:
            return 0, [], []

        vectors = self.vectorizer.fit_transform([job_text, resume_text])
        similarity = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]

        job_skills = extract_skills(job_text)
        resume_skills = extract_skills(resume_text)

        matched_skills = list(set(job_skills) & set(resume_skills))
        missing_skills = list(set(job_skills) - set(resume_skills))

        if job_skills:
            skill_score = len(matched_skills) / len(job_skills)
        else:
            skill_score = 0

        final_score = (similarity * 0.6) + (skill_score * 0.4)
        final_score = round(final_score * 100, 2)

        return final_score, matched_skills, missing_skills
