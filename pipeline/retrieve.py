import re

# common words that say nothing about the task
STOP_WORDS = {"the", "a", "an", "and", "or", "to", "of", "in", "as", "it", "its", "is", "for", "with", "on", "at", "by", "from", "this", "that", "use", "when"}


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
def bm25_scores(skills, prompt):
    pass


# returns the chosen skills as a dict in library order
def select_skills(skills, prompt, budget_chars):
    pass
