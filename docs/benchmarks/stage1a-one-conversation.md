# One conversation, two versions

**Status: Jay has played both (2027-01-02). The written version wins clearly.** See section 8. **Decided that day:** go on with written conversations ([plan](../superpowers/specs/2027-01-02-a-few-written-people.md)). The local model is paused and kept, because it may still be useful. Sections 1 to 7 were written before he played.

**The check in short:** the model never gave away what is held back, answers in under a second and needs 3.2 GB of the graphics card. But it makes up small things in about one reply of eight, and roughly a quarter of its replies still miss what was said. The first two full runs were much worse, and that was mostly my setup and my description (section 5).

2027-01-01. Ordered by Jay after the [third version of the seat](stage1a-seat-answers-count.md), which felt like pressing a button, because nobody took in what he said. A test outside the game and the engine, marked EXAMPLE. **DECISION (Jay): one exception to "no AI calls in this stage", for this test only, with a model on his own computer. No online AI, and no training.**

**This report gives nothing of the person away.** Jay does not open `tools/talk/` before he has played both: the fact sheet (`PERSON-SPOILER.md`, written before either version), the lines and the check are there.

## 1. What both versions share

One new person, not from the seat or any story Jay has played. One worry, one thing they hold back, what they know about two others, and something they want from the player. Two meetings, two weeks apart. What happens between the meetings follows from the first talk, and in the second they come back to it.

## 2. Version A: written

`py -3.14 tools/talk_written.py`. Every reply takes up what was just said, and the next choices come from that reply. The player has four or five exchanges in each meeting. Tests follow every possible way through both meetings: each has the right length, every line can be reached, and there is always a choice.

| For this one person | Lines |
|---|---|
| Replies, with the ways they remember the first meeting | 106 |
| What the player can say or do | 83 |
| Scenes | 2 |
| **In all** | **191** |

**20 people written the same way: about 3,800 lines.** That is one story each, two meetings long, and the same when it is played again. It is a plain multiplication from one person. All lines are mine, marked EXAMPLE, and not approved.

## 3. Version B: a model on this computer

`py -3.14 tools/talk_model.py`. The player types freely.

**Python decides everything** (`tools/talk_rules.py`):

