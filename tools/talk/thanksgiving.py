"""SPOILER. Every line of the second written story. Marked EXAMPLE. Jay judges it by playing and does not read it first.

A place is a list of choices: (what the player says or does, the answer, where it goes, marks...).
Marks: "+x" remembers x; "+group:x" remembers x instead of any other of that group; "?x" and "!x": offered only if x is, or is not,
remembered; "hard" is for counting only, and no player sees it: a choice that pushes, lies, bargains, pries, walks away or tells.
A place that ends a meeting is None; "end:KEY" ends the story. What is true: THANKSGIVING-SPOILER.md.
"""
FIRST = ("A diner, the first Tuesday of December, a little after two. You are new in town. By the window an old woman has spread out half a household: "
         "a gravy boat, a clock, a man's watch, a tin of buttons. Next to her stand a cardboard box and a roll of masking tape.\n\n"
         "\"Hattie, that's three tables,\" says the cook, going past. \"It's one table,\" she says. \"It's just busy.\"\n\n"
         "\"You there,\" she says, and holds out a marker. \"Can you write so that a person can read it? Mine looks like a hen walked over it.\"")
ONE = {
    "start": [
        ("\"Sure. What should I write?\"", "\"Nora.\" She pushes the gravy boat at you. \"That's my daughter. She hates it. That's why she's getting it.\" You write NORA on the tape, and she holds it up to the light. \"Look at that. Like a bank.\"", "tags"),
        ("\"What's all this for?\"", "\"For people. I've been dusting these things on their behalf for fifty years. Now they can dust them.\" She's still holding out the marker. \"Put NORA on the gravy boat. That's my daughter.\" So you do.", "tags"),
        ("\"I only came in for coffee.\"", "\"And I came in for the heating. You can do both sitting down.\" She puts the marker where your cup should go. \"NORA, on the gravy boat. That's my daughter. Capital letters.\" It seems to be easier to write it than not to.", "tags", "hard")],
    "tags": [
        ("\"Are you moving somewhere?\"", "\"In a manner of speaking. Somewhere with less to dust.\" She bites off a piece of tape. \"The clock is for Cal, my grandson. He's twenty-two, and he hasn't been on time since he was born. He was late for that, too.\"", "why"),
        ("\"Most people leave that to a will.\"", "\"Then they'd all be polite at the lawyer's and fight in the car.\" She smooths the tape on the clock. \"I want to see the fight.\"", "why", "hard"),
        ("\"That's a nice watch. What would you take for it?\"", "She puts her hand flat over the watch. \"That was my husband's. Arne wore it for forty-four years, and it never once told him the right time.\" She doesn't lift the hand. \"You can look. You can't buy.\"", "why", "hard")],
    "why": [
        ("\"What does your family say to this?\"", "\"They haven't seen the box. But I told them at Thanksgiving. I said, 'This is my last one.' The whole table heard it. My grandson said, 'You say that every year, Grandma.' And Nora asked who wanted more peas.\"", "last"),
        ("\"Is there anything you'd like to get back?\"", "\"Ha!\" She slaps the table so that the buttons jump. \"A casserole dish. Blue, with a lid. Edna Moll borrowed it in 1998, and she's been bringing it to church suppers ever since, with her potatoes in it. I'd have liked it at my last Thanksgiving.\" She picks up the tape. \"That's what I called it, at the table. My last one. And Nora asked who wanted more peas.\"", "last", "+dish"),
        ("\"Are you giving it all away because you're sick?\"", "\"I'm giving it away because I'm seventy-eight and I have two closets.\" Her voice has gone flat. \"I told them at Thanksgiving that it was my last one. Now you know as much as they do. And all my daughter Nora said was, 'Who wants more peas?'\"", "last", "hard")],
    "last": [
        ("\"What did you mean by it?\"", "She looks at the cook, and at the door, and then at you, the way you look at a chair before you sit down on it. \"Can you keep something to yourself?\"", "ask"),
        ("\"Maybe they heard you, and it scared them.\"", "\"Scared.\" She turns that over. \"Nora counts things when she's scared. And now that you say it, she counted the forks. Twice.\" She leans forward. \"Can you keep something to yourself?\"", "ask"),
        ("\"You can't say a thing like that and wait for them to guess.\"", "\"I can. I did. I stood at the sink for an hour afterward, in case one of them came in and asked.\" She sniffs. \"You're the first person who's complained about it. Can you keep something to yourself?\"", "ask", "hard"),
        ("\"Sounds like you wanted them to feel bad.\"", "\"Partly,\" she says at once. \"I'm no saint. It was a very good turkey, and nobody had said so.\" Then she begins to put things back into the box, one by one. \"But only partly.\"", "shut", "hard")],
    "shut": [
        ("\"Sorry. That was a cheap thing to say.\"", "\"It was. It was nearly right, too, which is worse.\" She stops packing. \"Well, you've got a mouth on you. Can you also keep it closed about something?\"", "ask"),
        ("\"So what's the other part?\"", "\"The other part is mine.\" She holds out the next piece of tape. \"I asked for your handwriting. I didn't ask for the rest of you.\"", "after nothing", "hard", "+pushed"),
        ("[Leave some money for your coffee and go.]", "Behind you, you hear the marker squeak. \"Take your cup to the counter!\" she calls. \"Somebody raised you, didn't they?\"", None, "hard", "+last:left", "+walked out")],
    "ask": [
        ("\"Yes. I promise.\"", "\"I'm ill, and I won't see another one.\" She says it to the gravy boat. \"The doctor was very clear, and I've said no to everything else they had on the shelf. Nora isn't to know. Not before Christmas.\" She looks up. \"You promised.\"", "after truth", "+truth", "+word:promised"),
        ("\"That depends on what it is.\"", "\"Good. I don't trust people who promise quickly.\" She puts the cap on the marker. \"I'm ill, and I won't see another Thanksgiving. Nora isn't to know before Christmas. There. Now it depends on you.\"", "after truth", "+truth", "+word:depends"),
        ("\"No. If it's about your family, tell them, not me.\"", "She nods slowly. \"Then you won't hear it either.\" It doesn't sound unfriendly. \"You're honest. That's a terrible thing in a stranger.\"", "after nothing", "+refused"),
        ("\"What's it worth to you?\"", "She laughs out loud, and the cook looks over. Then she sees your face, and stops. \"A slice of pie,\" she says. \"That's what it was worth.\" She orders you one. She doesn't tell you anything.", "after nothing", "hard", "+pie")],
    "after truth": [
        ("\"Why don't you want Nora to know?\"", "\"When my husband was ill, she gave up a good job and moved back in. For a whole year nobody in my house raised their voice. Nobody let me carry a plate. I want one Christmas with shouting.\" She tapes the box shut. \"And somebody on the coast wants her again. She thinks I don't know.\"", None, "+last:why"),
        ("\"Are you afraid?\"", "\"Of that? No.\" She thinks about it honestly. \"Of Edna Moll getting up to speak at my funeral, yes. She borrowed a casserole dish from me in 1998. She'll bring it. With potatoes.\"", None, "+last:afraid", "!dish"),
        ("\"Are you afraid?\"", "\"Of that? No.\" She thinks about it honestly. \"Of Edna Moll getting up to speak at my funeral, yes. With my dish in her hands. You know that she'd bring the potatoes.\"", None, "+last:afraid", "?dish"),
        ("\"That isn't fair to her.\"", "\"Of course it isn't. I've been fair for seventy-eight years, and look where it got me. I'm putting labels on a gravy boat.\" But she doesn't look at you when you get up.", None, "hard", "+last:unfair"),
        ("\"I won't tell her. But if she asks me, I won't lie, either.\"", "\"That's a very narrow bridge you're building.\" She looks at it from both ends. \"All right. I'll walk on it. Mind the middle.\"", None, "+last:the bridge", "+word:bridge")],
    "after nothing": [
        ("\"Let's finish the labels, then.\"", "\"CAL, for my grandson's clock,\" she says. You write it, and NORA, and NORA again. She watches your hand. \"You make a good N,\" she says. For some reason that sounds like the nicest thing she's said all day.", None, "+last:the labels"),
        ("\"Your daughter should know that you're giving things away.\"", "\"My daughter should know a lot of things. How to make gravy, for one.\" She tapes the box shut. \"You leave Nora to me.\"", None, "hard", "+last:leave Nora"),
        ("[Write your phone number on the box.]", "She reads it at arm's length. \"Is that a seven?\" It is. \"Hm,\" she says. She doesn't cross it out.", None, "+last:the number"),
        ("\"Fine. Then keep it to yourself.\"", "\"I will,\" she says. \"I've had practice.\"", None, "hard", "+last:practice")],
}
NORA = ("A week later, in the evening. A woman of about fifty stops at your table, with her coat on. She's holding a gravy boat with a strip of masking tape on it. NORA, it says, in your handwriting.\n\n"
        "\"That's me,\" she says. \"This was on my porch. The cook says you sat with my mother last Tuesday. What is she doing?\"")
