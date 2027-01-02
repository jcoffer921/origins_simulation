"""SPOILER. Every line of version A. Marked EXAMPLE. Jay judges them by playing and does not read them first.

A place in the talk is a list of choices: (what the player says or does, what Warren answers, where it goes, marks).
Marks: "told" the secret is out. "if told" / "unless told": when the choice is offered. Only the last choice of the first meeting
has (name, what he did about the supper): the name finds the line with which he comes back to it two weeks later.
"""
NAME = "Warren Tibbs, 57"
FIRST = ("A diner, a Thursday evening in late January. Sleet. You are new in town, and the only free stool is next to Warren Tibbs, 57, "
         "who plows the county roads.\n\nHe moves his gloves to make room. \"Sit, if you like. It's the one stool that doesn't wobble.\" "
         "Then he turns over the envelope beside his cup, so that the writing faces down.")
ONE = {
    "start": [
        ("\"Bad news?\"", "He turns the envelope back over. \"Supper at the Grange hall, a week from Saturday. They're giving me a plaque. So, yes.\"", "plaque"),
        ("\"Long day on the roads?\"", "\"Fourteen hours. I don't mind ice. Ice doesn't give you a plaque.\" He pushes the envelope an inch away. \"The Grange hall does. A week from Saturday.\"", "plaque"),
        ("[Say nothing. Drink your coffee.]", "You both watch the sleet for a while. \"Most people would've asked by now,\" he says, and turns the envelope over. \"Grange hall. There's a supper, and they want to give me a plaque.\"", "plaque")],
    "plaque": [
        ("\"A plaque for what?\"", "\"Boy went through the ice on Mill Creek, in December. Petey Beck, eight years old. He's fine. He's got a new sled.\" He says the part about the sled as if it were the main thing.", "boy"),
        ("\"You don't want it.\"", "\"I've got a wall with nothing on it, and I like it that way.\" Then, slower: \"It's for the Beck boy. He went through the ice on Mill Creek in December. He's fine.\"", "boy"),
        ("\"Do they at least feed you well?\"", "\"Ham. And Lorna Beck's pies. It was her boy that went through the ice on Mill Creek. He's fine,\" he adds quickly. \"You'd have heard it from somebody.\"", "boy")],
    "boy": [
        ("\"And you got him out.\"", "\"That's what it says on the plaque.\" He looks into his cup as if it said something else.", "says"),
        ("\"That must have been terrible to see.\"", "\"It was quiet. You'd expect noise.\" He rubs his hands together, though it's warm in here. \"I still hear how quiet it was. Around three in the morning, mostly.\"", "nights"),
        ("\"How is his mother doing?\"", "\"Lorna? She brings me a pie every Sunday. I've got six in the freezer. I can't eat them, and I can't tell her to stop.\"", "pies")],
    "says": [
        ("\"What would you have written on it?\"", "He thinks about that for longer than you expected. \"That there were two of us down there. Curtis Doyle, from the feed mill. He ought to be on it.\"", "curtis"),
        ("\"I once got thanked for something I hadn't done. I hated every minute.\"", "He turns all the way around on the stool and looks at you. \"What did you do about it?\"", "asked"),
        ("\"So why does it bother you?\"", "\"It doesn't bother me.\" He folds the envelope in half, and then in half again. \"You ask a lot, for somebody with a full cup.\"", "closed")],
    "nights": [
        ("\"Three in the morning is a bad time to be alone with something.\"", "\"There's the radio.\" He nearly smiles. \"Some nights I go out and salt Route 9. Nobody's on it. Best-salted road in the county.\"", "warm"),
        ("\"What do you hear, when it's that quiet?\"", "\"Curtis,\" he says. \"Curtis Doyle, shouting. He was down there too.\" He seems surprised to have said it.", "curtis"),
        ("\"But he's alive, because of you. Hold on to that.\"", "\"Everybody says that.\" He puts his cup down very carefully. \"Every single one of them.\"", "everybody")],
    "pies": [
        ("\"Why can't you eat them?\"", "\"Because they're for somebody who...\" He stops, and moves the salt shaker a little to the left. \"I don't care for cherry.\"", "stopped"),
        ("\"Six pies is a cry for help. Bring one in here.\"", "That gets a laugh out of him, a short one, like an engine that didn't expect to start. \"I might. You'd be doing me a favor.\"", "warm"),
        ("\"She wants to thank you. Let her.\"", "\"She does thank me. Every Sunday. And every Sunday I tell her it was nothing.\" He turns his cup around once. \"One of us is telling the truth.\"", "truth")],
    "curtis": [
        ("\"What did Curtis do?\"", "He looks at the door before he answers. \"He went in. I stood on the bank. I had the rope in my hand, and I stood there.\" He puts his money beside the cup. \"Now you know something the Grange hall doesn't.\"", ("what curtis did", "went"), "told"),
        ("\"Then ask him to come to the supper with you.\"", "\"Curtis.\" He tries the idea out. \"He'd sooner eat the plaque.\" But he puts the envelope in his shirt pocket, not in the trash. \"I could ask.\"", ("ask him", "asked Curtis")),
        ("\"Does he mind that he isn't on it?\"", "\"He asked not to be.\" It comes out fast. \"He had his reasons. Leave it there.\" He gets up. Later you find that he has paid for your coffee.", ("does he mind", "went"))],
    "asked": [
        ("\"Nothing. I still think about it.\"", "\"Nothing,\" he repeats. \"And you still think about it.\" He nods for a while, as if you'd told him the price of something. Then he pays for both coffees.", ("nothing", "went")),
        ("\"I told them, in the end. It was a bad hour, and then it was over.\"", "\"A bad hour.\" He weighs it. \"Just the one?\" He doesn't wait for the answer, but he's still turning it over when he puts his coat on.", ("a bad hour", "went")),
        ("\"I'd rather hear about you.\"", "\"I bet you would.\" But he isn't angry. He looks at his right hand. \"I had a rope with me, that day. That's all you get tonight.\"", ("about you", "stayed away"))],
    "closed": [
        ("\"You're right. Sorry. I'm new, and I ask too much.\"", "\"You're all right.\" He puts the envelope in his coat. \"Ask me about the roads some time. I'll talk until they throw us out.\"", ("sorry", "stayed away")),
        ("\"Come on. What is it really?\"", "\"It's a quarter to nine, is what it is.\" He puts his gloves on, one finger at a time. \"Good night.\"", ("pushed", "stayed away")),
        ("\"Which roads are bad tonight?\"", "He looks relieved. \"Route 9, past the grain elevator. Stay off it until six.\" At the door he turns around. \"I'll have it clear by six.\"", ("the roads", "went"))],
    "everybody": [
        ("\"And you don't like hearing it.\"", "\"I'd like it fine, if...\" He stops there, and finishes his coffee instead. \"It's been a long winter, is all.\"", ("hearing it", "went")),
        ("\"Sorry. I wasn't there. I shouldn't talk.\"", "\"No,\" he says. Then, less gruffly: \"But you're the only one who's noticed that.\"", ("wasn't there", "stayed away")),
        ("\"Which roads are bad tonight?\"", "He looks relieved. \"Route 9, past the grain elevator. Stay off it until six.\" At the door he turns around. \"I'll have it clear by six.\"", ("the roads", "went"))],
    "warm": [
        ("\"Are you going to go to that supper?\"", "\"If I don't, Lorna will bring the thing to my house. Then I've got a plaque and a pie.\" He thinks about it. \"Still might be worth it.\"", ("are you going", "stayed away")),
        ("\"I could come along, so you don't have to walk in there alone.\"", "He looks at you as if you'd offered him your truck. \"You don't even know me,\" he says. He doesn't say it as a no.", ("come along", "stayed away")),
        ("\"What would you rather do that Saturday?\"", "\"Fish through a hole in the ice, like a sensible person.\" Then his face changes. \"Not on the creek. I don't go down to the creek.\"", ("rather", "went"))],
    "stopped": [
        ("\"Somebody who what?\"", "\"Somebody who went in,\" he says to the salt shaker. Then he hears what he's said, and reaches for his gloves. \"Forget that. Long day.\"", ("somebody who", "went")),
        ("\"I like cherry. I'd take one off your hands.\"", "\"You could have all six.\" He looks at you properly for the first time. \"You know, you're the first person this year to ask me for something I've actually got.\"", ("cherry", "stayed away")),
        ("[Say nothing. Pass him the sugar.]", "He puts in two spoons and stirs for much too long. \"You're easy to sit next to,\" he says. It sounds like something he doesn't say often.", ("the sugar", "went"))],
    "truth": [
        ("\"Which one?\"", "\"Me.\" He lets that stand until you've understood it. \"It was nothing. I did nothing. I stood on the bank with a rope, and another man went in.\" He leaves a five under the saucer and goes out without his change.", ("which one", "stayed away"), "told"),
        ("\"Maybe it isn't nothing to her.\"", "\"No. It isn't.\" He shakes his head slowly. \"She hugs me. On the porch, where people can see.\"", ("not to her", "stayed away")),
        ("\"Tell her to forget the pies and just come in for coffee.\"", "\"Then she'd sit down. And then we'd talk.\" He looks truly alarmed, and then a little amused at himself.", ("coffee", "stayed away"))],
}
AGAIN = "Two weeks later, the same diner. Warren has put his gloves on the stool next to him. He takes them off it when he sees you. On the counter, face down, lies something flat, made of wood."
REMEMBERS = {
    "what curtis did": "\"You didn't tell anybody,\" he says. \"What I said about the rope. I listened for it all week, and nobody knew.\"",
    "ask him": "\"That was some idea you had,\" he says. \"About Curtis.\"",
    "does he mind": "\"You asked if Curtis minded,\" he says. \"I was short with you. I've been chewing on it since.\"",
    "nothing": "\"You did nothing, and you still think about it,\" he says. \"I had that in my head all evening. Word for word.\"",
    "a bad hour": "\"A bad hour, you said.\" He shows you how small with two fingers. \"I got this close.\"",
    "about you": "\"You wanted to hear about me,\" he says. \"I gave you a rope and went home. That wasn't much of a story.\"",
    "sorry": "\"You didn't ask too much, the other night,\" he says. \"I went home and thought of four answers.\"",
    "pushed": "\"I walked out on you,\" he says. \"You asked what it was really. It was a fair question. I didn't like it.\"",
    "the roads": "\"Six o'clock,\" he says. \"Route 9 was clear by ten to. I wondered if you'd seen it.\"",
    "hearing it": "\"You saw that I don't like hearing it,\" he says. \"I heard it forty times that Saturday. I counted, so I'd have something to do.\"",
    "wasn't there": "\"You said you weren't there, so you shouldn't talk,\" he says. \"I was there. And I haven't talked either.\"",
    "are you going": "\"You asked if I was going,\" he says. \"I told you exactly what would happen, and then it happened.\"",
    "come along": "\"You said you'd come along,\" he says. \"I nearly looked for you that afternoon. But you'd have come, and then I'd have had to go in.\"",
    "rather": "\"You asked what I'd rather do,\" he says. \"I thought about that hole in the ice right through the speeches.\"",
    "somebody who": "\"I said something last time, and told you to forget it,\" he says. \"You didn't forget it. I can tell. That's all right.\"",
    "cherry": "He reaches under the counter and puts a pie in front of you. Cherry, still frozen. \"You said you'd take one.\"",
    "the sugar": "He slides the sugar over to you before you've sat down. \"Your turn,\" he says.",
    "which one": "\"I left you sitting there with that,\" he says. \"What I told you. That was no way to do it.\"",
    "not to her": "\"You said it isn't nothing to her,\" he says. \"I'd been so busy with what it was to me.\"",
    "coffee": "\"I asked her in for coffee, like you said,\" he says. \"Lorna. I made it so strong that neither of us could talk.\""}
