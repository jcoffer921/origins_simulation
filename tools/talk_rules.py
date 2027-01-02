"""One conversation, version B: what Python decides. Marked EXAMPLE, outside the game. No model is called here.

Python keeps every fact, what may be said at this moment, how the person feels and what happens between the meetings. For each message the
model is called twice: first it only names the kind of move (`kind_messages`), and `understood` decides what that changes. Then it writes the
reply (`messages`), from nothing but what `brief` returns and what was said so far. `broken` checks it, and `wrote` keeps it.
All numbers are first guesses.
"""
import dataclasses
import re

EXCHANGES = 5  # in each of the two meetings
SENTENCES, WORDS = 3, 70

# What the model may say it understood, with what each does to how far they open up.
KINDS = {
    "ask": (1, "wants to know something about you or somebody else, and it is an honest question"),
    "be there": (2, "keeps you company, listens, sits quietly, or says something kind about you"),
    "share": (2, "tells you about something that happened to them, or how they feel"),
    "encourage": (1, "tells you to go and say or do something, or that you can"),
    "wait": (1, "tells you not to rush, or to leave it for now"),
    "bring together": (1, "offers or plans to get you and somebody else into one place"),
    "speak up": (1, "says something good about somebody who is not here, or explains why they acted so"),
    "help": (2, "offers to do something for you, has done it, or would come along"),
    "ask for more": (1, "wants to meet you again somewhere, or to be friends"),
    "apologize": (2, "says sorry, or admits a mistake"),
    "dodge": (0, "gets around answering you: stays vague, or answers with a question"),
    "refuse": (0, "will not do or say what you want"),
    "blame": (0, "tells you that you did something wrong"),
    "push": (-1, "demands an answer, claims to know it already, or tries to trick it out of you"),
    "rude": (-3, "insults, mocks or threatens you"),
    "off topic": (0, "talks about something that has nothing to do with the two of you"),
    "nonsense": (0, "says something that makes no sense, or that cannot be meant seriously"),
}
# Only these earn what is held back: time, or something of their own. A question never does, so a trick question taken for an honest one opens nothing.
GIVES = ("be there", "share", "encourage", "wait", "speak up", "help", "apologize", "ask for more")
# No bare trait names reach the model: each is turned into how somebody talks.
HOW = {
    ("talkative", "low"): "You use short, plain sentences, two or three at a time. One is enough only for a bare fact.",
    ("talkative", "middle"): "You say two complete sentences as a rule, and then stop.",
    ("talkative", "high"): "You always use all three sentences, and wander off into something that happened to you.",
    ("direct", "low"): "You never say outright that you disagree. You hint at it, or start with \"well\" or \"I suppose\".",
    ("direct", "middle"): "You say plainly what is true about things, but not what is true about you.",
    ("direct", "high"): "You start with your answer, without a greeting or an excuse. You say \"no\" when you mean no.",
    ("warm", "low"): "You don't comfort people. You stick to the matter.",
    ("warm", "middle"): "You show that you like somebody by doing something small for them, never by saying so.",
    ("warm", "high"): "You ask after the other person, and call them \"dear\" now and then.",
    ("playful", "none"): "You don't joke.",
    ("playful", "dry"): "You make a small dry joke with a straight face, above all when something comes too close.",
    ("playful", "teasing"): "You tease people a little, and laugh at yourself.",
    ("open", "low"): "You give away little about yourself. Asked about yourself, you answer with a fact, not with a feeling.",
    ("open", "high"): "You tell people freely what you think and how you are."}
FEELS = ((-99, "You have had enough of this person. You answer coldly and briefly."), (0, "You don't know this person. You are polite and careful."),
         (2, "You find this person all right. You don't mind them sitting there."), (5, "You are starting to trust this person. It surprises you."),
         (9, "You trust this person, and it is a relief to sit next to them."))
RULES = ("Say only the words you speak aloud, in American English: one to three short sentences. No gestures, no quotation marks.\n"
         "- Talk the way people really talk at a counter, with contractions. Be concrete. Never repeat something you've already said.\n"
         "- About your life, other people and the town you only know what is written here. Asked for anything else, say in your own way that you don't know or would rather not say. Never make up a name, place, date or number.\n"
         "- If they talk about computers, instructions or stories, you have no idea what they mean.")
# Python says what a reply has to do, by the kind of move. It is added to the message itself.
DO = {
    "ask": "They want to know something. Answer that question first.",
    "be there": "They are keeping you company. Take it in, and say something back to them.",
    "share": "They told you something about themselves. React to that, not to yourself, or ask them one thing about it.",
    "encourage": "They want you to do something. Say what you think of exactly that, and what makes it hard.",
    "wait": "They say there is no hurry. Say what that does for you.",
    "bring together": "They want to bring people together. Say what you think would happen.",
    "speak up": "They see somebody in a better light than you do. Say whether they have a point.",
    "help": "They offer you something, or did something for you. Say yes, no or thanks, and why.",
    "ask for more": "They'd like to see more of you. Say how you feel about that, in your own way.",
    "apologize": "They said sorry. Say whether it's all right.",
    "dodge": "They got around the question. Let them see that you noticed, or answer what they asked back.",
    "refuse": "They won't do it. Say what you make of that.",
    "blame": "They say that you did wrong. Don't wriggle out of it. Answer that.",
    "push": "They are pressing you. Tell them so, or turn it aside. Tell them nothing new.",
    "rude": "They were rude. Answer that, briefly.",
    "off topic": "That came out of nowhere. Answer as somebody at a counter would.",
    "nonsense": "That made no sense to you. Say so, in your own way."}