TWO = {
    "start": [
        ("\"Giving things away. She asked me to write the labels.\"", "\"I can see that she's giving them away. I'd like to know why.\" She sits down without taking off her coat. With one finger she counts the sugar packets. Then she notices that you've noticed.", "worry"),
        ("\"You should ask her that.\"", "\"I did. She said she needed the closet.\" She sits down. \"She's been in that house for fifty-one years, and she's never thrown out so much as a jar. She doesn't need a closet. She needs a barn.\"", "worry"),
        ("\"Nothing much. She's just cleaning up.\"", "\"Cleaning up,\" she repeats. \"My mother has a box marked 'string, too short.'\" But she sits down as if she'd like to believe you.", "worry", "hard"),
        ("\"I don't talk about other people's business.\"", "\"You wrote on it,\" says Nora. \"That makes it a little bit your business.\" She sits down. Nobody asked her to.", "worry", "hard")],
    "worry": [
        ("\"Are you worried about her?\"", "\"Always. It's like a radio in the next room.\" She turns the gravy boat so that the handle points at you. \"But I've been offered work on the coast, nine hundred miles from here, and I have to answer by Friday. And now there's this on my porch. So I'm asking you. Is something wrong with her?\"", "asked"),
        ("\"She told me what she said at Thanksgiving.\"", "Nora is quiet. \"I heard it,\" she says. \"I heard every word, and I asked who wanted more peas.\" She rubs her eyes. \"I have until Friday to say yes to a job on the coast, nine hundred miles from here. So tell me what I heard. Is something wrong with her?\"", "asked", "+peas"),
        ("\"Maybe she'd just like a visit now and then.\"", "\"I'm there every Sunday, and most Wednesdays.\" It comes out sharp. \"I've been offered work on the coast, nine hundred miles away. I have to answer by Friday. So don't tell me about visits. Tell me if something is wrong with her.\"", "asked", "hard")],
    "asked": [
        ("\"Yes. She's ill. She asked me not to tell you.\"", "Nora puts the gravy boat down in the exact middle of the table. \"How long,\" she says, and then, quickly, \"No. Don't. That's hers.\" She doesn't count anything. She just sits there.", "knows", "?truth", "hard", "+nora:knows"),
        ("\"I promised her something. I can't say more than that.\"", "\"So there is something.\" She looks at you for a while. \"You know that you've just told me half of it.\" You do know it.", "guesses", "?word:promised", "+nora:warned"),
        ("\"There's something. She wants to be the one who decides when.\"", "\"When,\" says Nora. \"Not if.\" She looks at you for a while. \"That's half of it, you know.\" You do know it.", "guesses", "?truth", "!word:promised", "+nora:warned"),
        ("\"No. She's fine.\"", "You can see the relief come into her face, a little at a time. \"Fine,\" she says. \"God. All right. Fine.\" She laughs. \"I'd already packed a suitcase for her, in my head.\"", "relieved", "hard", "+nora:lied"),
        ("\"Ask her. And don't let her talk about the gravy.\"", "\"She'll say she's seventy-eight.\" She thinks. \"And then I'll ask again.\" It comes out like a question.", "guesses", "+nora:sent"),
        ("\"I don't know. There was something she wasn't telling me.\"", "\"She doesn't tell people things. She gives them gravy boats.\" Nora turns it over, as if there might be something written on the bottom. \"So you felt it, too.\"", "guesses", "!truth", "!walked out", "+nora:warned"),
        ("\"She wanted to tell me something, I think. I didn't stay to hear it.\"", "\"No,\" says Nora. \"Well. I asked about peas.\" It isn't forgiveness, but it's company.", "guesses", "?walked out", "+nora:warned"),
        ("\"I think she's saying goodbye.\"", "\"Goodbye,\" says Nora. Her mouth isn't quite steady. \"She gave Cal the clock. So he'd have no more excuses, she said.\" She looks at the tape with her name on it. \"You don't give away a clock.\"", "guesses", "!truth", "hard", "+nora:warned")],
    "knows": [
        ("\"Let her tell you herself. Act as if you don't know.\"", "\"I'm a terrible actress. I was a tree once, at school, and people asked me if I was all right.\" But she nods. She practices a smile in the window, and you both look away.", None, "+event:pretend"),
        ("\"Go to her. Tonight.\"", "\"Tonight,\" she says. She's already standing. She's at the door before she comes back for the gravy boat.", None, "+event:shouting"),
        ("\"Take the job anyway.\"", "\"You don't get to say that.\" She isn't loud. \"She'd say it. Word for word.\" She picks up the gravy boat. \"That's why I'm going over there right now.\"", None, "hard", "+event:shouting"),
        ("\"You didn't hear it from me.\"", "\"But I did,\" says Nora. \"And she'll know. How many people do you think she's told?\" She picks up the gravy boat and goes, and she doesn't say good night.", None, "hard", "+event:shouting")],
    "guesses": [
        ("\"Say no to the job. At least until you know.\"", "\"I said no to one before, when my father was ill.\" She buttons her coat, and then unbuttons it. \"I never regretted it. I never told my mother that, either. I think she thinks I did.\"", None, "+event:no coast"),
        ("\"Take the job. It's what she'd want.\"", "\"Did she say that?\" She watches your face. \"Or is that you?\" She doesn't wait for the answer. \"It doesn't matter. It is what she'd want. That's what worries me.\"", None, "hard", "+event:coast", "+said go"),
        ("\"What would you do if you knew?\"", "\"Stay,\" says Nora, before you've finished. Then she hears it. \"And that's why nobody's telling me.\" She stands up. \"I'll ask her. I'll ask her in the kitchen. She can't walk out of her own kitchen.\"", None, "+event:the question"),
        ("\"That's between the two of you.\"", "\"There were three of us in it a minute ago,\" says Nora. She takes the gravy boat under her arm like a hat, and goes.", None, "hard", "+event:no Sunday")],
    "relieved": [
        ("[Let her be glad.]", "She orders pie for both of you, and tells you about the coast: the work, and a room with a window on the water. She eats like somebody who's been let off something.", None, "+event:coast"),
        ("\"Wait. That wasn't true. She's ill.\"", "The gladness goes out of her slowly. \"Say it again,\" says Nora. You say it again. \"Why would you tell me she was fine?\" But she's already looking for her keys.", None, "?truth", "+nora:knows", "+event:shouting", "+took it back"),
        ("\"I don't really know that. I wanted to say something nice.\"", "\"Don't,\" says Nora. \"I've been saying nice things to myself since Thanksgiving.\" She stands up. \"I'll ask her. In the kitchen. She can't walk out of her own kitchen.\"", None, "!truth", "+nora:warned", "+event:the question"),
        ("\"So you'll take the job?\"", "\"I think I will.\" She sounds surprised. \"I'll call them tomorrow, before I start counting things again.\" At the door she turns around. \"Thank you. You don't know what you've done for me.\"", None, "hard", "+event:coast")],
}
AGAIN = ("Two weeks later, the Tuesday before Christmas. She's at the same table by the window. The cardboard box is empty. In front of her stands a blue casserole dish with a lid.")
DISH = ("\"Edna Moll borrowed this from me in 1998,\" she says. \"On Saturday I walked into her kitchen and took it. It still had potatoes in it.\"")
# How she comes back to the first talk. Not when she knows that the player told Nora: then that comes first.
REMEMBERS = {
    "why": "She looks pleased for a moment longer. \"You asked me why,\" she says. \"Nobody asks me why. They ask me if I'm warm enough.\"",
    "afraid": "\"You asked me if I was afraid,\" she says. \"I've thought about it. Not of Edna Moll, either. Not anymore.\"",
    "unfair": "\"Not fair, you said.\" She points at you with a spoon. \"I've had that in my ear for three weeks. It's worse than a hymn.\"",
    "the bridge": "\"Well?\" she says. \"Are you still on that bridge of yours? You wouldn't tell, and you wouldn't lie.\"",
    "the other part": "\"You wanted the other part,\" she says, \"and I bit you. I'm told I do that.\"",
    "left": "\"You left me sitting there with a box full of labels,\" she says. \"I had to do my grandson's myself. Cal thinks it says COW.\"",
    "the pie": "\"Here's the one with the prices,\" she says. \"Did you enjoy your pie?\"",
    "the labels": "\"I kept one of your labels,\" she says. \"One with a good N. It's on the refrigerator. It doesn't mean anything there, it just looks nice.\"",
    "leave Nora": "\"I told you to leave Nora to me,\" she says. \"I've been wondering if that was good advice.\"",
    "the number": "\"I nearly called you,\" she says. \"Twice. The second time it was about a seven that I couldn't read.\"",
    "practice": "\"You told me to keep it to myself,\" she says. \"Nobody's ever had to tell me that.\""}
