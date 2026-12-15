import re
from statistics import mean
from collections import Counter
import math
from library import render, render_index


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


# builds the skills part of the system prompt for one task; returns (text, names of the skills put in whole)
# full: the whole library; bm25: the best-matching skills up to budget;
# index: only the index, the model opens skills itself; hybrid: bm25 skills plus the index of the rest
def skills_prompt(skills, mode, task_prompt, budget, folder):
    if mode == "full":
        given = skills
    elif mode == "index":
        given = {}
    elif mode in ("bm25", "hybrid"):
        given = select_skills(skills, task_prompt, budget)
    else:
        raise ValueError(f"Error unknown skill loading mode: {mode}")

    parts = [render(given)]
    if mode in ("index", "hybrid"):
        parts.append(render_index({name: s for name, s in skills.items() if name not in given}, folder))
    return "\n\n".join(p for p in parts if p), list(given)


# returns the chosen skills as a dict in library order
def select_skills(skills, prompt, budget_chars):
    if budget_chars is None:
        return skills
    if not skills:
        return {}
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


# characters a skill adds to the rendered prompt (render joins skills with a blank line);
# must match the format in library.render
def skill_chars(skill):
    return len(f"## {skill['name']}\n{skill['description']}\n\n{skill['body']}") + 2


# offline check, no Slicer needed: which skills each budget picks for every task of a split.
# For train tasks, "needed" = the skills whose sources list that task, and coverage = how many of them were picked
if __name__ == "__main__":
    import argparse
    from library import load_library
    from lint import load_prompts
    from failure_summary import load_splits

    p = argparse.ArgumentParser(description="Show which skills retrieval picks per task at each budget")
    p.add_argument("--split", choices=["train", "val", "test"], default="train")
    p.add_argument("--budgets", nargs="+", type=int, default=[8000, 12000, 16000],
                   help="skill budgets in characters")
    args = p.parse_args()

    skills = load_library()
    prompts = {t["id"]: t["prompt"] for t in load_prompts()}
    task_ids = sorted(load_splits()[args.split])
    totals = {b: [0, 0] for b in args.budgets}   # budget -> [needed skills picked, needed skills]

    for task_id in task_ids:
        prompt = prompts[task_id]
        scores = bm25_scores(skills, prompt)
        top = sorted(scores, key=scores.get, reverse=True)[:3]
        needed = {name for name, s in skills.items() if task_id in s["sources"]}
        print(f"\n{task_id}: {prompt[:70]}")
        print("  top: " + ", ".join(f"{name} {scores[name]:.1f}" for name in top))
        for budget in args.budgets:
            chosen = select_skills(skills, prompt, budget)
            line = f"  {budget:>6}: {len(chosen)} skills"
            if needed:
                picked = needed & set(chosen)
                totals[budget][0] += len(picked)
                totals[budget][1] += len(needed)
                line += f", needed {len(picked)}/{len(needed)}"
                if needed - picked:
                    line += f", missing {', '.join(sorted(needed - picked))}"
            else:
                # no train sources to compare against (e.g. val): show the picks to read by eye
                line += f": {', '.join(chosen)}"
            print(line)

    if any(total for _, total in totals.values()):
        print("\nneeded skills picked over the split:")
        for budget, (picked, total) in totals.items():
            print(f"  {budget:>6}: {picked}/{total} ({picked / total:.0%})")
