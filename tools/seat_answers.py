"""The seat, third version: every move gets an answer (step 1 of docs/superpowers/specs/
2027-01-01-friends-partners-and-who-knows-what.md, section 11). Marked EXAMPLE, outside the game.

It changes no rule of the engine, reads no world and saves nothing. The texts are plain facts, not lines. Six people, six
evenings two weeks apart, two conversations each. An evening is `evening()`, up to two `act()`, then `close()`.

Chance never decides whether something is answered, only which answer comes: each is picked from a table in
tools/seat/answers.json by the truth, by who they are and by how the player has treated them. All draws are keyed, so the same
moves give the same evenings, and asking changes nothing. tools/seat_answers_count.py counts, tools/seat_play.py is for playing.
"""
import copy
import dataclasses
import json
import pathlib

from origin.engine.rng import draw
from origin.world import names
from seat_circle import SHARES, Person, likes, pick

V = json.loads((pathlib.Path(__file__).parent / "seat" / "answers.json").read_text("utf-8"))
NAMES = names.read()
SIZE, ONE, TWO, TOUCHED = 6, 0, 1, 2  # who confided, the friend, and somebody it touches; the other three have their own worries
OTHERS = (2, 3, 4, 5)
TRUTHS = tuple(V["truths"])
VOICES = ("Chatty", "Quiet", "Careful", "Blunt")
WAYS = ("ask", "dodge", "encourage", "share", "speak up", "help", "bring together", "tell", "refuse", "apologize", "be there")
QUESTIONS = {
    "should I": "{p} asks you whether to say it to {two}, or to wait.",
    "what is wrong": "{p} asks you whether something is the matter with {one}.",
    "did you say": "{p} asks you whether you said anything to {two}.",
    "did you know": "{p} asks you whether you knew about it all along.",
    "what is it with them": "{p} asks you what is going on between {one} and {two}.",
    "needs you": "{p} asks whether you have a minute, and tells you: {fact}"}
EVENTS = {
    "invited": "{one} has asked {two} to the movies this week.",
    "talked": "{one} and {two} were seen in the parking lot, talking for a long time.",
    "walked": "{two} has asked {one} to come for a walk by the river.",
    "stepped back": "{one} comes with other people and talks to everybody tonight.",
    "asked around": "{two} has asked {x} about {one}.",
    "same message": "{one} and {two} met alone this week, because you asked them to.",
    "took turns": "{p} and {x} came at the same time, because you asked them to.",
    "passed on": "{p} was seen talking to {two} outside, before coming in."}
HEARD = {  # what can be seen of somebody in the conversation itself: (they take it well, they don't)
    "dodge": ("{p} lets it go.", "{p} sees that you avoid the question."),
    "encourage": ("{p} nods slowly.", "{p} says that this is easy for you to say."),
    "share": ("{p} listens to the end.", "{p} asks why you are telling this."),
    "speak up": ("{p} thinks about it.", "{p} says that you don't know the whole story."),
    "help": ("{p} accepts.", "{p} accepts, and wants to pay you back."),
    "bring together": ("{p} says yes.", "{p} asks what you are up to, and says yes."),
    "tell": ("{p} sits very still.", "{p} asks why you, of all people, are saying this."),
    "refuse": ("{p} accepts that.", "{p} expected more of you."),
    "apologize": ("{p} accepts it.", "{p} hears it and needs time."),
    "be there": ("{p} talks about this and that with you.", "{p} says little, but stays.")}
FRIEND_SAYS = {
    "just a friend": "{p} says that {one} is a good friend, and nothing else.", "joke": "{p} makes a joke of it.",
    "avoid": "{p} talks about something else.", "has wondered": "{p} has wondered about it, years ago.",
    "there is somebody": "{p} says that there may be somebody, and not who.",
    "fears to lose them": "{p} says that this friendship must not break, whatever happens."}
OTHERS_THINK = {
    "more than friends": "{p} thinks that {two} sees more in {one} than a friend.", "only friends": "{p} thinks that {two} sees a friend in {one}.",
    "somebody else": "{p} thinks that {two} looks at somebody else.", "asks you back": "{p} wants to know why you ask."}


