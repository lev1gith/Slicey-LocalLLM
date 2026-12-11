import re
from statistics import mean
from collections import Counter
import math

# common words that say nothing about the task
STOP_WORDS = {"the", "a", "an", "and", "or", "to", "of", "in", "as", "it", "its", "is", "for", "with", "on", "at", "by", "from", "this", "that", "use", "when"}
K1 = 1.5  # repeats of a word add less and less
B = 0.75  # long skills are scaled down

# turn text into a list of search words
def tokenize(text):
    split_and_lower = re.findall(r"[a-z0-9]+", text.lower())
    return [stem(w) for w in split_and_lower if w not in STOP_WORDS]

# segments -> segment, files -> file; short words like "is" or "as" stay as they are
def stem(word):
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


# builds the text a skill is matched on, from its name, description, and body
def skill_text(skill):
    name = skill["name"].replace("_", " ")
    return "\n".join([name] + [skill["description"]] * 3 + [skill["body"]])  # add description 3 times so bm25 focuses on it more than the body


# returns {skill_name: score} for one task prompt
# for each skill compute a score on how well its text matches the prompt
def bm25_scores(skills, prompt):
    tokenized_skills = {name: tokenize(skill_text(s)) for name, s in skills.items()}
    n = len(tokenized_skills)
    avg_len = mean(len(words) for words in tokenized_skills.values())
    df = Counter()
    for words in tokenized_skills.values():
        df.update(set(words))

    query = set(tokenize(prompt))
    scores = {}
    for name, words in tokenized_skills.items():
        tf = Counter(words)
        score = 0.0
        for word in query:
            if tf[word] == 0:
                continue
            idf = math.log((n - df[word] + 0.5) / (df[word] + 0.5) + 1)
            score += idf * tf[word] * (K1 + 1) / (tf[word] + K1 * (1 - B + B * len(words) / avg_len))
        scores[name] = score
    return scores


# returns the chosen skills as a dict in library order
def select_skills(skills, prompt, budget_chars):
    if budget_chars is None:
        return skills
    chosen_skills = [name for name, s in skills.items() if s.get("always") == "true"]
    used = sum(skill_chars(skills[name]) for name in chosen_skills)
    scores = bm25_scores(skills, prompt)
    for name in sorted(scores, key=scores.get, reverse=True):
        if name in chosen_skills:
            continue                          # already in as an always-on skill
        size = skill_chars(skills[name])
        if used + size <= budget_chars:       # fits: take it; too big: skip, a smaller one may still fit
            chosen_skills.append(name)
            used += size
    return {name: s for name, s in skills.items() if name in chosen_skills}


# characters a skill adds to the rendered prompt (render joins skills with a blank line)
def skill_chars(skill):
    return len(f"## {skill['name']}\n{skill['description']}\n\n{skill['body']}") + 2
