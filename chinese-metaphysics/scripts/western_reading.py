"""Original reflection prompts. Keep each interpretation linked to a calculated row."""

MEANING = {
    "Sun": "sense of purpose",
    "Moon": "need for comfort",
    "Mercury": "way of explaining ideas",
    "Venus": "way of showing appreciation",
    "Mars": "impulse to act",
    "Jupiter": "interest in new possibilities",
    "Saturn": "sense of responsibility",
    "Uranus": "need for independence",
    "Neptune": "imagination",
    "Pluto": "relationship with control",
    "Ascendant": "approach to new situations",
    "Midheaven": "public role",
}
TRANSIT_THEME = {
    "Sun": "attention to personal priorities",
    "Moon": "a passing mood",
    "Mercury": "a conversation",
    "Venus": "a chance to express appreciation",
    "Mars": "an urge to get moving",
    "Jupiter": "an opportunity to expand",
    "Saturn": "a limit on time or resources",
    "Uranus": "a change of plan",
    "Neptune": "an ideal or hope",
    "Pluto": "a shift in who makes decisions",
}
LINK = {
    "conjunction": "may be hard to separate from",
    "sextile": "could support",
    "square": "may clash with",
    "trine": "may fit naturally with",
    "opposition": "may compete for attention with",
}
QUESTIONS = {
    "Sun": "Which choice would still matter without anyone else's approval?",
    "Moon": "After a difficult day, would listening or practical help feel better?",
    "Mercury": "What would each person say the last conversation settled?",
    "Venus": "Which small gesture of appreciation would feel most welcome?",
    "Mars": "What needs agreement before anyone takes the next step?",
    "Jupiter": "What could you try on a small scale before committing?",
    "Saturn": "Which responsibility could be renegotiated this week?",
    "Uranus": "Where would a little more freedom help?",
    "Neptune": "Which expectation has actually been spoken aloud?",
    "Pluto": "Who has the final say, and how was that decided?",
    "Ascendant": "What helps you feel at ease when meeting someone new?",
    "Midheaven": "What would you like others to rely on you for?",
}
HOUSE_QUESTIONS = (
    "How do you usually introduce yourself to a new group?",
    "Which expense reflects something you genuinely value?",
    "What helps you get a complicated idea across?",
    "Which routine makes a place feel like home?",
    "What do you enjoy making even when nobody sees it?",
    "Which daily task would benefit from a simpler routine?",
    "Which agreement between you needs to be said aloud?",
    "How do you decide what to share and what to keep separate?",
    "What experience recently changed your mind?",
    "Which responsibility do you want to be known for?",
    "What role do friends usually ask you to take on?",
    "When do you get uninterrupted time to recharge?",
)
HOUSE_FOCUS = {
    "general": "what gives you a sense of purpose",
    "career": "how you handle responsibility",
    "relationships": "how you show affection",
    "study": "how you learn and explain ideas",
    "wealth": "what you consider worth paying for",
}
PERSONAL = {"Sun", "Moon", "Mercury", "Venus", "Mars", "Ascendant", "Midheaven"}


def house_reflection(w, topic):
    if "houses" not in w:
        return
    name = {
        "general": "Sun",
        "career": "Saturn",
        "relationships": "Venus",
        "study": "Mercury",
        "wealth": "Venus",
    }[topic]
    p = w["placements"][name]
    n = p["house"]
    h = w["houses"][n - 1]
    w["house_reflection"] = {
        "body": name,
        "house": n,
        "evidence": f"{name} in {p['sign']} · house {n} ({w['house_system']})",
        "reading": f"Consider how {h['theme'].lower()} might shape {HOUSE_FOCUS[topic]}.",
        "question": HOUSE_QUESTIONS[n - 1],
    }


def reflections(section, transit=False):
    from western import HOUSE_THEMES

    # Prefer close contacts involving personal points. Slow planet pairs can
    # describe a generation. Keep them in the table without personalizing them.
    notes = []
    seen = set()
    for i, hit in enumerate(section["aspects"]):
        a, b = hit["bodies"]
        if transit:
            if b not in PERSONAL:
                continue
            evidence = f"Transiting {a} {hit['aspect']} Natal {b}"
            subject = TRANSIT_THEME[a].capitalize()
            other = "your " + MEANING[b]
            question = QUESTIONS[b]
        else:
            if (a not in PERSONAL and b not in PERSONAL) or {a, b} <= {
                "Ascendant",
                "Midheaven",
            }:
                continue
            evidence = f"A {a} {hit['aspect']} B {b}"
            subject = "A’s " + MEANING[a]
            other = "B’s " + MEANING[b]
            question = QUESTIONS[a if a in PERSONAL else b]
        if question in seen:
            continue
        seen.add(question)
        evidence += f" · {hit['orb']:.3f}° orb"
        context = ""
        if transit:
            evidence += " · " + hit["phase"]
            n = section["placements"][a].get("house")
            if n:
                evidence += f" · natal house {n}"
                context = (
                    f" Consider this in the context of {HOUSE_THEMES[n - 1].lower()}."
                )
        elif a in section.get("a_in_b", {}):
            n = section["a_in_b"][a]
            evidence += f" · A {a} in B’s house {n}"
            context = (
                f" Ask how this plays out for B around {HOUSE_THEMES[n - 1].lower()}."
            )
        elif b in section.get("b_in_a", {}):
            n = section["b_in_a"][b]
            evidence += f" · B {b} in A’s house {n}"
            context = (
                f" Ask how this plays out for A around {HOUSE_THEMES[n - 1].lower()}."
            )
        notes.append(
            {
                "aspect_index": i,
                "evidence": evidence,
                "reading": f"{subject} {LINK[hit['aspect']]} {other}.{context}",
                "question": question,
            }
        )
        if len(notes) == 2:
            break
    return notes