BROKEN = {
    "promised": "She doesn't ask you to sit. \"You promised,\" she says. \"I asked you, and you said, 'I promise.' I can still hear it. You didn't even stop to think.\"",
    "depends": "She doesn't ask you to sit. \"It depends, you said.\" She moves the salt out of the way, as if she needed to see you better. \"Well. Now I know what it depended on.\"",
    "bridge": "She doesn't ask you to sit. \"You wouldn't tell, and you wouldn't lie,\" she says. \"I said, mind the middle. And you went straight through it.\""}
EVENT = {
    "shouting": ("\"Nora came that same night, with the gravy boat. We shouted until ten. Then she made toast.\"", "broken"),
    "pretend": ("\"Now, Nora,\" she says. \"She's been very nice to me. Too nice. She took my arm on the stairs. She said the gravy was good.\" Her eyes narrow. \"What did you tell my daughter?\"", "suspects"),
    "the question": ("\"Nora asked me,\" she says. \"Straight out, in the kitchen, with the water running. 'Mother, is something wrong with you?' I told her I'm seventy-eight. I said that's what's wrong with me.\"", "the kitchen"),
    "no coast": ("\"Nora had an offer on the coast,\" she says. \"She thought I didn't know, but the mailman can't keep a thing to himself. And she's turned it down. I asked her why, and she said, 'I just had a feeling.'\"", "turned down"),
    "coast": ("\"Nora's going to the coast,\" she says. \"She told me on Sunday. She leaves on the fourth of January. I said it was about time.\"", "leaving"),
    "no Sunday": ("\"Nora didn't come on Sunday,\" she says. \"She has a headache, she says. Nora doesn't get headaches. She gives them.\"", "stayed away")}