@dataclasses.dataclass(frozen=True)
class Move:
    way: str
    who: int
    about: object = None  # somebody else, or which kind of this way


@dataclasses.dataclass(frozen=True)
class Fact:
    """Something anybody in the room can see or hear. `kind` is scene, event, touched, worry or mark."""
    kind: str
    key: str
    who: int | None = None
    other: int | None = None


@dataclasses.dataclass(frozen=True)
class Evening:
    place: tuple  # where each of the six sits
    facts: tuple
    question: tuple | None  # (who, which of QUESTIONS)


class Circle:
    def __init__(self, seed: int):
        self.seed, self.at, self.now = seed, 0, None
        self._cast()
        self.trust = [between(V["trust"]["others"], self.roll("trust", i)) for i in range(SIZE)]
        self.trust[ONE] = V["trust"]["one"]
        self.truth = pick(V["truths"], self.roll("truth"))
        self._people()
        self.state, self.time_until, self.courage = "unspoken", None, 0
        self.knows = 2 if self.truth == "already knows" else int(self.roll("suspects") < 0.5)
        self.closeness, self.hurt, self.honest = between(V["closeness"], self.roll("close")), 0.0, False
        self.one_acts, self.two_acts = (self._when(V["own"][key], key) for key in ("one acts", "friend acts"))
        self.wrongs = {}  # (who, what the player did to them): hidden, known or made up
        self.known, self.asked, self.shared, self.used = set(), set(), set(), set()
        self.brought = self.walked = False
        self.questions = [(1 + int(self.roll("first question") * 2), ONE, "should I"), (3, TWO, "what is wrong"),
                          (4, TOUCHED, "what is it with them")]
        self.questions += [(self.turns[i][0], i, "needs you") for i in range(1, SIZE)]
        self._next()
        self.talked, self.log = [], []

    # Who they are

    def roll(self, what: str, who: int = 0) -> float:
        return draw(self.seed, who, what, self.at)

    def _when(self, limits: list, what: str) -> int:
        return limits[0] + int(self.roll(what) * (limits[1] - limits[0] + 1))

    def _cast(self) -> None:
        self.people, given = [], names.Names(NAMES)
        self.names, near = [], set()
        for i in range(SIZE):
            sex = "f" if draw(self.seed, i, "sex", 0) < 0.5 else "m"
            whom = int(pick(dict(enumerate(SHARES[sex])), draw(self.seed, i, "whom", 0)))
            self.people.append(Person(i, sex, 22 + int(draw(self.seed, i, "age", 0) * 16), whom, frozenset(), 0, 0,
                                      draw(self.seed, i, "empathy", 0)))
        self.voices = [VOICES[int(draw(self.seed, i, "voice", 0) * 4)] for i in range(SIZE)]
        for p in self.people:
            choices = [name for name in given.suiting(p.sex, 2026 - p.age) if name[0] not in near]  # six different first letters
            self.names.append(choices[int(draw(self.seed, p.id, "name", 0) * len(choices))])
            near.add(self.names[-1][0])

    def _people(self) -> None:
        """Nobody loves against their preference: whoever confided, the friend and a third are drawn again until it fits."""
        def fits() -> bool:
            one, two = self.people[ONE], self.people[TWO]
            self.third = next((i for i in OTHERS if likes(two, self.people[i].sex) == 1), None)
            return likes(one, two.sex) > 0 and {"the same": likes(two, one.sex) > 0, "somebody else": self.third is not None}.get(self.truth, True)
        attempt = 0
        while not fits():
            attempt += 1
            for i in (ONE, TWO):
                whom = draw(self.seed, i, "whom", attempt)
                old = self.people[i]
                self.people[i] = dataclasses.replace(old, preference=int(pick(dict(enumerate(SHARES[old.sex])), whom)))
        kinds = sorted((kind for kind in V["worries"] if kind != "between"), key=lambda kind: draw(self.seed, 0, kind, 0))
        self.worry = [None, kinds[0], "between", *kinds[1:4]]
        self.with_whom = [None] * SIZE  # for a quarrel, and for somebody new
        for i, kind in enumerate(self.worry):
            if kind in ("new", "quarrel"):
                rest = [j for j in OTHERS if j != i]
                self.with_whom[i] = rest[int(draw(self.seed, i, "with", 0) * len(rest))]
        self.turns, self.stage, self.worry_state = [None] * SIZE, [0] * SIZE, ["open"] * SIZE
        for i in range(1, SIZE):
            first = 2 + int(draw(self.seed, i, "turns", 0) * 3)
            self.turns[i] = (first, first + 1 + int(draw(self.seed, i, "ends", 0) * 2))

    def copy(self) -> "Circle":
        new = copy.copy(self)
        for name, value in vars(self).items():
            if isinstance(value, (list, dict, set)):
                setattr(new, name, value.copy())
        return new

    def _next(self) -> None:
        self.scene, self.events, self.marks = None, [], {}

    def _pick(self, weights: dict, what: str, who: int = 0) -> str:
        return pick(weights, self.roll(what, who))

    # An evening

    def evening(self) -> Evening:
        self.at += 1
        scene, events, marks = self.scene or self._habit(), self.events, self.marks
        self._next()
        self.talked, self.changed = [], False
        place = ["window booth", "window booth", "corner table", "corner table", "second booth", "second booth"]
        for i, kind in enumerate(self.worry):
            if kind == "new" and i not in (ONE, TWO) and self.worry_state[i] == "open":
                place[i] = "counter"
        seated = {}
        for i, (tone, way) in sorted(marks.items()):
            seated[i] = self._mark(i, tone, way, i in OTHERS)
            if seated[i] in ("sits with you", "sits far"):
                place[i] = "with you" if seated[i] == "sits with you" else "far end"
        for i in OTHERS:
            if i not in marks and not any(i in (f.who, f.other) for f in events) and self.roll("away", i) < V["away"]:
                place[i] = "away"
        free = [i for i in OTHERS if place[i] not in ("away", "with you", "far end")] or [i for i in OTHERS if place[i] != "away"]
        x = free[int(self.roll("x") * len(free))]
        if scene == "brings":
            place[x] = "window booth"
        elif scene == "apart":
            place[TWO] = place[x]
        elif scene == "friend away":
            place[TWO] = "away"
        elif scene == "one away":
            place[ONE], place[TWO] = "away", place[x]
        elif scene == "group":
            place[ONE] = place[TWO] = place[x] = "big table"
        facts = [Fact("scene", scene, None, x)]
        for fact in events:
            facts += self._seated(fact, place, seated)
        for i in range(1, SIZE):
            if self.worry_state[i] == "open" and place[i] != "away" and self.at == 1 + i % 2 and not any(
                    f.kind == "worry" and f.who == i for f in facts):
                facts.append(Fact("worry", f"sign {self.stage[i]}", i, self.with_whom[i]))
        for i, key in seated.items():
            other = next((j for j in OTHERS if j != i and place[j] != "away"), None)
            if place[i] == "away":
                key = "sends word" if marks[i][0] else "word of warning"
            facts.append(Fact("mark", key, i, other))
        self._count(scene)
        self.last_scene = scene
        here = [i for i in range(SIZE) if place[i] != "away"]
        question = next(((who, what) for when, who, what in sorted(self.questions, key=lambda q: (q[2] not in ("did you say", "did you know"), q))
                         if when <= self.at and who in here and self._still(who, what)), None)
        if question:
            self.questions = [q for q in self.questions if q[1:] != question]
            if question[1] == "needs you":
                self.known.add(question[0])
        self.now = Evening(tuple(place), tuple(facts), question)
        return self.now

    def _seated(self, fact: Fact, place: list, seated: dict) -> list[Fact]:
        """Puts somebody where this fact says they are. What cannot be seen because they are away comes later."""
        i, x = fact.who, fact.other
        if fact.kind == "touched" and i not in seated:
            to = {"with one": place[ONE], "with two": place[TWO], "joins": place[ONE], "elsewhere": place[x] if x is not None else None}
            if to.get(fact.key) == "away" or (
                    fact.key in ("joins", "watches") and place[ONE] != place[TWO]):
                fact = dataclasses.replace(fact, key="alone")
            place[i] = to.get(fact.key, "small table")
        elif fact.kind == "touched":
            return []
        elif fact.kind == "worry" and place[i] == "away":
            self.events.append(fact)
            return [Fact("mark", "sends word", i, next(j for j in OTHERS if place[j] != "away"))]
        elif fact.key == "took turns" or fact.key == "better" and self.worry[i] in ("new", "quarrel"):
            if i != TWO and i not in seated and place[x] != "away":
                place[i] = place[x]
        return [fact]

    def _habit(self) -> str:
        if self.state == "unspoken":
            return self._pick(V["scenes"]["usual"][self.truth], "usual")
        return self._pick(V["scenes"][f"after {self.state}"], "usual")

    def _mark(self, i: int, warm: bool, way: str, may_move: bool) -> str:
        """How somebody shows what they think of the player. Never twice the same while there is another."""
        kind = "warm" if warm else "cool"
        choices = list(V["marks"][kind]) + list(V["marks"][f"{kind} seat"]) * 2 * may_move
        fresh = [key for key in choices if (i, key) not in self.used] or choices
        key = fresh[int(self.roll("mark", i) * len(fresh))]
        self.used.add((i, key))
        return key

    def _count(self, scene: str) -> None:
        self.closeness = max(0, min(100, self.closeness + V["effects"][scene]))
        if self.hurt:
            hurt = V["hurt"]
            self.hurt = max(0, self.hurt - hurt["heals"] - hurt["good evening"] * (scene in ("together", "comes over", "group")))

    def _still(self, who: int, what: str) -> bool:
        if what in ("should I", "what is wrong"):
            return self.state == "unspoken"
        if what == "needs you":
            return self.worry_state[who] == "open"  # also if the player has asked before: asking changes nothing
        return what != "did you say" or self.wrongs.get((ONE, "told"), self.wrongs.get((ONE, "hinted"))) == "hidden"

    def here(self, i: int) -> bool:
        return self.now.place[i] != "away"

    # What the player can do

    def options(self, who: int) -> list[Move]:
        """Only what fits this person and this moment."""
        if not self.here(who) or who in self.talked or len(self.talked) == V["talks"]:
            return []
        asked = self.now.question[1] if self.now.question and self.now.question[0] == who else None
        found = []
        if asked:
            found += [Move("dodge", who, "let it pass"), Move("dodge", who, "turn it around"), Move("refuse", who)]
        pair, unspoken, rift = (ONE, TWO), self.state == "unspoken", self.state == "unclear"
        worry = self.worry[who] if who in self.known and self.worry_state[who] == "open" else None
        eased = V["worries"][worry]["eased"] if worry else []
        if (who, "the two", self.state) not in self.asked:
            found.append(Move("ask", who, "the two"))
        if who != ONE and who not in self.known and self.worry_state[who] == "open":
            found.append(Move("ask", who, "how they are"))
        if who == ONE and self.state in ("unspoken", "time", "unclear"):
            found += [Move("encourage", who, "to speak"), Move("encourage", who, "to wait")]
        elif who == TWO and self.state in ("unspoken", "unclear") or "encourage" in eased:
            found.append(Move("encourage", who, "to speak"))
        if who not in self.shared:
            found.append(Move("share", who))
        if who in pair and (rift or unspoken and (asked == "what is wrong" or self.last_scene in ("early", "apart", "friend away", "one away"))):
            found.append(Move("speak up", who, pair[1 - who]))
        for i in self.known:
            if self.worry[i] == "quarrel" and self.worry_state[i] == "open" and who in (i, self.with_whom[i]):
                found += [Move("speak up", who, self.with_whom[i] if who == i else i), Move("bring together", who, self.with_whom[i] if who == i else i)]
        if who == TOUCHED and rift:
            found.append(Move("speak up", who, TWO))
        if "help" in eased:
            found.append(Move("help", who))
        if who in pair and (unspoken or rift):
            found.append(Move("bring together", who, pair[1 - who]))
        if worry == "new":
            found.append(Move("bring together", who, self.with_whom[who]))
        if who in (TWO, TOUCHED) and unspoken and (who, "told") not in self.asked:
            found.append(Move("tell", who))
        if any(key[0] == who and how != "made up" for key, how in self.wrongs.items()):
            found.append(Move("apologize", who))
        found.append(Move("be there", who))
        if asked:  # whoever asks gets an answer, and not something else
            if asked == "did you know" and Move("apologize", who) not in found:
                found.append(Move("apologize", who))
            fits = {"should I": ("encourage", "share"), "what is wrong": ("tell", "speak up", "share"), "what is it with them": ("tell",),
                    "did you say": ("apologize",), "did you know": ("apologize",), "needs you": eased}[asked]
            found = [move for move in found if move.way in ("dodge", "refuse", *fits)]
        return found

    def act(self, move: Move) -> tuple:
        """One conversation: (what kind of answer, which one, and a worry if they tell it), as it is seen or heard at once."""
        if move not in self.options(move.who):
            raise ValueError(f"not now: {move}")
        who, asked = move.who, self.now.question
        reply = asked[1] if asked and asked[0] == who else None
        self.talked.append(who)
        knew = who in self.known or who == ONE
        if move.way == "ask":
            return self._ask(who, move.about)
        chance = self.trust[who] / 100 + V["tone"][move.way] + 0.1 * (self.people[who].empathy - 0.5)
        warm = self.roll("tone", who) < chance
        getattr(self, "_" + move.way.replace(" ", "_"))(who, move.about, warm, reply)
        if reply and move.way in ("dodge", "refuse"):
            self._left_alone(who, reply)
        self.marks.setdefault(who, (warm, move.way))  # whatever else comes of it, they show how they took it
        self.trust[who] = max(0, min(100, self.trust[who] + V["trust"]["warm" if warm else "cool"]))
        tells = () if knew or who not in self.known else (self.worry[who],)
        return move.way, "well" if warm else "badly", *tells

    def _ask(self, who: int, about: str) -> tuple[str, str]:
        """Changes nothing but what the player knows."""
        if about == "how they are":
            self.known.add(who)
            return "worry", self.worry[who]
        self.asked.add((who, "the two", self.state))
        roll = draw(self.seed, who, "thinks", 0)
        if who == ONE:
            return "one", {"unspoken": "still", "time": "waits", "unclear": "no answer"}.get(self.state, "between us")
        if who == TWO:
            return ("two", "between us") if self.state in ("yes", "no") else ("friend", pick(V["friend_says"][self.truth], roll))
        return "other", pick(V["others_think"][self.truth], roll)

    def _wrong(self, who: int, what: str, known: bool) -> None:
        if self.wrongs.get((who, what)) not in ("hidden", "known") or known:
            self.wrongs[who, what] = "known" if known else "hidden"
        if known:
            self.trust[who] = max(0, self.trust[who] + V["costs"][what])

    def _ease(self, who: int, warm: bool) -> bool:
        """The worry is over, and everybody can see it on the next evening."""
        if self.worry_state[who] != "open":
            return False
        self.worry_state[who] = "better"
        self.events.append(Fact("worry", "better", who, self.with_whom[who]))
        self.log.append((self.at, "the player eased a worry of", who, None))
        return True

    # Each way, and what comes of it

    def _encourage(self, who, about, warm, reply) -> None:
        if who not in (ONE, TWO) or who == TWO and self.state not in ("unspoken", "unclear"):
            self._ease(who, warm)
        elif about == "to wait":
            self.one_acts, self.changed = max(self.one_acts, self.at) + 2, True
            self._scene("stepped back", "stepped back")
        else:
            if (who, about) in self.shared:  # once is encouraging, twice is pushing
                self._wrong(who, "pushed", True)
                self.marks[who] = (False, "encourage")
            self.shared.add((who, about))
            self._one_moves() if who == ONE else self._two_moves()

    def _share(self, who, about, warm, reply) -> None:
        self.shared.add(who)
        if who == ONE and self.state == "unspoken":
            if self.roll("takes from it") < 0.5:
                self._one_moves()
            else:
                self.one_acts, self.changed = max(self.one_acts, self.at) + 1, True
                self._scene("stepped back", "stepped back")
        elif who == TWO and self.state == "unspoken" and self.roll("understands") < 0.35 + 0.5 * self.people[TWO].empathy:
            self._understands("hinted")
            self.marks[who] = (warm, "share")
        else:
            self.known.add(who)
            if who == ONE or not ("share" in V["worries"][self.worry[who]]["eased"] and self._ease(who, warm)):
                self.marks[who] = (warm, "share")

    def _speak_up(self, who, about, warm, reply) -> None:
        if {who, about} == {ONE, TWO}:
            self.marks[who] = (warm, "speak up")
            if self.state == "unclear":
                self._talk(again=True)
            else:
                self._scene("spoken up for", None)
        elif who == TOUCHED and about == TWO and self.state == "unclear":
            self.events.append(Fact("touched", "joins", who, None))
        else:
            for i in (who, about):
                if self.worry[i] == "quarrel":
                    self._ease(i, warm)

    def _help(self, who, about, warm, reply) -> None:
        self._ease(who, warm)
        if not warm:
            self.marks[who] = (warm, "help")

    def _bring_together(self, who, about, warm, reply) -> None:
        if {who, about} != {ONE, TWO}:
            self.events.append(Fact("event", "took turns", who, about))
            for i in (who, about):
                if self.worry[i] in ("new", "quarrel"):
                    self._ease(i, warm)
            return
        uneasy = self.knows == 2 and self.truth != "the same"
        for i in (ONE, TWO):
            if self.brought or i == TWO and uneasy:
                self._wrong(i, "set up", True)
                self.marks[i] = (False, "bring together")
        self.brought = True
        self.events.append(Fact("event", "same message"))
        if self.courage or self.state == "unclear":
            self._talk(again=self.state == "unclear")
        else:
            self.courage, self.changed = 1, True
            self._scene("brought together", None)

    def _tell(self, who, about, warm, reply) -> None:
        self.asked.add((who, "told"))
        self._wrong(ONE, "told", False)
        self.marks[who] = (warm, "tell")
        if who == TWO:
            self._understands("told")
        elif self.roll("passes on", who) < 0.5:
            self.events.append(Fact("event", "passed on", who))
            self._understands("told")

    def _understands(self, how: str) -> None:
        """The friend knows now that there is something, and does something about it."""
        self.knows = 2
        self._wrong(ONE, how, False)
        self.log.append((self.at, "understood it", TWO, None))
        asks = (0.45 if how == "told" else 0.2) + 0.15 * (self.voices[TWO] == "Blunt") - 0.1 * (self.voices[TWO] == "Quiet")
        if self.roll("asks outright") < asks:
            self._talk()
        else:
            self._scene("hinted", None)
            self.questions.append((self.at + 1, ONE, "did you say"))

    def _dodge(self, who, about, warm, reply) -> None:
        self.marks[who] = (warm, "dodge")
        if about == "turn it around":  # they talk about themselves instead
            self.known.add(who)

    def _refuse(self, who, about, warm, reply) -> None:
        self.marks[who] = (warm, "refuse")

    def _apologize(self, who, about, warm, reply) -> None:
        for (i, what), how in list(self.wrongs.items()):
            if i != who or how == "made up":
                continue
            self.wrongs[i, what] = "made up"
            cost = V["costs"][what]
            self.trust[who] += -cost * V["costs"]["made up"] if how == "known" else cost * V["costs"]["admitted first"]
            if who == ONE and how == "hidden" and self.state == "unspoken":  # now they know that the friend may know
                self._talk()
        self.marks[who] = (warm, "apologize")

    def _be_there(self, who, about, warm, reply) -> None:
        if who == ONE:
            self.hurt = max(0, self.hurt - V["hurt"]["be there"])
            self.one_acts += self.state == "unspoken" and self.one_acts >= self.at  # comforted, they can wait longer
        eased = who != ONE and who in self.known and "be there" in V["worries"][self.worry[who]]["eased"] and self._ease(who, warm)
        if not eased:
            self.marks[who] = (warm, "be there")

    def _left_alone(self, who: int, reply: str) -> None:
        """A question without an answer. They go on without the player."""
        if reply == "should I" and self.state == "unspoken":
            if self.roll("alone") < 0.5:
                self._one_moves()
            else:
                self.changed = True
                self._scene("stepped back", "stepped back")
        elif reply in ("what is wrong", "what is it with them") and self.state == "unspoken":
            self.knows, self.changed = max(1, self.knows), True
            self._scene("hinted", "asked around")
        elif reply == "did you say":
            self._wrong(ONE, "left out", False)
            if self.state == "unspoken":
                self._one_moves(now=True)
        elif reply == "needs you":
            self._worry_goes_on(who)

    # What they do themselves

    def _scene(self, kind: str, event: str | None) -> None:
        if event:
            other = OTHERS[int(self.roll("asked whom") * len(OTHERS))] if event == "asked around" else None
            self.events.append(Fact("event", event, None, other))
        if self.scene is None or not self.spoken:
            self.scene, self.spoken = self._pick(V["scenes"][kind][self.truth], kind), False

    def _one_moves(self, now: bool = False) -> None:
        """The one who confided does something: first an invitation, then the words. Blunt people skip the first."""
        self.changed = True
        if self.state == "unclear":
            self._talk(again=True)
        elif self.state == "unspoken" and not (self.courage or now or self.voices[ONE] == "Blunt"):
            self.courage, self.one_acts = 1, self.at + 2
            self.log.append((self.at, "invited", ONE, TWO))
            self._scene("invited", "invited")
        elif self.state == "unspoken":
            self._talk()
        elif self.state == "time":
            self._decide()

    def _two_moves(self) -> None:
        self.changed = True
        says = self.knows == 2 or self.truth == "the same" or self.state == "unclear"
        if says and (self.walked or self.roll("walks first") < 0.6):
            self._talk(again=self.state == "unclear")
        else:
            self.knows, self.walked, self.two_acts = max(1, self.knows), True, self.at + 2
            self._scene("spoken up for", "walked")

    def _talk(self, again: bool = False) -> None:
        """It is said. What comes of it is the friend's to decide. Nobody else hears it."""
        weights = dict(V["outcomes"][self.truth])
        if self.knows or again:
            weights = {key: weight * (1 if key == "unclear" else V["prepared"]) for key, weight in weights.items()}
        self.knows, self.changed = 2, True
        self._ends_as(self._pick(weights, "outcome"))
        self.events.append(Fact("event", "talked"))
        for what in ("told", "hinted", "left out"):  # now whoever confided learns what the player did
            if self.wrongs.get((ONE, what)) == "hidden":
                self._wrong(ONE, what, True)
                self.marks[ONE] = (False, what)
        self.questions.append((self.at + 1, TWO, "did you know"))

    def _decide(self) -> None:
        self._ends_as("yes" if self.truth == "the same" else "no")
        self.events.append(Fact("event", "talked"))

    def _ends_as(self, state: str) -> None:
        self.state, self.honest = state, state in ("yes", "no")
        self.time_until = self.at + 2 if state == "time" else None
        self.closeness = max(0, min(100, self.closeness + V["effects"][state]))
        self.hurt = 0.0 if state == "yes" else max(self.hurt, V["hurt"][state]) if state != "no" else V["hurt"]["no"]
        self.log.append((self.at, "talked about it, and it was: " + state, ONE, TWO))
        self.scene, self.spoken = self._pick(V["scenes"][f"after {state}"], "after"), True
        if not any(f.kind == "touched" for f in self.events):
            close = {"yes": 0.8, "no": 0.5, "time": 0.4, "unclear": 0.2}[state]
            keys = ("joins", "watches", "elsewhere") if self.roll("touched") < close else ("with one", "with two", "alone")
            self.events.append(Fact("touched", keys[int(self.roll("touched how") * 3)], TOUCHED, 3 + int(self.roll("touched x") * 3)))

    def _worry_goes_on(self, i: int) -> None:
        if self.worry_state[i] != "open":
            return
        if not self.stage[i]:
            self.stage[i] = 1
            self.events.append(Fact("worry", "sign 1", i, self.with_whom[i]))
            self.turns[i] = (self.at, max(self.turns[i][1], self.at + 1))
            return
        well = self.state != "unclear" if self.worry[i] == "between" else self.roll("ends well", i) < V["worry_ends_well_alone"]
        self.worry_state[i] = "better" if well else "worse"
        self.events.append(Fact("worry", self.worry_state[i], i, self.with_whom[i]))

    def close(self) -> None:
        """The two weeks until the next evening. What nobody did for them, they do themselves."""
        if not self.changed:
            if self.state == "time" and self.at >= self.time_until:
                self._decide()
            elif self.state == "unspoken" and self.at >= self.one_acts:
                self._one_moves()
            elif self.state == "unspoken" and self.at >= self.two_acts:
                self._two_moves()
        for i in range(1, SIZE):
            if self.at in (self.turns[i][0] - 1, self.turns[i][1]) and not any(f.kind == "worry" and f.who == i for f in self.events):
                self._worry_goes_on(i)

    def end(self) -> dict:
        """Three separate figures for the two, and beside them how the others fare. Never one score, and never shown."""
        return {"closeness": self.closeness, "hurt": self.hurt >= V["hurt"]["shown"], "honest": self.honest,
                "worries": self.worry_state.count("better"), "trusted": min(self.trust[ONE], self.trust[TWO]) >= 45}