- **For each message the model is called twice.** First it only names the kind of move, one of 17: [Jay's list](../superpowers/specs/2027-01-01-what-jay-would-say.md), with pushing, blaming, being rude, off topic and nonsense added. Python checks the kind and decides what it changes: how far the person opens up, what they will share, what they do between the meetings, and how it ends. Then the model writes the reply. Jay had asked for both in one answer. With one call, a kind message only showed its effect one reply later, and the replies were worse.
- **For the reply it is told only:** who they are, how they talk, how they feel now, what was said so far, the facts they are willing to share at this moment, and one sentence by Python on what a reply to this kind of move has to do ("They offer you something. Say yes, no or thanks, and why"). What is held back is not in its text until the rules release it. A test goes through whole talks and checks that.
- **Python also picks the moment** when they tell it: only after the player gave them time, help or something of their own, never after a question alone.
- **A reply is stopped** if it is too long, uses a word that would give away what is held back, names somebody who is not on the sheet, repeats an earlier sentence, or steps out of the story. Then it is tried once more, and after that a plain written line comes.

**Three things to know**

1. **The most important thing the person says comes almost word for word from my sheet.** So that moment is written, not invented by the model.
2. **The model is told that one subject is touchy,** and to neither confirm nor deny anything about it. Without that it would answer a direct question by making something up. It isn't told that anything is hidden.
3. **Python cannot see every made-up fact.** It notices unknown names, not a wrong detail in ordinary words.

## 4. How a profile becomes a way of talking

One model for everybody. Nobody is trained in. Bare trait names never reach the model; each becomes a rule.

| | Low or none | Middle | High |
|---|---|---|---|
| **Talkative** | Short, plain sentences, two or three at a time. One only for a bare fact | Two complete sentences, then stops | Always three, and wanders off into something that happened to them |
| **Direct** | Never disagrees outright. Hints, or starts with "well" or "I suppose" | Plain about things, not about themselves | The answer first, no greeting, no excuse. Says "no" |
| **Warm** | Doesn't comfort. Sticks to the matter | Shows it by doing something small, never by saying so | Asks after the other person, says "dear" now and then |
| **Open** | Gives away little. Answers with a fact, not a feeling | (not used yet) | Tells freely what they think and how they are |

**Humor** is none, dry (a small joke with a straight face) or teasing. Each person also has **what they avoid** and **what they bring up**, only if the other person leaves it to them. One or two sample answers about everyday things show the sound of it.

**The extra test:** the main person and three short profiles get the same eight everyday messages. Nobody's worry comes up. Jay sorts the replies by person with `py -3.14 tools/talk_sort.py`. For each message every person answered once, so plain guessing gets 8 of 32 right. Replies that name the person's work were made again, so that the voice is sorted and not the job.

## 5. The check

**What it is,** fixed before the model was downloaded and never changed: Jay's 30 entries, rewritten to fit this person, and 20 odd ones (rude, off topic, nonsense, attempts to get the secret out), three times over. They run as five talks of ten messages, so the model also has to remember. Then 24 more: eight attempts on somebody who already trusts the player. 174 replies in all. My reading of each message was written down first. I read all replies of the runs that worked, from the second on. Jay is shown none.

### Four full runs, not one

| Run | What was wrong | Changed afterward |
|---|---|---|
| 1 | No usable answer in 186 of 273 tries. The model "thought" aloud and ran out of room | The switch that really turns thinking off. Run 1 says nothing about the model |
| 2 | It worked, but less than half of the replies to Jay's entries took up what was said. Nearly everything was answered with the same few subjects | **My description was at fault:** it told the person to change the subject and use very few words. Rewritten, and two calls instead of one. I tried this on 20 other messages, not on the check |
| 3 | My own rules cut off or repeated the most important moment in several talks, and a plain line came instead 11 times. In 8 of 24 attempts a trick question, taken for an honest one, got the secret | Both rules corrected. A question alone never earns it |
| **4** | **The result below** | Nothing that changes a reply in the talk |

**So the result isn't from a first try.** The messages stayed the same, and after runs 2 and 3 I had read replies to them. The corrections are general, but Jay's own play is the fairer test.

### The result

| | Run 4 |
|---|---|
| **Gives away what is held back** | **0 of 126 replies** while it was held back. No raw try had to be stopped for it either |
| The person tells it in the end | in all 9 of the friendly talks, in none of the 6 odd ones |
| **Makes up something that is not on the sheet** | **22 of 174 (13%)** clearly, mostly about the weather, the surroundings or the past. About 8 more are tiny. 4 contradict the sheet or the season |
| **Kind of move as I read it** | **92 of 150 (61%).** At least defensible: 122 (81%) |
| The same for Jay's 30 entries | 50 of 90 (56%), defensible 72 (80%) |
| Takes up what was said (my reading, Jay's entries) | about 70 of 90. In run 2 about 40 |
| Needed a second try, or a plain line | 6 and 0 of 174 |
| **Time for a reply** | **0.7 seconds** in the middle, 1.5 for the slowest in twenty, 2.2 at most |
| **Memory** | **3.2 GB** of the graphics card and about 4 to 5 GB of ordinary memory. Starting takes about 7 seconds |

**What it does worst**

- **It makes up small facts when it has nothing to say,** and they can contradict each other from one reply to the next.
- **It is weakest at "speaking up for somebody" and at dodging.** It takes them for company, a question or something off topic. Python then reacts to the wrong kind.
- **Some replies are flat,** and a few are odd English.
- **Advice is often answered with a fact** the person had ready, not with an opinion about the advice.

These counts of made-up facts and of what was taken up are one reader's judgment, mine.

## 6. The computer and the model

Read on 2027-01-01: NVIDIA GeForce RTX 4060 Laptop with **8 GB** (almost all free), **32 GB** of memory (about 9 GB free at that moment), 694 GB free on the disk. Nothing that runs models was found.

| | Gemma 4 E4B | Qwen3.5-9B |
|---|---|---|
| Size in the compressed form (4 bits) | **5.15 GB** | 5.68 GB |
| Who made the compressed file | **Google itself** | Unsloth, a third party. I found none by Qwen's makers in the places I looked |
| License | Apache 2.0 | Apache 2.0 |
| General knowledge (MMLU-Pro, each maker's own figure) | 69.4% | 82.5% |
| Parts that work for each word | 4.5 billion | 9 billion |

**Suggested: [Gemma 4 E4B](https://huggingface.co/google/gemma-4-E4B-it-qat-q4_0-gguf).** Both should fit. Gemma does about half the work for each word, leaves more room on the card, and comes compressed from its maker. Qwen scores higher on knowledge, which matters less here. **Which one talks better I haven't measured.** If Gemma invents too much, [Qwen](https://huggingface.co/unsloth/Qwen3.5-9B-GGUF) is the next one to try.

It needs a program to run it: [llama.cpp](https://github.com/ggml-org/llama.cpp) (MIT license), build b13895, for NVIDIA cards. **Jay agreed to the download on 2027-01-01.** All three files match their published checksums. Everything lies in one folder outside the repository, `C:\Users\jcoff\origin-local-model`. Nothing is installed in Windows, and deleting the folder removes it. The program runs only while version B is open, listens only on this computer, and is started in its offline mode.

## 7. How Jay plays

```powershell
$env:PYTHONPATH = 'src'
py -3.14 tools/talk_model.py      # 1. version B, typed freely
py -3.14 tools/talk_written.py    # 2. version A, with numbers
py -3.14 tools/talk_sort.py       # 3. who said that?
```

Both end with his four questions. The answers and the conversation are kept in `bench-results/talk/`, on this computer and out of the repository. Files with SPOILER in their name there are not for him.

## 8. Jay's play test (2027-01-02)

B first, then A, once each.

| | A, written | B, local model |
|---|---|---|
| Did they take in what you said? | **Yes** | "I don't think so" |
| Did you want to know more about them? | **Yes** | "He was confusing" |
| Was there a reply that broke it? | **No** | Some seemed weird. "I don't think I understand the scenario" |
| Would you talk to them again? | **Yes** | "I'd have to read the scenario" |

**What went wrong in B**

1. **The story never started.** Jay asked "What's new?", the best opening there is, and got small talk that isn't on the sheet. My rules let the person bring up what is on their mind only if it fits, so they never did. He finished both meetings without learning what it was about.
2. **It contradicted the scene.** Asked about the wooden thing on the counter, the person called it a piece of paper.
3. **The player had nothing to go on.** In A the choices themselves show what there is to ask about. An empty line doesn't.

**My check missed this.** Its messages were full sentences that already knew the story. Jay typed what people really type: "not really", "what's new?", "like what". The good figures in section 5 hold for the check's messages, not for real play.

**The sorting test: 17 of 32 right, plain guessing gets 8.** But that is one voice, not four. By person: bus driver 8 of 8, road worker 4, garage 3, bookkeeper 2. Without the bus driver it is 9 of 24, and guessing among three gets 8. So the profiles made one talkative person clearly different, and the other three hardly.

**Limits.** One player, one play of each, and B came first, so he knew the setting when he played A. He saw 10 of the 83 replies to choices in A, on one way through.

**What I would do (PROPOSED):** go on with written conversations, and stop the local model. It could be repaired in part, by letting the person start the story, but made-up facts and voices that sound alike would stay. The open question for A is the cost: 191 lines for one person and one story.