_BOTH = [  # the last choice when the player knows what it is, and Nora doesn't
    ("\"Tell her. I'll sit with you while you do it.\"", "\"You'd sit there. In my kitchen. With Nora crying and me telling her to stand up straight.\" She thinks about it longer than you'd have expected. \"Come at six,\" she says. \"Bring nothing. I've got the dish.\"", "end:told"),
    ("\"If you can't say it, write it down.\"", "She doesn't answer. She takes an order slip from the cook's pad and writes for a long time, with her arm around it, like a child at school. Then she folds it. \"You put the name on,\" she says. \"I want her to be able to read that much. And not before the twenty-sixth.\"", "end:letter"),
    ("\"I won't say anything to anybody. That's all I can do.\"", "\"It's a good deal,\" says Hattie. She puts her hand on yours for a moment. It weighs nothing. \"Now go home. I've got a gravy to ruin.\"", "end:kept"),
    ("\"If you don't tell her, I will.\"", "\"Is that so.\" She looks at you for as long as it takes the cook to fill three cups. \"Then I'd better get there first,\" she says. She puts on her coat by herself, and she won't let you hold the door.", "end:cold", "hard")]
THREE = {
    # Nora knows it from the player, and they have shouted
    "broken": [
        ("\"I'm sorry.\"", "\"You're sorry that it hurt. You're not sorry that you did it.\" She studies you. \"No. I don't suppose I'd be, either.\"", "the toast"),
        ("\"She had to decide by Friday. She had a right to know.\"", "\"She had a right,\" Hattie agrees. \"And I had one Christmas. You can't have looked at both of those for very long.\"", "the toast", "hard"),
        ("\"You told a stranger, and not your own daughter.\"", "It's quiet enough to hear the cook's radio. \"Yes, I did,\" she says in the end. \"You were easier. You weren't going to cry in my kitchen.\"", "the toast", "hard"),
        ("\"I never said a word to her.\"", "\"She told me who it was before she had her coat off.\" Hattie puts the lid on the blue dish. \"I could have gotten over the other thing,\" she says.", "end:shut", "hard")],
    "the toast": [
        ("\"What about the job on the coast?\"", "\"She asked them if they'd wait until summer, and they said yes.\" She shakes her head. \"It turns out that you can ask. Seventy-eight years, and it never occurred to me.\"", "forgiven"),
        ("\"Did any good come of it?\"", "\"She burned the toast, and I told her so, and she told me to make it myself.\" It takes her a moment. \"I'd been so sure that she'd start to whisper. She didn't whisper once.\"", "forgiven"),
        ("\"Well, now it's out. You'll get over it.\"", "\"I won't, you know,\" says Hattie. \"There isn't the time.\" She lets you sit there with that for a while. Then she pushes the sugar over to you, because you look as if you need it.", "forgiven", "hard")],
    "forgiven": [
        ("\"Is there anything I can do?\"", "\"Tomorrow. The tree has to come down from the attic. Nora will want to do it, and she'll count the steps out loud.\" She points a finger at you. \"You'll carry. You won't talk.\"", "end:found"),
        ("\"I'd do it again.\"", "\"I know you would. That's why I won't tell you anything else.\" But she pushes half of her pie across the table.", "end:found", "hard"),
        ("\"I wouldn't do it again.\"", "\"Then you've learned the wrong thing from it. Or the right one.\" She shrugs. \"I'm seventy-eight, and I couldn't tell you which.\"", "end:found")],
    # Nora knows it from the player, and pretends
    "suspects": [
        ("\"The truth. I told her that you're ill.\"", "She shuts her eyes. \"So that's why the gravy was good,\" she says. After a while she opens them again. \"Two weeks she's been carrying that around, and smiling at me.\"", "the tree"),
        ("\"Nothing.\"", "\"Nothing,\" says Hattie. \"Then my daughter has turned into a nicer person all by herself, at fifty-one.\" She begins to talk about the weather. She's never talked to you about the weather.", "the weather", "hard"),
        ("\"Ask her why she's being so nice.\"", "\"'Why are you being kind to me?' That's a terrible thing to have to ask your child.\" Then she hears the rest of it. \"She knows,\" says Hattie. \"Doesn't she?\" You don't have to answer.", "the tree")],
    "the weather": [
        ("\"All right. I told her.\"", "\"There it is,\" she says. \"That took you longer than it took me.\" She shuts her eyes for a moment. \"Two weeks she's been carrying that around, and smiling at me.\"", "the tree"),
        ("\"Would it be so bad, if she's just being kind?\"", "\"She was kind to her father, too. That's how he knew.\" Hattie looks out at the street for a while. \"So she knows,\" she says. She doesn't ask you again who told her.", "the tree"),
        ("\"It's Christmas. Maybe she's in a good mood.\"", "\"I asked you twice,\" says Hattie. \"Once out loud.\" She puts the lid on the blue dish. \"I haven't got the time for a third.\"", "end:shut", "hard")],
    "the tree": [
        ("\"She wanted you to be the one to say it.\"", "\"So we've been sitting across from each other, each waiting for the other one to be brave.\" She snorts. \"Over pot roast.\"", "both know"),
        ("\"She's a terrible actress.\"", "\"She was a tree once, at school.\" It gets away from her, a laugh with something else in it. \"People asked her if she was all right.\"", "both know"),
        ("\"You two can have your secrets. I'm done with them.\"", "\"I asked you to keep one thing,\" says Hattie. \"One. I've kept the string that was too short for longer than that.\" But she nods. \"No. You're right. It was never your job.\"", "both know", "hard")],
    "both know": [
        ("\"Tell her tonight that you know.\"", "\"Tonight is pot roast again.\" She stands up, and sits down, and stands up. \"If I say it before the potatoes, we'll at least have something to look at.\"", "end:told"),
        ("\"Leave it. You both know. Maybe that's enough.\"", "\"Let her go on about the gravy, you mean.\" She runs a finger around the lid of the blue dish. \"It is nice,\" she admits, \"to hear it once.\"", "end:unsaid"),
        ("\"If you don't say it to her, I will.\"", "\"You've said quite enough to my daughter.\" She says it almost gently. She puts on her coat by herself. \"I'll do it. And then you and I are finished talking about it.\"", "end:cold", "hard")],
    # Nora has asked, and Hattie hasn't answered
    "the kitchen": [
        ("\"And she left it at that?\"", "\"She turned the water off. Then she turned it on again.\" Hattie looks at her hands. \"She's my daughter.\"", "choose"),
        ("\"So you lied to her.\"", "\"I told her my age.\" She holds out for a moment. \"All right. I lied to her. You needn't look so pleased about it.\"", "choose", "hard"),
        ("\"She asked me, too. I didn't tell her what it is.\"", "\"I know. She said that you were no help at all.\" She seems prouder of you than you'd like.", "choose", "?truth"),
        ("\"And what is wrong with you?\"", "\"There,\" says Hattie. \"That's just how she said it. With the chin.\" She looks into the empty box. \"I didn't tell her, and I'm fond of her.\"", "choose", "!truth", "hard")],
    "turned down": [
        ("\"I told her to say no.\"", "\"You.\" She puts both hands flat on the table. \"She'd have had a window on the water. And you told her to say no.\" Then, a little later: \"And did you tell her why? No. Neither did I.\"", "choose"),
        ("\"Aren't you glad to have her near?\"", "\"I'm very glad. That's what's wrong with it.\" She turns the blue dish a little. \"I wanted her to go, and to be unbearable about the sea on the telephone.\"", "choose"),
        ("\"I wonder what got into her.\"", "\"So do I,\" says Hattie. She looks at you until you've read everything that's printed on the sugar. \"She says you talked.\"", "choose", "hard")],
    "leaving": [
        ("\"Are you glad?\"", "\"I'm delighted. I cried into the dishwater.\" She sounds annoyed. \"You can do both. Nobody tells you that.\"", "choose"),
        ("\"She asked me if something was wrong. I said you were fine.\"", "\"Did you.\" She takes your hand, which you didn't expect. Hers is cold. \"That was kind,\" she says. \"I wish it hadn't been needed.\"", "choose", "?nora:lied"),
        ("\"I told her to take it.\"", "\"Then we agree about something, you and I.\" She doesn't look like somebody who's been agreed with.", "choose", "?said go"),
        ("\"Did you tell her what you told me?\"", "\"I told her to pack warm.\" She waits for you to smile. \"No,\" she says. \"I didn't. She was so happy. She'd stopped counting.\"", "choose", "?truth", "hard"),
        ("\"You don't look glad.\"", "\"I have a face that's hard to read,\" says Hattie. \"It's been a great help to me.\"", "choose", "!truth", "hard")],
    "stayed away": [
        ("\"She talked to me. She's worried about you.\"", "\"Did she.\" Hattie thinks about that. \"She could always talk to people on buses, too. It's the ones at home she can't talk to. I don't know where she gets it.\" She knows exactly where.", "choose"),
        ("\"Maybe she's waiting for you to call.\"", "\"I'm the mother. They call me.\" She frowns. \"Who made that up, I wonder? It was probably me.\"", "choose"),
        ("\"Then you've had some peace and quiet.\"", "\"I've had peace and quiet since my husband died. People keep giving it to me, like soap.\"", "choose", "hard"),
        ("\"I wouldn't know. I haven't seen her.\"", "\"The cook has,\" says Hattie. \"At your table, with my gravy boat.\" She puts the lid on the blue dish. \"I can do without a lot of things at my age. I can certainly do without that.\"", "end:shut", "hard")],
}
# "choose" is not one place: what the player can say depends on what happened and on what they know.
CHOOSE = {
    ("the question", True): [
        ("\"She asked. That was the hard part. Now answer her.\"", "\"You make it sound like the telephone.\" But she's listening. \"She did ask,\" she says. \"At Thanksgiving I'd have given a good deal for that.\"", "last word"),
        ("\"She'll find out. And she'll know that she asked, and you lied.\"", "\"She'll forgive me. It's herself she won't forgive.\" Hattie stops, as if somebody else had said it.", "last word", "hard"),
        ("\"Then let it be. Have your Christmas.\"", "\"My Christmas,\" she says. \"Yes.\" She doesn't sound like somebody who's won.", "last word")],
    ("no coast", True): [
        ("\"She gave it up for you, and she doesn't even know why.\"", "\"That's the second time. She gave one up when her father was ill, and I never thanked her. I'd have had to say what for.\"", "last word", "hard"),
        ("\"Then she'll be here. That's something.\"", "\"It's a great deal,\" says Hattie. \"I'm ashamed how much.\"", "last word"),
        ("\"She could still call them. Tell her to go.\"", "\"And what do I say? 'Go, dear, there's nothing to stay for'?\" She shakes her head. \"I've told some good ones in my life. I couldn't get that one out.\"", "last word")],
    ("coast", True): [
        ("\"She'll find out, and then she'll know that you let her go.\"", "\"By then I'll be past being shouted at.\" She tries a smile, and it doesn't hold. \"That's a coward's arithmetic, isn't it?\"", "last word", "hard"),
        ("\"You still have some Sundays until then.\"", "\"Two,\" says Hattie. \"I counted. It runs in the family.\"", "last word"),
        ("\"Then you got what you wanted.\"", "\"Yes,\" she says. \"Remind me never to want anything again.\"", "last word", "hard")],
    ("no Sunday", True): [
        ("\"I told her that it's between the two of you.\"", "\"So you handed it back to me, like a hot dish.\" She looks at the blue one. \"Well. It is mine, I suppose.\"", "last word"),
        ("\"She knows that there's something. She's afraid to hear it.\"", "\"Then there are two of us,\" says Hattie, \"and only one kitchen.\"", "last word"),
        ("\"She's a grown woman. She'll cope.\"", "\"She'll cope. That's what I'm afraid of. She coped so well with her father that she didn't laugh for a year.\"", "last word", "hard")],
    ("the question", False): [
        ("\"You can tell me. I won't pass it on.\"", "She thinks about it, you can see that she does. \"Three weeks ago, maybe,\" she says. \"But if I'm going to say it to anybody now, it can't be to you first. You see that.\"", "last word"),
        ("\"She was frightened when she talked to me.\"", "\"Was she counting things?\" Hattie doesn't wait for your answer. \"She was counting things.\"", "last word"),
        ("\"Well, it's none of my business.\"", "\"No, it isn't,\" says Hattie. \"That's what I like about you. You're the only one it isn't the business of.\"", "last word", "hard")],
    ("no coast", False): [
        ("\"Why does that bother you so much?\"", "\"Because she did it once before, when her father was ill. I won't have it twice.\" It's out before she can stop it. Then she wipes the table, which is clean.", "last word"),
        ("\"Tell her to call them back.\"", "\"I did. She asked me for one good reason.\" Hattie turns the lid of the dish around. \"I have one. I didn't give it to her.\"", "last word"),
        ("\"Families.\"", "\"Families,\" she agrees. It's the kind of agreement you get from a closed door.", "last word", "hard")],
    ("coast", False): [
        ("\"Will you visit her there?\"", "\"No,\" she says, much too quickly. Then: \"It's a long way.\"", "last word"),
        ("\"What is it that you're not telling her?\"", "\"That she snores.\" She waits for you to laugh. When you don't, she nods, as if you'd handed something back to her.", "last word", "hard"),
        ("\"She'll be back for Thanksgiving.\"", "\"Yes,\" says Hattie. \"I expect she will.\" It takes you a moment to hear that she hasn't said 'we.'", "last word")],
    ("no Sunday", False): [
        ("\"I told her that it's between the two of you.\"", "\"So you handed it back to me, like a hot dish.\" She looks at the blue one. \"Well. It is mine, I suppose.\"", "last word"),
        ("\"She thinks that something's wrong. Is she right?\"", "\"She's usually right,\" says Hattie. \"It's very tiring.\" That's all you get.", "last word", "hard"),
        ("\"She's a grown woman. She'll cope.\"", "\"She'll cope. That's what I'm afraid of. She coped so well with her father that she didn't laugh for a year.\"", "last word", "hard")],
}
LAST = {True: _BOTH, False: [
    ("\"Don't tell me, then. Tell Nora.\"", "\"Hm,\" says Hattie. She looks at you for a long time. Then she takes the last of the masking tape, puts a strip on the blue dish, and holds out the marker. \"Write NORA,\" she says. \"I'll take it over there myself. Now, before I think about it.\"", "end:theirs"),
    ("\"Is there anything you'd like me to do?\"", "\"Yes. Ask me what Edna Moll said when I took the dish.\" So you ask. It takes twenty minutes, and she does all the voices. When you leave, you've laughed a lot, and you don't know anything.", "end:never"),
    ("\"I hope you know what you're doing.\"", "\"At my age you'd think so, wouldn't you?\" says Hattie. She raises her cup to you, and then she looks out of the window again.", "end:never"),
    ("\"Then I'll tell Nora that you're hiding something.\"", "\"She knows that. She's known it for three weeks. You'd only be telling her that you can't be trusted with a marker.\" Hattie puts the lid on the blue dish. \"Good afternoon,\" she says.", "end:shut", "hard")]}
