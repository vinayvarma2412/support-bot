import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


COMMON_WORDS = set(
    "a after am an and are before can do does each for from how i if in is it my of on or that the this to what when why with you your".split()
)

SYNONYM_GROUPS = (
    ("declare", "declaring", "declaration", "show"),
    ("discard", "discarding", "throw", "drop"),
    ("draw", "drawing", "pick", "pickup", "take"),
    ("skip", "skipping", "pass"),
    ("tie", "tied", "ties", "equal", "same"),
    ("leave", "leaving", "quit", "exit", "forfeit"),
    ("eliminated", "elimination", "knocked", "lose"),
    ("win", "winning", "winner", "champion"),
    ("score", "scoring", "points", "point", "value", "values", "worth", "total"),
    ("penalty", "penalties", "fine"),
    ("wild", "wildcard", "wildcards", "joker", "jokers"),
    ("limit", "cap", "maximum", "max"),
    ("players", "player", "people", "friends"),
    ("deck", "decks", "pack"),
    ("rule", "rules", "objective", "goal"),
    ("round", "rounds", "match", "game"),
)


@dataclass(frozen=True)
class Passage:
    file: str
    section: str
    text: str


def _stem(word: str) -> str:
    """Normalize common English inflections for lightweight keyword matching."""
    if len(word) <= 3:
        return word
    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"
    if word.endswith("ing") and len(word) > 5:
        stem = word[:-3]
        if len(stem) >= 2 and stem[-1] == stem[-2]:
            stem = stem[:-1]
        return stem
    if word.endswith("ed") and len(word) > 4:
        return word[:-2]
    if word.endswith("es") and len(word) > 4:
        return word[:-2]
    if word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def _build_synonym_map() -> dict[str, set[str]]:
    synonyms: dict[str, set[str]] = {}
    for group in SYNONYM_GROUPS:
        group_set = set(group)
        for term in group:
            synonyms.setdefault(term, set()).update(group_set - {term})
    return synonyms


_SYNONYMS = _build_synonym_map()


def _damerau_levenshtein(a: str, b: str, max_dist: int) -> int:
    """Compute Damerau-Levenshtein distance, returning max_dist + 1 if exceeded."""
    if abs(len(a) - len(b)) > max_dist:
        return max_dist + 1
    if a == b:
        return 0

    len_a, len_b = len(a), len(b)
    prev_prev: list[int] = []
    prev = list(range(len_b + 1))

    for i in range(1, len_a + 1):
        curr = [i] + [0] * len_b
        row_min = i
        for j in range(1, len_b + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            val = min(
                prev[j] + 1,
                curr[j - 1] + 1,
                prev[j - 1] + cost,
            )
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                val = min(val, prev_prev[j - 2] + cost)
            curr[j] = val
            if val < row_min:
                row_min = val
        if row_min > max_dist:
            return max_dist + 1
        prev_prev = prev
        prev = curr

    return prev[len_b]


def _max_typo_distance(word: str) -> int:
    if len(word) < 4:
        return 0
    if len(word) <= 7:
        return 1
    return 2


def _best_fuzzy_distance(word: str, candidates: set[str], max_dist: int) -> Optional[int]:
    best: Optional[int] = None
    for candidate in candidates:
        if len(candidate) < 4:
            continue
        allowed = min(max_dist, 1 if len(candidate) <= 7 else 2)
        dist = _damerau_levenshtein(word, candidate, allowed)
        if dist <= allowed and (best is None or dist < best):
            best = dist
            if best == 1:
                return 1
    return best


def _score_word(q_word: str, section_words: set[str], section_stems: set[str]) -> float:
    if q_word in section_words:
        return 1.0

    q_stem = _stem(q_word)
    if q_stem in section_stems:
        return 0.9

    max_dist = _max_typo_distance(q_word)
    if max_dist > 0:
        dist = _best_fuzzy_distance(q_word, section_words, max_dist)
        if dist is None:
            dist = _best_fuzzy_distance(q_stem, section_stems, max_dist)
        if dist is not None:
            return 0.75 if dist == 1 else 0.6

    synonym_candidates = set(_SYNONYMS.get(q_word, ()))
    if not synonym_candidates and max_dist > 0:
        for key, group_syns in _SYNONYMS.items():
            if len(key) >= 4 and _damerau_levenshtein(q_word, key, 1) <= 1:
                synonym_candidates.update(group_syns)
                synonym_candidates.add(key)

    for syn in synonym_candidates:
        if syn in section_words or _stem(syn) in section_stems:
            return 0.6

    return 0.0


def keywords(text: str) -> set[str]:
    words = re.findall(r"\b\w+\b", text.lower())
    return set(words) - COMMON_WORDS


def find_passage(question: str, knowledge_folder: Path) -> Optional[Passage]:
    """Find the section with the most matching words, typos, and synonyms."""
    folder = Path(knowledge_folder).resolve()
    if not folder.is_dir():
        raise FileNotFoundError(f"Knowledge folder does not exist: {folder}")

    question_words = keywords(question)
    if not question_words:
        return None

    entries = []
    for path in sorted(folder.rglob("*.md")):
        if not path.resolve().is_relative_to(folder):
            continue
        article = path.read_text(encoding="utf-8").strip()
        sections = re.split(r"(?m)^##[ \t]+", article)
        if len(sections) > 1:
            sections = sections[1:]

        rel_file = path.relative_to(folder).as_posix()
        for section in sections:
            section = section.strip()
            heading = section.splitlines()[0].lstrip("# ").rstrip()
            heading_words = keywords(heading)
            heading_stems = {_stem(w) for w in heading_words}
            section_words = keywords(section)
            section_stems = {_stem(w) for w in section_words}
            entries.append((
                rel_file,
                heading,
                section,
                heading_words,
                heading_stems,
                section_words,
                section_stems,
            ))

    if not entries:
        return None

    num_sections = len(entries)
    word_idf: dict[str, float] = {}
    for q_word in question_words:
        q_stem = _stem(q_word)
        df = sum(
            1
            for _, _, _, _, _, s_words, s_stems in entries
            if q_word in s_words or q_stem in s_stems
        )
        word_idf[q_word] = 1.0 + math.log((num_sections + 1) / (df + 1))

    best_passage = None
    best_score = 0.0

    for rel_file, heading, section, heading_words, heading_stems, section_words, section_stems in entries:
        score = 0.0
        for q_word in question_words:
            base = _score_word(q_word, section_words, section_stems)
            if base > 0:
                heading_bonus = 0.25 * _score_word(q_word, heading_words, heading_stems)
                score += (base + heading_bonus) * word_idf[q_word]
        if score > best_score:
            best_passage = Passage(
                file=rel_file,
                section=heading,
                text=section,
            )
            best_score = score

    return best_passage