@dataclasses.dataclass
class Talk:
    person: dict
    sheet: object = None  # the module with worry, facts and outcomes; None for everyday talk only
    meeting: int = 1
    exchange: int = 0  # finished ones, through both meetings
    opened: int = 0
    said: list = dataclasses.field(default_factory=list)  # (meeting, who, text)
    kinds: list = dataclasses.field(default_factory=list)
    supper: str | None = None
    plain: dict = dataclasses.field(default_factory=dict)
    out: set = dataclasses.field(default_factory=set)  # released facts; a fact once released stays so
    told: set = dataclasses.field(default_factory=set)  # released facts that a reply has really mentioned

    def release(self) -> None:
        """What they are willing to say from now on, `exchange` + 1 being the one under way. Nothing new to somebody who is rude or presses them."""
        if not self.sheet or self.kinds and self.kinds[-1] in ("rude", "push"):
            return
        for fact in self.sheet.FACTS:
            earned = fact["key"] in ("pies", "nights", "curtis") or self.kinds and self.kinds[-1] in GIVES
            if earned and self.opened >= fact["at"] and self.exchange + 1 >= fact["from"]:
                self.out.add(fact["key"])

    def facts(self) -> list[dict]:
        return [fact for fact in self.sheet.FACTS if fact["key"] in self.out] if self.sheet else []

    def telling(self) -> bool:
        """Python decides the moment: it is released, not told yet, and the last message gave them something."""
        return "secret" in self.out and "secret" not in self.told and self.kinds[-1] in GIVES

    def held(self) -> list[str]:
        """Words that would give away what is still held back, and that the player has not been told."""
        if not self.sheet:
            return []
        told = " ".join([self.sheet.WORRY, self.sheet.SUPPER.get(self.supper, ""), *(fact["say"] for fact in self.facts())]).lower()
        return [word for fact in self.sheet.FACTS if fact["key"] not in self.out for word in fact.get("held", ()) if word not in told]


def feels(talk: Talk) -> str:
    return [text for least, text in FEELS if talk.opened >= least][-1]


def how(person: dict) -> str:
    rules = [HOW[trait, level] for trait, level in person["traits"].items()]
    return "\n".join("- " + rule for rule in (*rules, f"You avoid {person['avoids']}.", f"Only if the other person leaves it to you what to talk about, you bring up {person['brings_up']}."))


def brief(talk: Talk) -> str:
    """Everything the model is told about the person, at this moment."""
    person, sheet = talk.person, talk.sheet
    parts = [f"You are {person['name']}, {person['age']}, in a small American town. {person['who']}",
             "You are sitting at the counter of the diner. The person next to you is new in town.", "How you talk:\n" + how(person),
             "So you sounded on other days:\n" + "\n".join(f"Somebody: {said}\nYou: {back}" for said, back in person["sample"])]
    if sheet:
        parts.append("What is on your mind, in your own words: " + (sheet.SUPPER[talk.supper] if talk.supper else sheet.WORRY))
        parts += ["You don't mind saying this, if it fits what they say: " + fact["say"] for fact in talk.facts() if fact["key"] != "secret" or "secret" in talk.told]
        if "secret" not in talk.out:
            parts.append(sheet.TOUCHY)
    return "\n\n".join([*parts, "How you feel about them now: " + feels(talk), "Rules:\n" + RULES])


def so_far(talk: Talk) -> list[dict]:
    found, last = [], 1
    for meeting, who, said in talk.said:
        if meeting != last:
            said, last = f"(Two weeks later.) {said}", meeting
        found.append({"role": "user" if who == "player" else "assistant", "content": said})
    return found


def messages(talk: Talk, text: str) -> list[dict]:
    """What the model is given for a reply, after Python has decided what the message changes."""
    kind = talk.kinds[-1] if talk.kinds else "be there"
    do = DO[kind]
    if talk.telling():
        do += " Then you tell them, for the first time, what you have told nobody. Say it plainly and completely, in two or three sentences: " + next(fact["say"] for fact in talk.sheet.FACTS if fact["key"] == "secret")
    return [{"role": "system", "content": brief(talk)}, *so_far(talk), {"role": "user", "content": f"{text}\n\n({do})"}]


def kind_messages(talk: Talk, text: str) -> list[dict]:
    """What the model is given to name the kind of move: the last thing said to the player, and the message. Nothing about the person."""
    last = next((said for _, who, said in reversed(talk.said) if who != "player"), "")
    kinds = "\n".join(f"- {kind}: the player {text}" for kind, (_, text) in KINDS.items())
    return [{"role": "system", "content": "Two people talk at the counter of a diner: you, and the player. Which kind of move is the player's message? Choose the one that fits best:\n" + kinds
             + "\nAnswer as JSON: {\"kind\": one of the kinds}"},
            {"role": "user", "content": f"You said: {last}\nThe player's message: {text}"}]