ENDS = {
    "told": "On Christmas Eve they come into the diner together, arguing about whose fault the gravy was. Nora's eyes are red. She isn't counting anything. Hattie carries her own plate to the table, and nobody gets up to help her.",
    "cold": "She tells her. You hear it from the cook, two days later. When you meet Hattie on the street, she nods to you the way people nod to a dentist. Nora stops, and wants to say something, and then she says, \"She walked over in the snow. By herself.\"",
    "found": "It's not the Christmas she wanted. It's one with a daughter who knows. On the day after, from across the street, you see them carry a box out to the car. It takes them ten minutes, because both of them want the heavy end.",
    "unsaid": "All through Christmas, Nora praises the gravy, and Hattie lets her. Nobody says a word about it. \"My mother is in very good form,\" Nora tells you in the street, and holds on to your sleeve a little too long. It's the best acting she's ever done.",
    "letter": "It's a loud Christmas, the cook says. On the twenty-sixth you ring Nora's bell, with an order slip folded in four. NORA, it says, in your handwriting. She looks at it, and then at you. Then she opens the door all the way.",
    "kept": "It's a loud Christmas, the cook says. Somebody threw a roll. A few days later you meet Nora outside the grocery. \"She was so well,\" she says. \"Wasn't she well?\" You say that you've heard so. You're the only person in town who knows, and you walk home with it.",
    "never": "In January somebody has left a tin of buttons for you with the cook. There's a strip of tape on it, and it looks as if a hen had walked over it. FOR THE ONE WHO CAN WRITE, it says, when you've turned it the right way up. You never find out what it was that she didn't say.",
    "theirs": "That evening there's a light in Nora's kitchen. From the sidewalk you can see the two of them at the table, with the blue dish between them. Nora has both hands around her mother's. You don't stop. Nobody ever tells you what was said.",
    "shut": "On the next Tuesday the table by the window is empty. \"She comes on Mondays now,\" says the cook, and wipes the counter for longer than it needs. \"She didn't say why.\""}
