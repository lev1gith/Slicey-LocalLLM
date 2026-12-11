
# turn text into a list of search words
def tokenize(text):
    pass


# builds the text a skill is matched on, from its name, description, and body
def skill_text(skill):
    pass


# returns {skill_name: score} for one task prompt
def bm25_scores(skills, prompt):
    pass


# returns the chosen skills as a dict in library order
def select_skills(skills, prompt, budget_chars):
    pass