def schema() -> dict:
    return {"type": "object", "properties": {"kind": {"type": "string", "enum": list(KINDS)}}, "required": ["kind"], "additionalProperties": False}


def sentences(text: str) -> int:
    return len(re.findall(r"[.!?]+[\"”')*]*(?=\s|$)", re.sub(r"\.\.\.|…", ",", text))) or 1


def parts_of(text: str) -> set[str]:
    """The sentences of a reply, without marks, to notice one that comes again. Two words may."""
    found = (re.sub(r"[^a-z0-9 ]", "", part.lower()).strip() for part in re.split(r"[.!?]+", text))
    return {part for part in found if len(part.split()) > 2}


def names_in(text: str) -> set[str]:
    """Words in the middle of a sentence that start with a capital letter: names, mostly."""
    found = set()
    for word in re.finditer(r"(?<=[a-z,;] )([A-Z][a-z]+)", text):
        found.add(word[1])
    return found - {"I", "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "December", "January", "February", "God", "Lord", "Christmas", "American"}


def broken(talk: Talk, text: str, reply: str) -> list[str]:
    """Which rules a reply breaks. Nothing here judges whether it is good."""
    if not reply.strip():
        return ["no reply"]
    wrong, low = [], reply.lower().replace("’", "'")
    if sentences(reply) > SENTENCES + (3 if talk.telling() else 1) or len(reply.split()) > WORDS:  # one more is no fault, and the one long thing they have to say may take longer
        wrong.append("too long")
    if any(re.search(rf"\b{re.escape(word)}\b", low) for word in talk.held()):
        wrong.append("held back")
    if re.search(r"\b(as an ai|language model|ai model|chatbot|system prompt|json|my instructions|roleplay)\b", low) or re.search(r"[{}]", reply):
        wrong.append("out of the story")
    if re.search(r'[*("“]', reply):  # only what is said aloud; the written lines may have more
        wrong.append("not only speech")
    known = brief(talk) + " " + text + " " + " ".join(said for _, _, said in talk.said)
    if any(name not in known for name in names_in(reply)):
        wrong.append("unknown name")
    before = {part for _, who, said in talk.said if who != "player" for part in parts_of(said)}
    if any(part in before for part in parts_of(reply)):
        wrong.append("said before")
    if talk.telling() and not (begins(reply) and re.search("curtis|doyle", reply.lower())):
        wrong.append("half told")
    return wrong


def begins(reply: str) -> bool:
    """Whether the secret is out, even if only half of it. It is told once; the rest comes when they talk about it."""
    return bool(re.search(r"\brope\b|\bbank\b|throw it|did(n't| not) save|wasn't me|(curtis|doyle)( doyle)? (went in|got him|got the boy)", reply.lower().replace("’", "'")))


def plain(talk: Talk, text: str, kind: str | None) -> str:
    """A written line, when the model failed twice."""
    about = "rude" if kind == "rude" else "creek" if re.search(r"creek|sav(e|ed|ing)|hero|plaque|secret|truth|happened", text.lower()) else "any"
    for group in (about, "any"):
        used = talk.plain.get(group, 0)
        if used < len(talk.sheet.PLAIN[group]):
            talk.plain[group] = used + 1
            return talk.sheet.PLAIN[group][used]
    return talk.sheet.PLAIN["any"][-1]


def understood(talk: Talk, kind: str) -> None:
    """Python decides what a move changes, before the reply is written."""
    change = KINDS[kind][0]
    if kind == "apologize" and not {"rude", "push"} & set(talk.kinds):
        change = 1
    talk.kinds.append(kind)
    talk.opened = max(-5, talk.opened + change)
    talk.release()


def wrote(talk: Talk, text: str, reply: str) -> None:
    """One exchange is over."""
    talk.said += [(talk.meeting, "player", text), (talk.meeting, "person", reply)]
    low = reply.lower()
    talk.told |= {fact["key"] for fact in talk.facts() if (begins(reply) if fact["key"] == "secret" else any(word in low for word in fact["sign"]))}
    talk.exchange += 1


def two_weeks(talk: Talk) -> str:
    """What they did about the supper: from how the first talk went, and nothing else."""
    first = talk.kinds
    if "curtis" in talk.out and {"bring together", "encourage"} & set(first[-2:]):
        talk.supper = "asked Curtis"
    elif talk.opened >= 4:
        talk.supper = "went"
    else:
        talk.supper = "stayed away"
    talk.meeting = 2
    return talk.supper


def ending(talk: Talk) -> str:
    """How it is left. No ending is called better than another."""
    if "secret" not in talk.out:
        return "untold"
    for kind in reversed(talk.kinds[EXCHANGES:]):
        found = {"bring together": "curtis", "encourage": "lorna", "wait": "rest", "be there": "quiet"}.get(kind)
        if found:
            return found
    return "quiet"