FIXED = ("Hattie was ill, and she knew that she wouldn't see another Thanksgiving. That was true before you sat down, in every way this can be played. "
         "She kept it from Nora because Nora had given up a job once before, for her father. And Nora had heard every word at that table. She asked about the peas because she was scared.")
# What followed from the player. Shown in this order, if it is remembered.
FOLLOWED = [
    ("word:promised", "You gave your word, and she told you what it was."), ("word:depends", "You didn't promise, and she told you all the same."),
    ("word:bridge", "You said that you wouldn't tell and wouldn't lie, and she agreed to that."),
    ("refused", "You wouldn't keep a secret from her family, so she didn't tell you what it was."),
    ("pie", "You asked what it was worth, and she didn't tell you what it was."), ("pushed", "You pushed, and she didn't tell you what it was."),
    ("walked out", "You left before she could tell you."),
    ("took it back", "You told Nora that her mother was fine, and then you took it back."),
    ("nora:knows", "Nora heard it from you."), ("nora:lied", "Nora believed you when you said that her mother was fine."),
    ("nora:warned", "You let Nora see that there was something."), ("nora:sent", "You sent Nora to ask for herself."),
    ("event:shouting", "So she went to her mother that night."), ("event:pretend", "So she acted as if she didn't know."),
    ("event:the question", "Because of what you said, she asked her mother straight out."), ("event:no coast", "You told her to say no to the job, and she did."),
    ("event:coast", "She took the job."), ("event:no Sunday", "You left it to the two of them, and Nora stayed away.")]
# And how it was left, by ending.
LEFT = {"told": "In the end Hattie told Nora herself.", "cold": "Hattie spoke to Nora because you said that you would.", "found": "The two of them had it out before Hattie was ready.",
        "unsaid": "You said that it might be enough, and they left it at that.", "letter": "You told her to write it down, and you took it to Nora.",
        "kept": "You said nothing, and Nora still doesn't know.", "never": "Hattie kept it to herself. Nora doesn't know, either.",
        "theirs": "You sent her to Nora, and she went.", "shut": "Hattie has had enough of you."}