SUPPER = {
    "went": ("\"Anyway. I went to that supper. The ham was dry. They clapped for a long time.\"", "went"),
    "stayed away": ("\"Anyway. I didn't go to that supper. I plowed a road that didn't need it. So on Sunday Lorna brought this to the house, with Petey and a pie.\"", "stayed"),
    "asked Curtis": ("\"He said no. Then he came to the supper anyway, and stood at the back, by the coats.\"", "came")}
FACE_DOWN = ("\"Why is it lying face down?\"", "\"Because there's writing on the other side.\" He turns it over with one finger. FOR COURAGE, it says. \"Two words. They could've saved themselves one.\"", "courage")
TWO = {
    "went": [
        ("\"What was it like, when they clapped?\"", "\"Loud. Curtis Doyle was there, from the feed mill. He clapped longer than anybody. He looked right at me, and he clapped.\"", "clapped"),
        ("\"Did you say anything up there?\"", "\"I said thank you for the ham.\" He touches his coat. \"I had something else written down. It's still in here.\"", "paper"),
        FACE_DOWN],
    "stayed": [
        ("\"What did you say to her?\"", "\"Thank you. What else? It was Petey who talked. He asked if I was scared, that day. Everybody in town's been at me, and he's the first one to ask that.\"", "scared"),
        ("\"Did the road at least look good?\"", "\"Like a ballroom.\" The joke doesn't hold. \"Curtis Doyle drove by, from the feed mill. He knew where I was meant to be. He slowed down, looked at me, and drove on.\"", "clapped"),
        FACE_DOWN],
    "came": [
        ("\"What did he do, back there?\"", "\"When they clapped, he clapped too. Longer than anybody. He looked right at me, and he clapped.\"", "clapped"),
        ("\"It can't have been easy to ask him.\"", "\"It took me a week. And he said, 'You keep it, Warren, I don't want it.' As if it were a coat.\"", "clapped"),
        FACE_DOWN],
    "clapped": [
        ("\"What is it between you and Curtis?\"", "He talks to the napkin holder. \"He went in after the boy. I had the rope. I stood on the bank with the rope in my hand, and I couldn't make my arm throw it. Curtis got him out.\"", "heard", "told", "unless told"),
        ("\"I think he was telling you something.\"", "\"He was telling me to keep my mouth shut. He'd called in sick at the mill that day, and he needs the job.\" He breathes out. \"Curtis went in and got the boy. I stood there with a rope.\"", "heard", "told", "unless told"),
        ("\"Maybe he doesn't hold anything against you.\"", "\"Then he's the only one of us two.\" He waits until the cook has gone to the back. \"He went in the water, and they gave me the wood. I had a rope, and I never threw it.\"", "heard", "told", "unless told"),
        ("\"He's the one who went in, and he keeps quiet too?\"", "\"He'd called in sick at the mill that day. If they read out his name, he's fired. So he asked me not to say.\" He looks at his hands. \"And I was glad he asked. That's the part I left out.\"", "heard", "if told"),
        ("\"Is he angry with you?\"", "\"I wish he were. I met him at the gas station, and he asked how I was sleeping.\" He shakes his head. \"He was up to his neck in that creek, and he asks how I'm sleeping.\"", "heard", "if told")],
    "courage": [
        ("\"You don't think you earned it.\"", "\"I know I didn't.\" He puts his thumb over the second word. \"I had a rope, and I stood on the bank. Curtis Doyle went in and got him. I watched him do it.\"", "heard", "told", "unless told"),
        ("\"What should it say?\"", "\"Curtis Doyle. He's the one who went in. I was on the bank with a rope, and I never threw it.\" He says it quite evenly, like a road report.", "heard", "told", "unless told"),
        ("\"Most people never get one of those.\"", "\"Most people would've thrown the rope.\" It's out before he can stop it. He sits very still. \"I had one. I didn't throw it. Curtis Doyle went in after the boy, not me.\"", "heard", "told", "unless told"),
        ("\"Which of the two words is the one too many?\"", "\"The 'for' is all right,\" he says, and nearly laughs. \"It's the other one I can't have in the house. Not with what I told you.\"", "heard", "if told"),
        ("\"Telling me can't have been easy. That counts for something.\"", "\"You were a stranger on a stool. That's as easy as it gets.\" He thinks about it. \"You came back, though. I hadn't planned on that.\"", "heard", "if told")],
    "paper": [
        ("\"Can I read it?\"", "He hands it over, folded very small. It says: Curtis Doyle went in and got the boy. I had a rope and did not throw it. Thank you for the ham.", "heard", "told", "unless told"),
        ("\"What stopped you?\"", "\"Petey. Front row, in a tie.\" He shakes his head. \"You tell a boy in a tie that you had the rope, and stood there, and it was Curtis Doyle who went in for him.\"", "heard", "told", "unless told"),
        ("\"Is it what you told me?\"", "\"The same. Shorter.\" He pats the coat. \"But Petey sat in the front row, in a tie. I couldn't do it to the tie.\"", "heard", "if told"),
        ("\"You've still got the paper. It isn't too late.\"", "\"That's the trouble with paper.\" He takes it out, lays it on the wood, and smooths it flat with his thumb. He doesn't put it back.", "heard", "if told")],
    "scared": [
        ("\"What did you tell him?\"", "\"Yes. So scared I couldn't move. He thought I was joking.\" He waits a moment. \"I had the rope, and I couldn't move. It was Curtis Doyle who went in and got him.\"", "heard", "told", "unless told"),
        ("\"Were you?\"", "\"So badly I couldn't lift my arm. This one. It had a rope in it.\" He looks at the arm as if it were somebody else's. \"Curtis Doyle had to go in for him, because I couldn't lift my arm.\"", "heard", "told", "unless told"),
        ("\"Maybe Petey is the one to tell.\"", "\"He's eight.\" He thinks about it. \"He'd probably just want to know how long the rope was.\" It seems to do him good, that thought.", "heard", "if told"),
        ("\"You told me you were.\"", "\"I told him too. He said, 'Me too,' and asked if he could have some pie.\" He shakes his head. \"Eight years old. It took him one minute.\"", "heard", "if told")],
    "heard": [
        ("\"You froze. That happens to people. It doesn't mean that you didn't care.\"", "He's quiet for so long that the cook looks over. \"Nobody's told me that,\" he says. \"But then, I never gave anybody the chance.\"", "froze"),
        ("\"Lorna should hear it from you, before she hears it from somebody else.\"", "\"She'll stop bringing pies.\" He thinks. \"She'll stop looking at me that way, too. I don't know if that's the bad part or the good part.\"", "lorna"),
        ("\"Why tell me?\"", "\"You didn't know me before. So there's nothing to take back.\" He shrugs. \"And you sit there like somebody who's got time.\"", "why"),
        ("\"So you've let them thank you for it.\"", "\"Yes.\" He doesn't defend himself. \"Every day since December. You're the first one to say it out loud. Except for me, in the truck.\"", "let them")],
    "froze": [
        ("\"What do you want to do about it?\"", "\"Give this to the man it belongs to.\" He taps the wood. \"He won't take it. So it lives with me, like a dog nobody asked for.\"", "last"),
        ("\"You were still there when Curtis came up with him.\"", "\"I pulled,\" he says slowly. \"When he had the boy. Then I pulled them both in.\" He sounds like somebody who's found something in an old coat. \"I did do that.\"", "last"),
        ("[Order two pieces of pie.]", "\"Not cherry,\" he tells the cook. His voice is rough. He eats the whole piece, and then the crust you've left.", "last")],
    "lorna": [
        ("\"Maybe she'd sooner have the truth than a hero.\"", "\"That's a nice thing to say about somebody you've never met.\" He sighs. \"It's what she'd say, too. That's the worst of it.\"", "last"),
        ("\"It doesn't have to be tonight.\"", "His shoulders come down an inch. \"No,\" he says. \"She comes on Sundays.\" You can see him counting the days.", "last"),
        ("\"Would that make trouble for Curtis?\"", "\"It could cost him his job. He was supposed to be home sick that day.\" He nods at you, as if you'd passed something. \"So it isn't only mine to tell.\"", "last")],
    "why": [
        ("\"I do have time.\"", "\"Well,\" he says. He pushes the sugar over to you, then the milk, then the napkins. It seems to be how he says thank you.", "last"),
        ("\"Who else knows?\"", "\"Curtis. That's all. Two grown men who cross the street so they won't have to say good morning.\"", "last"),
        ("\"I won't tell anybody.\"", "\"I didn't ask you to keep it.\" Then, after a moment: \"I was wondering how to. So thanks.\"", "last")],
    "let them": [
        ("\"That came out harder than I meant it.\"", "\"It came out right.\" He holds up a hand. \"I've had two months of soft. Leave it the way it was.\"", "last"),
        ("\"So what now?\"", "\"Now I stop.\" He listens to how it sounds. \"I just don't know where you start, with stopping. Curtis or Lorna.\"", "last"),
        ("\"Would Curtis put it that way?\"", "\"Curtis would say, 'Forget it, Warren.' He's kinder than I am.\" He turns his cup. \"That's what makes it hard to look at him.\"", "last")],
    "last": [
        ("\"Talk to Curtis first. Then the two of you decide.\"", "\"The two of us.\" He wraps the wood in his scarf. \"His shift's over at nine. I know that, because I keep driving past.\" Through the window you see the green truck turn left, toward the mill.", None),
        ("\"Tell Lorna on Sunday. I'll be here on Thursday, however it goes.\"", "\"However it goes,\" he says. He puts his coat on, takes it off again, and orders another coffee. \"Give me a minute. I'm practicing.\"", None),
        ("\"Maybe it's enough for now that one person knows.\"", "He turns the wood face up and looks at it for a while. \"For now,\" he says. When he leaves, he carries it under his arm, with the writing on the outside.", None),
        ("[Say nothing. Stay until he's finished his coffee.]", "It takes him two more cups. At the door he holds it open for you, and the cold comes in. \"Thursday,\" he says. \"Same stool.\"", None)],
}