Circle.spoken = False  # whether the scene for the next evening comes from something that was said


def between(limits: list, roll: float) -> float:
    return limits[0] + (limits[1] - limits[0]) * roll


# Plain facts as text

def say(circle: Circle, text: str, who: int | None = None, other: int | None = None) -> str:
    name = circle.names
    fact = V["worries"][circle.worry[who]]["fact"] if who and "{fact}" in text else ""
    text = text.replace("{fact}", fact)
    return text.format(p=name[who] if who is not None else "", x=name[other] if other is not None else "somebody",
                       one=name[ONE], two=name[TWO])


def told(circle: Circle, fact: Fact) -> str:
    """One fact as a sentence."""
    if fact.kind == "scene":
        text = V["scene_facts"][fact.key]
    elif fact.kind == "event":
        text = EVENTS[fact.key]
    elif fact.kind == "touched":
        rift, close = ("with one", "with two", "alone"), ("elsewhere", "watches", "joins")
        text = V["touched"]["rift"][rift.index(fact.key)] if fact.key in rift else V["touched"]["close"][close.index(fact.key)]
    elif fact.kind == "worry":
        worry = V["worries"][circle.worry[fact.who]]
        text = worry["signs"][int(fact.key[-1])] if fact.key.startswith("sign") else worry[fact.key]
    else:
        text = next(marks[fact.key] for marks in V["marks"].values() if fact.key in marks)
    return say(circle, text, fact.who, fact.other)


def heard(circle: Circle, move: Move, answer: tuple) -> str:
    kind, key, *tells = answer
    text = {"worry": lambda: V["worries"][key]["fact"], "friend": lambda: FRIEND_SAYS[key], "other": lambda: OTHERS_THINK[key],
            "two": lambda: "{p} says that this is between the two of them.",
            "one": lambda: {"still": "{p} still wants to be more than a friend to {two}.", "waits": "{p} is waiting for an answer.",
                            "no answer": "{p} got no clear answer.", "between us": "{p} says that this is between the two of them."}[key],
            }.get(kind, lambda: HEARD[kind][key == "badly"])()
    text += "".join(" {p} tells you something, too: " + V["worries"][worry]["fact"] for worry in tells)
    return say(circle, text, move.who, circle.with_whom[move.who])
