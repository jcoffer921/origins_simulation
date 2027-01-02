"""SPOILER. Every line of the third written story. Marked EXAMPLE. Jay judges it by playing and does not read it first.

A place is a list of choices: (what the player says or does, the answer, where it goes, marks...).
Marks: "+x" remembers x; "+group:x" remembers x instead of any other of that group; "?x" and "!x": offered only if x is, or is not,
remembered; "hard" is for counting only, and no player sees it: a choice that pushes, lies, bargains, pries, walks away or tells.
OPEN holds what is shown on coming to a place: paragraphs, each with versions, of which the first that fits is shown, or none.
ROUTE decides where "later" leads. "end:KEY" ends the story. What is true: FRIENDS-SPOILER.md.
"""
OPEN = {
    "joan": [[((), "A Saturday morning in March, with sleet against the windows. The diner is full at both ends of the counter and empty in the middle, so you sit down in the middle. You are new in town.\n\n"
                   "By the door a woman in a PELL HARDWARE jacket is eating eggs. Her left sleeve is pinned up at the elbow. At the other end, next to the kitchen, a man in a milk company jacket is looking hard at a piece of toast. There are nine empty stools between them, and you're on the fifth.\n\n"
                   "The cook puts down the woman's check. PAID, it says.\n\n"
                   "\"Again,\" she says. She comes along the counter and holds out a ten-dollar bill to you. \"You're new, so you haven't taken sides yet. Take this down there, would you? Tell Wes Tackett that Joan Pell buys her own eggs.\"")]],
    "wes": [[((), "You walk down to the kitchen end. The man sees the bill before he sees you.")]],
    "road": [[((), "Joan is standing at the door, looking for the sleeve of her jacket. She doesn't ask whether he said anything. She only takes a long time over the sleeve.")]],
    "wednesday": [
        [((), "Wednesday evening, and rain. The diner is nearly empty. Wes comes in, looks at his end of the counter, and then sits down next to you.")],
        [(("?liar",), "\"She said thanks,\" he says. \"I've been going around with that since Saturday.\""),
         (("?road:kept",), "\"She drove straight across the culvert,\" he says. \"On Sunday. I saw the tracks.\" He doesn't ask you whether you told her. \"She got over all right,\" he says."),
         (("?last:road",), "\"You told her about the culvert,\" he says. \"She drove around it. I saw the tracks.\""),
         (("?last:pays",), "\"You asked me why I keep paying,\" he says. \"I thought of a better answer on the road. Now I've forgotten it again.\""),
         (("?last:face",), "\"You said I should say it to her face,\" he says. \"I've been practicing in the truck. The truck didn't think much of it.\""),
         (("?last:toast",), "He orders two pieces of toast, and pushes one of them over to you without a word.")],
        [(("!version",), "\"You never asked me what happened,\" he says. \"Everybody asks. It was a log splitter, a year ago last October. I was on the lever, and I didn't ask if she was clear.\" He says it the way people give their address.")],
        [((), "He puts a paper bag on the counter. He doesn't open it.")]],
    "bill": [[((), "Saturday again. Joan is filling in a bowling score sheet. She takes her hat off the next stool when she sees you, so you sit down. At the other end there's nobody yet. The milk truck is late.\n\n"
                   "\"The cook tells me that I said thanks,\" says Joan. \"On Saturday, for the eggs. I don't remember that. Did you give Wes my ten dollars?\"")]],
    "saturday": [
        [(("!liar",), "Saturday again. Joan is filling in a bowling score sheet. She takes her hat off the next stool when she sees you, so you sit down. At the other end there's nobody yet. The milk truck is late.\n\n"
                      "\"We beat Oakridge on Thursday,\" she says. \"I've always bowled with my right. People are so disappointed when I tell them.\"")],
        [((), "She caps her pen with her teeth. \"You sat with him on Wednesday. The cook tells me everything. So. What does he say?\"")]],
    "think": [
        [(("?said:misses",), "\"You don't stop coming because of an arm,\" says Joan. \"You stop coming because there's something that you don't want to be asked.\""),
         (("?said:ask",), "\"A man who talks to a wall has something behind it,\" says Joan."),
         (("?said:stay out",), "\"So I've had to work it out by myself,\" says Joan."),
         ((), "\"But he keeps saying it,\" says Joan. \"To everybody, in the same words. Nobody tells the truth that evenly.\"")],
        [((), "She folds her napkin with one hand, into a perfect triangle. \"I'll tell you what I think. He used to drink. He hadn't for nine years. I think that he did that morning, and he can't bring himself to say it. So he says he didn't ask.\" She looks at you. \"Did he say anything to you about that?\"")]],
    "both": [
        [((), "Two weeks later, the second Saturday in April. Both ends of the counter are empty. Wes is outside, leaning on the milk truck with the engine running.")],
        [(("?brought it",), "\"You gave her the glove,\" he says. \"I never told you what it meant. I suppose it told her itself.\""),
         (("?word:promised",), "\"I asked you for one thing,\" he says."),
         (("?word:right",), "\"You said she had a right to know,\" he says. \"I didn't think you'd see to it that same week.\""),
         ((), "\"So you told her,\" he says.")],
        [((), "\"She came out to my place that night. She put a pair of gloves on my kitchen table. She said, 'You asked me, Wes. You asked me, and I said, \"Go.\"' And then she shouted at me for an hour. Not about the arm.\"")]],
    "alone": [
        [((), "Two weeks later, the second Saturday in April. Joan's end of the counter is empty. Wes sits down next to you, with his cap still on.")],
        [(("?brought it",), "\"You gave her the glove,\" he says. \"I never told you what it meant. I suppose it told her itself.\""),
         (("?word:promised",), "\"I asked you for one thing,\" he says."),
         (("?word:right",), "\"You said she had a right to know,\" he says. \"Well. Now she knows.\""),
         ((), "\"So you told her,\" he says.")],
        [((), "\"She stood up in her own store and told everybody. That I'd asked, and that she'd said, 'Go.' Then she turned the sign around and went home. That was ten days ago. I've knocked twice. She's in there. I can hear the radio.\"")]],
    "rumor": [[((), "Two weeks later, the second Saturday in April. Wes is standing next to you before you've sat down.\n\n"
                    "\"On Thursday the company made me blow into a tube,\" he says. He isn't loud. \"Eleven years without a drink. Joan asked the cook if he'd noticed anything, and the cook asked his brother, and his brother works in the milk office. And Joan had it from you.\"")]],
    "asks": [
        [((), "Two weeks later, the second Saturday in April. Joan's end of the counter is empty. Wes is turning his cup around and around.")],
        [(("?joan:hint",), "\"The cook says that you told her there's more to it,\" he says."),
         (("?joan:sober",), "\"The cook says that you stood up for me,\" he says. \"About the drinking. I didn't know that anybody needed to.\""),
         (("?joan:glove",), "\"The cook says that she's been asking about a glove,\" he says."),
         (("?came clean",), "\"She never said thanks, did she?\" he says. \"The cook told me.\"")],
        [((), "\"She asked me again,\" he says. \"On Sunday, next to the truck. 'Did you ask, Wes? Yes or no.' She had her hand on the door, so I couldn't close it.\" He stops turning the cup. \"I said no.\"")]],
    "moved": [
        [((), "Two weeks later, the second Saturday in April. There's a plate of eggs next to Wes's toast. Joan's hat is on the stool in front of it, and Joan is on the telephone behind the kitchen door.")],
        [(("?joan:hint",), "\"The cook says that you told her there's more to it,\" says Wes quietly."),
         (("?joan:sober",), "\"The cook says that you stood up for me,\" says Wes quietly. \"About the drinking. I didn't know that anybody needed to.\""),
         (("?joan:glove",), "\"The cook says that she's been asking about a glove,\" says Wes quietly."),
         (("?came clean",), "\"She never said thanks, did she?\" says Wes quietly. \"The cook told me.\"")],
        [((), "\"She just sat down,\" he says. \"Last week, too. She hasn't said anything except 'Pass the salt.'\"")]],
    "gone": [
        [((), "Two weeks later, the second Saturday in April. Joan isn't there. In front of her stool lies a check, and it says PAID.")],
        [(("?joan:hint",), "\"The cook says that you told her there's more to it,\" says Wes."),
         (("?joan:sober",), "\"The cook says that you stood up for me,\" says Wes. \"About the drinking. I didn't know that anybody needed to.\""),
         (("?joan:glove",), "\"The cook says that she's been asking about a glove,\" says Wes."),
         (("?came clean",), "\"She never said thanks, did she?\" says Wes. \"The cook told me.\"")],
        [((), "\"She's let it go,\" he says. \"That's how she put it to the cook. She has her eggs in Oakridge now. They have booths there.\"")]],
    "message": [
        [((), "Two weeks later, the second Saturday in April. Wes is early. Joan isn't there yet, and he keeps looking at the door, and then at the toast, so that nobody will think he's looking at the door.")],
        [(("?joan:hint",), "\"The cook says that you told her there's more to it,\" he says."),
         (("?joan:sober",), "\"The cook says that you stood up for me,\" he says. \"About the drinking. I didn't know that anybody needed to.\""),
         (("?joan:glove",), "\"The cook says that she's been asking about a glove,\" he says."),
         (("?came clean",), "\"She never said thanks, did she?\" he says. \"The cook told me.\"")],
        [((), "\"You were talking to her for a long time, two weeks ago,\" he says. \"I'm not asking.\" He waits, in case you answer.")]],
}
PLACES = {
    # The first Saturday, Joan
    "joan": [
        ("\"Sure. Anything else I should tell him?\"", "She thinks about it. \"That the toast won't talk to him, either,\" she says. Then she shakes her head. \"No. Just the eggs.\"", "wes", "+toast"),
        ("\"Why don't you tell him yourself?\"", "\"It's nine stools,\" says Joan. \"It's farther than it looks.\" She's still holding out the bill, and after a while you take it.", "wes"),
        ("\"What happened to your arm?\"", "\"I loaned it to somebody.\" She lets you feel foolish for a moment. \"Log splitter. A year ago last October. He was on the lever.\" She nods toward the kitchen end without looking at it, and gives you the bill.", "wes", "hard", "+splitter"),
        ("\"Free eggs? I'd let him pay.\"", "\"Then nobody ever bought you breakfast so that he wouldn't have to say good morning,\" says Joan. She puts the bill into your hand and closes your fingers over it.", "wes", "hard")],
    # The same Saturday, Wes
    "wes": [
        ("\"She says that she buys her own eggs.\"", "\"I know she does.\" He turns the bill over, as if there might be a letter on the back. \"She's been buying them for a year. I've got about five hundred dollars of hers in a coffee can.\"", "stool"),
        ("\"She says that the toast won't talk to you, either.\"", "He laughs, and it seems to surprise him. \"She said that?\" He looks at the toast with more respect. \"That's Joan,\" he says. \"That's just like her.\"", "stool", "?toast", "+laughed"),
        ("\"She'd like you to leave her alone.\"", "He looks past you, at the other end. \"Did she say that?\" You take too long to answer. \"She said eggs,\" says Wes. \"Didn't she?\"", "stool", "hard"),
        ("[Put the ten dollars in your own pocket.] \"She says thanks.\"", "\"Thanks?\" His whole face opens up, so that you have to look at the napkins. \"She said thanks?\" He tries it again, without the question mark.", "stool", "hard", "+liar")],
    "stool": [
        ("\"How do you two know each other?\"", "\"We cut firewood. Every Saturday, for twenty-two years. Half the town was warm because of us.\" He straightens his knife. \"We don't do that now.\"", "leaving"),
        ("\"What happened between you two?\"", "\"Log splitter,\" he says. \"A year ago last October. I was on the lever. I always asked her, 'Clear?' And that day I didn't ask.\" He says it the way people give their address.", "leaving", "+version"),
        ("\"It can't be easy for her, seeing you here every Saturday.\"", "\"No,\" he says. \"That's why I sit down here. She gets the door, and the window.\" You can tell that he's thought about it, and about who should get the window.", "leaving", "hard")],
    "leaving": [
        ("\"Should I take anything back to her?\"", "He thinks for so long that the cook takes his toast away. \"Tell her the road's icy at the culvert,\" he says. \"She knows that. Tell her anyway.\"", "road", "+last:road"),
        ("\"Why do you keep paying, if she keeps sending it back?\"", "\"Because she sends it back,\" says Wes. \"Every Saturday something comes down the counter from her.\" He puts the bill into his shirt pocket, and buttons it.", "wednesday", "!liar", "+last:pays"),
        ("\"Why do you pay for her eggs?\"", "\"I used to owe her a thermos of coffee every Saturday,\" says Wes. \"It's the nearest thing they have on the menu.\"", "wednesday", "?liar", "+last:pays"),
        ("\"Whatever it is, you should say it to her face.\"", "\"I did. In the hospital. She asked me, and I said it.\" He puts on his cap. \"Once was plenty.\"", "wednesday", "hard", "+last:face"),
        ("[Eat the toast that he isn't eating.]", "He watches you chew. \"She used to do that,\" he says. It's the first thing he's said that wasn't careful.", "wednesday", "+last:toast")],
    "road": [
        ("\"He says that the road's icy at the culvert. And that you know that.\"", "\"I do know that,\" says Joan. She buttons her jacket with one hand, faster than most people do it with two. At the door she stops. \"Which side?\" she says. You didn't ask him. \"He'd have told you which side,\" says Joan, and for a moment she looks as if she might go and ask.", "wednesday", "+road:told"),
        ("\"He's worried about you.\"", "\"Did he say that?\" You tell her what he said, about the ice at the culvert. \"Yes,\" says Joan. \"That's how he'd say it.\" She looks down the counter for exactly as long as it takes to put on a hat.", "wednesday", "+road:told"),
        ("\"No. He didn't say anything.\"", "\"No,\" says Joan. \"He wouldn't.\" She puts on her hat and goes out into the sleet. At the other end Wes looks up from where his toast was, and looks at you, and nods, because he thinks that you've told her.", "wednesday", "hard", "+road:kept")],
    # Wednesday, Wes
    "wednesday": [
        ("\"What's in the bag?\"", "\"A glove.\" He looks at the bag and not at you. \"Her left one. It was still lying there when they'd driven her off. I can't throw it out, and I can't give it back. What would she do with it?\"", "glove", "+version"),
        ("\"You look tired.\"", "\"Cows don't care when a person sleeps.\" He moves the bag an inch to the left. \"It's her glove,\" he says, although you didn't ask. \"The left one. It rides around with me. I've gotten used to it, and I shouldn't have.\"", "glove", "+version"),
        ("\"If you've come to feel sorry for yourself, I'm busy.\"", "\"No,\" says Wes. \"I came because you're the only one in here who hasn't told me it'll be all right.\" He turns the bag around. \"That's her glove in there. The left one.\"", "glove", "hard", "+version")],
    "glove": [
        ("\"Why wasn't she wearing it?\"", "He opens his mouth, and closes it again. \"She'd taken it off for a splinter,\" he says. \"It was lying in there. She saw it, and.\" He stops, like a man who's stepped on a stair that isn't there.", "wait", "+near"),
        ("\"Tell me about that day.\"", "\"Cold. Blue sky. She'd brought doughnuts. I always ask her, 'Clear?', and she always says, 'Go.' And that day I didn't ask.\" He's told it so often that it has worn smooth.", "wait", "+near"),
        ("\"Everybody makes mistakes.\"", "\"That's what the pastor said.\" He doesn't sound angry. \"It's a good sentence. It fits on a card.\"", "wait"),
        ("\"Had you been drinking?\"", "\"No.\" It isn't loud. \"Not for eleven years. Joan drove me to the first meeting. It was January, and the heater was broken, and she sat out there in the truck for two hours, so I couldn't leave by the back.\"", "wait", "hard", "+sober")],
    "wait": [
        ("[Say nothing, and wait.]", "It takes the cook the whole length of the counter with his rag. \"I asked,\" says Wes then. \"I said, 'Clear?', same as always. And she said, 'Go.' And then she saw her glove in there and reached back for it. In the hospital she didn't remember. She said, 'Why didn't you wait?' What was I supposed to say to her? I said I hadn't asked.\" He folds down the top of the bag. \"Nobody knows that. She doesn't know that.\"", "secret", "+truth"),
        ("\"You did ask her, didn't you?\"", "He looks at you for a long time. \"Same as always,\" he says. \"And she said, 'Go.' And then she reached back in for that.\" He lays his hand on the bag. \"She woke up, and she'd lost the whole morning. She wanted to know why I hadn't waited. I had about four seconds. I said I hadn't asked. She doesn't know. Nobody does.\"", "secret", "?near", "+truth"),
        ("\"There's something that you're not telling me.\"", "\"There's a lot that I'm not telling you,\" says Wes. \"I've known you since Saturday.\" He pulls the bag a little closer.", "no secret", "hard"),
        ("\"You can't change it now.\"", "\"No,\" he says. \"That's what's so restful about it.\" It takes you a moment to hear that he isn't joking.", "no secret")],
    "secret": [
        ("\"I won't tell her.\"", "\"Good,\" says Wes. He breathes out, like somebody who has put something down. Then he looks at you, and it seems to occur to him where he's put it.", "friday", "+word:promised"),
        ("\"She has a right to know that.\"", "\"To know what? That she did it herself?\" He picks up the bag. \"You go and give her that. I had her there in front of me, and I couldn't.\"", "friday", "+word:right"),
        ("\"That wasn't yours to decide. You made her lose her friend, too.\"", "He starts to answer. Then he takes his cap off, and looks into it. \"I thought she'd be over it by Christmas,\" he says. \"Being angry. She's usually quick.\"", "friday", "hard", "+word:decided"),
        ("\"I think you like being the guilty one.\"", "He gets up. He puts on his cap, and he takes the bag. \"You've been here for four days,\" he says. He pays for your coffee, too. He can't seem to help it.", "friday", "hard", "+word:guilty")],
    "no secret": [
        ("\"All right. I'm here on Saturday, too.\"", "\"So am I,\" says Wes. \"So is she. That's what's wrong with Saturdays.\" But he nods to you on his way out.", "friday", "+word:none"),
        ("\"Leave the glove with me.\"", "He thinks about it for the length of a whole song on the radio. Then he pushes the bag over to you with one finger. \"Don't wash it,\" he says.", "friday", "+word:none", "+bag"),
        ("\"Then stop carrying it around like a dead cat.\"", "He looks at the bag. \"That's about how it feels,\" he says. He puts it back under his jacket and goes out into the rain.", "friday", "hard", "+word:none")],
    # The next Saturday, Joan
    "bill": [
        ("\"No. I kept it. And I told him that you said thanks.\"", "You put the bill on the counter. Joan lets it lie there. \"So that's the face he's been making all week,\" she says. \"The whole county's been asking me what's wrong with Wes.\" She puts the bill under her cup. \"Well. It was a nice face.\"", "saturday", "+came clean"),
        ("\"Of course I did.\"", "\"Hm,\" says Joan. She's sold hardware for thirty years, and she knows what it looks like when somebody has a hinge in their pocket. She doesn't say so. She only moves her purse to the other side.", "saturday", "hard", "+kept lying"),
        ("\"Somebody had to say something nice.\"", "\"Somebody did,\" says Joan. \"But it was you, and not me. And it cost me ten dollars.\" She holds out her hand until the bill is in it.", "saturday", "hard", "+came clean")],
    "saturday": [
        ("\"He says that he didn't ask you that day.\"", "\"That's what he says.\" She clicks the pen. \"Twenty-two years of Saturdays. If I sneezed, he asked me twice. And that one time he doesn't ask at all? I don't believe a word of it.\"", "think", "!truth", "+said:story"),
        ("\"He says what he's always said. That he didn't ask.\"", "She looks at you for a little longer than you'd like. \"That's what he says,\" says Joan. \"If I sneezed, he asked me twice. And that one time he doesn't ask at all?\" She shakes her head. \"I don't believe a word of it.\"", "think", "?truth", "hard", "+said:story"),
        ("\"Ask him yourself.\"", "\"I did. In the hospital. He said he hadn't asked me, and he said it to the wall. In twenty-two years I've never seen Wes talk to a wall.\"", "think", "+said:ask"),
        ("\"He misses you.\"", "\"Then he knows where I live.\" It comes out fast. \"He came to the hospital once. One time. I can be mad about the arm on my own, I don't need help with that. But he stopped coming.\"", "think", "+said:misses"),
        ("\"That's between you and him.\"", "\"Everybody says that,\" says Joan. \"The whole town has been so careful for a year and a half that nobody has told me one thing.\"", "think", "hard", "+said:stay out")],
    "think": [
        ("\"He did ask you. And you said, 'Go.'\"", "Joan puts the napkin down. \"Go,\" she says, very quietly, to see what it's like. Then she looks at the place where her left hand would be. \"My glove,\" she says. \"I saw my glove.\"", "knows", "?truth", "hard", "+joan:knows", "+told"),
        ("[Put the paper bag on the counter.]", "She looks into it, and then she takes the glove out. It's gone stiff. She turns it over on the counter. \"I saw it lying in there,\" she says slowly. \"He said, 'Clear?'\" And then her lips make one short word, without any sound.", "knows", "?bag", "+joan:knows", "+brought it"),
        ("\"He wasn't drinking. I can't tell you the rest.\"", "\"There's a rest,\" says Joan. She says it the way other people say that there's a fire. She unfolds the napkin again, all the way.", "what now", "?truth", "+joan:hint"),
        ("\"He hasn't had a drink in eleven years.\"", "\"He told you that.\" She turns the pen around. \"Did he tell you about the heater, too?\" She's quiet for a while. \"All right,\" she says. \"Then I've been unfair to him for a year and a half, and I still don't know what it is.\"", "what now", "?sober", "+joan:sober"),
        ("\"He carries your glove around with him. The left one.\"", "\"My glove,\" says Joan. She frowns, like somebody with a word on the tip of her tongue. \"Why would that be lying around? I had them both on. I had them both on when we started.\"", "what now", "!bag", "hard", "+joan:glove"),
        ("\"He might have been. I wouldn't rule it out.\"", "\"I knew it,\" says Joan. She doesn't look like somebody who's glad to be right. She looks over at the cook, and the cook begins to wipe something that's clean.", "what now", "hard", "+joan:drunk"),
        ("\"I don't know.\"", "\"No,\" she says. \"Nobody does. It's the one thing that both ends of this counter agree on.\"", "what now", "!truth", "+joan:nothing")],
    "knows": [
        ("\"He didn't want you to think that it was your fault.\"", "\"So he gave me somebody to be mad at,\" says Joan. \"And then he didn't even come by, so that I could do it properly.\" She's already got one arm in her jacket. \"He should have asked me. He's so good at asking.\"", "later", "?truth", "+event:crossed"),
        ("\"Talk to him. Today.\"", "\"Don't push,\" says Joan. \"I've got one arm and two feet.\" She picks up her hat. On the way out she stops at his stool, and looks at it, and then she goes on.", "later", "+event:crossed"),
        ("\"Are you all right?\"", "\"No,\" she says. She laughs, but it doesn't come out as one. \"For a glove. I sell them. Six ninety-nine a pair.\" She leaves her eggs, and her hat, and the cook has to run after her.", "later", "+event:home"),
        ("\"So you've been wrong about him this whole time.\"", "\"Yes,\" says Joan. \"Thank you. I'd gotten that far.\" She counts out the money for her eggs, in coins, one at a time. Her hand isn't steady, and she doesn't let you help.", "later", "hard", "+event:home")],
    "what now": [
        ("\"Sit down next to him. You don't have to talk.\"", "\"And do what?\" says Joan. \"Eat?\" She looks down the counter, and you can see her counting stools. \"Huh,\" she says.", "later", "+event:moved"),
        ("\"Ask him again. Just that one question.\"", "\"He's had a year and a half to practice,\" she says. But she takes the pen and writes something on her score sheet, in between the bowling. It's very short. It looks like a question mark.", "later", "+event:asks"),
        ("\"What would you like to hear from him?\"", "\"That he's got my thermos,\" she says at once. \"The green one. I know that he's got it.\" She looks at the door. Then, not at once: \"That he'd wanted to come. That would do.\"", "later", "+event:message"),
        ("\"Let it go. It's been a year and a half.\"", "\"Which part?\" says Joan. She lifts the pinned sleeve. \"This went by itself.\" She finishes her eggs without another word, and then she says, \"All right. Maybe I will.\"", "later", "hard", "+event:gone")],
    # April: she knows, and went to him
    "both": [
        ("\"What was it about, then?\"", "\"Everything after it. That I'd decided what she could carry. She said she'd have been sad for a month or two. This way she was by herself for a year and a half.\" He rubs his neck. \"She's right. I hate that.\"", "both after"),
        ("\"I broke my word. I'm sorry.\"", "\"You should be,\" says Wes. He lets you stand in that for a moment. \"I slept on Sunday,\" he says then. \"All night. I don't know what to do about that, either.\"", "both after", "?word:promised", "?told"),
        ("\"Well, it worked, didn't it?\"", "\"You weren't there for the hour,\" says Wes. \"She sat down on my kitchen floor.\" He doesn't say any more about it, and you don't feel as clever as you did.", "both after", "hard"),
        ("\"You should have told her yourself.\"", "\"Yes,\" he says. \"I had eighteen months, and I told her about the culvert.\"", "both after", "hard")],
    "both after": [
        ("\"Is she coming today?\"", "He looks at his watch, and then over your shoulder. \"She said that if I pay for her eggs again, she'll break my arm,\" says Wes. \"She said then we'd be even.\" A PELL HARDWARE truck is turning into the lot. He takes his cap off, and puts it on again.", "end:saturdays"),
        ("\"Give her some time. And yourself.\"", "\"Time,\" he says. \"We've got a lot of that left over.\" But he turns off the engine, and comes in, and sits down in the middle, next to you.", "end:slowly"),
        ("\"Then you don't owe each other anything anymore.\"", "\"No,\" says Wes. He thinks about it. \"I suppose we don't.\" It sounds as if you'd told him that somebody had sold the woods.", "end:even", "hard")],
    # April: she knows, and has shut herself in
    "alone": [
        ("\"Go there, and don't knock. Just sit down.\"", "\"On her steps?\" He thinks it through, like a man who's checking a load. \"She'd have to step over me,\" he says. \"To get to the mailbox.\" He's already looking for his keys.", "end:porch"),
        ("\"Is she angry with you?\"", "\"I wish she were. I knew how to do that one.\" He takes his cap off at last. \"She's being mad at herself, and she isn't any good at it. She's never had to do it before. I ought to be there,\" he says, and then he hears himself.", "end:porch"),
        ("\"At least it's the truth.\"", "\"It was the truth before, too,\" says Wes. \"I had it in my truck. It wasn't hurting anybody there but me.\"", "end:truth", "hard"),
        ("\"She'll have to get through that by herself.\"", "\"That's what I thought,\" he says. \"In the hospital. That's exactly what I thought.\" He leaves his coffee. He hasn't touched it.", "end:truth", "hard")],
    # April: what was said about the drinking
    "rumor": [
        ("\"I said that you might have been. I'm sorry.\"", "\"Might have been,\" says Wes. He repeats it until it sounds like what it is. \"You could have said you didn't know. People say that all the time, and it's free.\"", "rumor after"),
        ("\"I never said that.\"", "\"Joan is wrong about a lot of things,\" says Wes. \"But she's never once made up what somebody said.\" He looks at you, and not at a wall. Then he goes back to his toast.", "end:shut", "hard"),
        ("\"Then tell her what really happened.\"", "For a moment you think that he'll laugh. Then Wes turns around, on his heel, so that he's facing the whole length of the counter. Joan is just coming in the door.", "end:aloud", "hard")],
    "rumor after": [
        ("\"I'll tell her that it wasn't true. Now, in front of everybody.\"", "He looks down the counter. Joan has come in, and is hanging up her hat. \"She'll take your head off,\" says Wes. He steps aside to let you through.", "end:tookback"),
        ("\"Did they believe you?\"", "\"They believed the tube,\" says Wes. He picks up his cap. \"I drove that truck through two blizzards for them, and they believed the tube.\" You have nothing to say to that, and he doesn't wait for it.", "end:shut"),
        ("\"People will forget it.\"", "\"They never forgot the first time,\" says Wes. \"I had eleven years in a row, and you knocked them over with one sentence.\"", "end:shut", "hard")],
    # April: she asked him again, and he said no
    "asks": [
        ("\"Go back and say yes.\"", "\"Just like that.\" He looks at you as if you'd told him to go back and be taller. Then he looks at the door for a long time. \"It's one word,\" says Wes. \"She only needed one, too.\" He leaves his money on the counter, and it's far too much.", "end:said", "?truth"),
        ("\"Was that the truth?\"", "\"No,\" says Wes. You wait. He hears it himself, and looks almost relieved. \"There,\" he says. \"It can be done.\" He gets up. \"I'd better go and do it over there, before I get good at it again.\"", "end:said", "!truth"),
        ("\"And what did she do?\"", "\"She took her hand off the door,\" says Wes. \"She said, 'All right, Wes.' Very friendly. She's never been friendly to me in her life.\" He finishes his coffee. \"She won't ask again.\"", "end:kept"),
        ("\"She's asking about the glove. Show it to her.\"", "\"She'd know,\" says Wes. \"She'd take one look at it, and she'd know.\" He listens to what he's just said. Then he goes out to the truck, and comes back with a paper bag, and keeps walking, toward the hardware store.", "end:glove", "?joan:glove"),
        ("\"If you don't tell her, I will.\"", "He doesn't get angry. That's the worst of it. \"I believe you would,\" says Wes. He gets up like a much older man. \"Then it had better be me. But I won't thank you for it.\"", "end:cornered", "?truth", "hard"),
        ("\"Then she has her answer. Leave her alone now.\"", "\"Yes,\" he says. \"That's tidy.\" He turns the cup upside down on the saucer, so that the cook won't fill it again.", "end:kept", "hard")],
    # April: she sat down next to him
    "moved": [
        ("\"And did you pass it?\"", "\"Twice,\" says Wes. \"The second time she hadn't asked.\" He moves her fork a little, so that it's on the right-hand side.", "moved after"),
        ("\"What are you afraid of?\"", "\"That she'll ask me something,\" he says. \"And that she won't.\" He listens to her voice behind the kitchen door. She's telling somebody off about a delivery of nails.", "moved after"),
        ("\"Two grown people, and that's all you can manage?\"", "\"It was nine stools,\" says Wes. \"Now it's none. I don't know what you've done since March.\"", "moved after", "hard")],
    "moved after": [
        ("\"Then leave it at that for now.\"", "\"For now,\" says Wes. He tries out how long that might be. Behind the kitchen door Joan hangs up, and he sits up straight, and gets the salt ready.", "end:salt"),
        ("\"Tell her. It doesn't have to be today.\"", "\"If it doesn't have to be today, it won't be,\" says Wes. He looks at the hat on the stool. \"She sat down first,\" he says. \"I suppose the next one's mine.\"", "end:said", "?truth"),
        ("\"She's asking about the glove. Give it to her.\"", "The paper bag has been standing between his feet the whole time. Wes looks down at it. Then he picks it up and puts it next to her plate, where the napkin goes, and lays both hands flat on the counter.", "end:glove", "?joan:glove"),
        ("\"If you could tell her one thing, what would it be?\"", "\"That I came,\" says Wes. It's out before he's looked at it. \"To the hospital. Every night, for two weeks. I sat in the parking lot and looked up at her window.\" Behind the kitchen door Joan hangs up. He stands, and takes hold of the counter.", "end:lot", "!truth", "+lot"),
        ("\"That's nothing, as long as you're lying to her.\"", "He doesn't say anything. He takes his toast and his cup, and he looks at the two plates that were next to each other. Then he moves down, one stool, and then another.", "end:back", "?truth", "hard"),
        ("\"Whatever it is that you're hiding, she'll notice.\"", "\"Yes,\" says Wes. \"From here she would.\" He looks at how close the two plates are. Then he takes his toast and his cup, and moves down, one stool, and then another.", "end:back", "!truth", "hard")],
    # April: she has let it go
    "gone": [
        ("\"I told her to let it go.\"", "\"Did you,\" says Wes. He isn't angry. \"Well, she's thorough. If you tell Joan to sweep, you can eat off the floor.\" He looks at the empty stool. \"I'd gotten used to her being mad at me. It was something.\"", "gone after"),
        ("\"Then who did you pay for?\"", "\"The cook still makes the eggs,\" he says. \"Neither of us has the heart to tell the other one to stop.\" The plate is there, too. You hadn't seen it. It's getting cold.", "gone after"),
        ("\"Maybe it's better this way.\"", "\"It's quieter,\" says Wes. He listens to how quiet it is.", "gone after", "hard")],
    "gone after": [
        ("\"Oakridge is twelve miles. You've got a truck.\"", "\"It's full of milk,\" says Wes. You both look at it, through the window. \"They drink milk in Oakridge, too,\" he says slowly.", "end:oakridge"),
        ("\"Tell her what really happened. What do you have to lose now?\"", "He's about to answer. Then he looks at the cold eggs, and goes through everything that he has to lose, and it doesn't take him long. \"Huh,\" says Wes. He asks the cook for the telephone.", "end:said", "?truth"),
        ("\"She's asking about the glove. Take it to her in Oakridge.\"", "\"I wouldn't have to say anything,\" says Wes slowly. \"I'd only have to put it down.\" He thinks about it. \"And then not leave,\" he says. That seems to be the hard part.", "end:glove", "?joan:glove"),
        ("\"You could write to her.\"", "\"I drive a truck,\" says Wes. \"I'd only write, 'Road's icy.'\" He gets up. \"If I've got to make a fool of myself, I'd like to see her face.\"", "end:oakridge", "!truth"),
        ("\"Then you should let it go, too.\"", "\"All right,\" he says, after a while. He tells the cook not to make the eggs next week. The cook asks him to say it again.", "end:apart", "hard")],
    # April: a message for him
    "message": [
        ("\"She wants her thermos back. The green one.\"", "\"She said that?\" He's halfway off his stool. \"It's in the truck. I've washed it every Saturday.\" He hears how that sounds, and sits down again. \"Did she say anything else?\"", "message after"),
        ("\"She'd have liked to know that you wanted to come.\"", "\"I did come,\" says Wes. He says it to the sugar. \"Every night, for two weeks. I sat in the hospital parking lot. Third floor, second window from the left. When her light went out, I drove home.\" He rubs his eyes. \"If I'd gone up, she'd have asked me again.\"", "message after", "+lot"),
        ("\"She's done with you.\"", "He nods, as if it were a bill that he'd been expecting. \"I thought so,\" says Wes. \"She's been decent about it.\" He doesn't ask you how you know.", "end:apart", "hard", "+said done"),
        ("\"Ask her yourself. I'm not the mailman.\"", "\"No,\" says Wes. \"The mailman talks less.\" But he looks at the door again, and then, openly, at her stool. \"Is she waiting for something?\" he says. \"At least tell me that.\" You nod.", "message after", "hard")],
    "message after": [
        ("\"Go to her. Take something of hers with you.\"", "\"I've got a whole truck full of her things,\" says Wes. \"A scarf. Half a pack of gum.\" He thinks. \"The thermos,\" he says. \"I'll fill it first. You don't bring back an empty thermos.\"", "end:thermos"),
        ("\"Tell her about the parking lot.\"", "\"It doesn't count, if you don't go up,\" says Wes. \"Does it?\" He looks at you as if you might really know. Then the door opens, and there's a PELL HARDWARE jacket in it, and he gets up so fast that the stool keeps turning.", "end:lot", "?lot"),
        ("\"Take her the glove. She's been asking about it.\"", "\"I can't explain that glove to her without,\" says Wes, and stops. \"No,\" he says. \"I can't. Can I?\" He goes out to the truck to get it. He leaves the door open behind him, in the rain.", "end:glove", "?joan:glove"),
        ("\"Tell her what she said that day.\"", "\"And then she's got that,\" he says. He looks at the door. \"And me,\" he says, more slowly. \"Then she'd have that, and me.\" He seems to be doing a sum that he's never finished before.", "end:said", "?truth"),
        ("\"Stay where you are. Maybe she'll come to you.\"", "\"She's the one who got hurt,\" says Wes, \"and she's the one who should walk?\" He shakes his head. Then he takes his cup and his toast, and moves up to the stool next to hers. He sits there with his back very straight, like a man at the dentist's.", "end:salt"),
        ("\"Do something for once, Wes. Anything.\"", "He goes red. Then he gets up, and walks out to the truck without his jacket, and comes back with a green thermos under his arm. \"Coffee,\" he says to the cook. \"In here. All the way up.\"", "end:thermos", "hard")],
}
# Places that lead on by themselves, and what leads where. The first that fits.
ROUTE = {
    "friday": [(("?liar",), "bill"), ((), "saturday")],
    "later": [(("?joan:knows", "?event:crossed"), "both"), (("?joan:knows",), "alone"), (("?joan:drunk",), "rumor"), (("?event:asks",), "asks"),
              (("?event:moved",), "moved"), (("?event:gone",), "gone"), (("?event:message",), "message")]}
_RIGHT = (("?joan:glove",), "There's a single glove in the window of PELL HARDWARE, a right one. People keep trying to buy it. Joan says that she's waiting for somebody to bring her the other one.")
_HEATER = (("?joan:sober",), "\"The heater works now,\" says Joan to him one Saturday, out of nowhere. \"In the truck. In case you ever need driving anywhere.\"")
_REST = (("?joan:hint",), "\"There's a rest,\" says Joan to him one Saturday. \"I know that much.\" Wes looks into his cup. \"Not yet,\" he says. It's the first true thing that he's told her about it.")
_OWED = [(("?joan:hint",), "Now and then you notice Joan looking at you, as if you still owed her the second half of a sentence."),
         (("?joan:sober",), "She never says a word against him again. When somebody in the store wonders whether he'd been drinking that morning, she tells them what the heater in her truck was like that January."), _RIGHT]
# What follows an ending, from what the player brought about: paragraphs, each with versions, as in OPEN.
MORE = {
    "thermos": [[(("?lot",), "\"Third floor,\" says Wes, when he's sitting. \"Second window from the left. Every night.\" Joan puts her cup down. \"That was you,\" she says. \"I thought it was somebody waiting for his wife. I used to wave.\"")], [_REST, _HEATER, _RIGHT]],
    "lot": [[_REST, _HEATER, _RIGHT]], "oakridge": [[_REST, _HEATER, _RIGHT]],
    "salt": [[(("?lot",), "In June he tells her about the parking lot. Third floor, second window from the left. She goes on eating for a while. \"I used to wave at that truck,\" says Joan.")], [_REST, _HEATER, _RIGHT]],
    "said": [[(("?lot",), "He's told her about the parking lot, too. \"Two weeks,\" she says to you in passing. \"I used to wave at that truck.\"")]],
    "glove": [[(("?lot",), "Later he tells her about the parking lot. \"I know,\" says Joan. \"I mean, I didn't know. But I used to wave.\"")]],
    "kept": [_OWED], "back": [_OWED], "apart": [_OWED]}
ENDS = {
    "glove": "Joan takes it out of the bag and turns it over. It's gone stiff. Wes stands there, and he doesn't go away. \"You asked me,\" she says at last. \"You asked me, and I said, 'Go.'\" \"Yes,\" says Wes. She doesn't say anything for a very long time. Then she hits him on the arm with the glove, not hard, and leaves her hand there.",
    "saturdays": "On the last Saturday in April there's wood lying behind the church, for anybody who's cold. You hear them before you see them. \"Clear?\" a man calls. Then there's nothing for a long time. \"I'm thinking about it!\" a woman calls back.",
    "slowly": "She comes in May. She sits down with one stool between them, and puts her hat on it. The next Saturday the hat is on the counter. \"Don't rush me,\" says Joan to nobody in particular.",
    "even": "They nod to each other now. \"Morning, Joan.\" \"Morning, Wes.\" Everybody in town says how nice it is. She has the door, and he has the kitchen, and everybody pays for their own eggs.",
    "porch": "He sits on her steps that day until it's dark. Nobody opens the door. On the second day there's a cup of coffee on the top step when he comes back from the truck. On the third day there are two, and she's sitting next to one of them.",
    "truth": "In May the store opens again. Joan is polite to everybody. She's taken the gloves out of the window. When somebody asks her how she is, she says, \"Careful.\" It's meant to be a joke, and people laugh, and at the other end of the counter Wes doesn't.",
    "said": "He's told her. You can see it the next Saturday, because they come in together, and neither of them has slept. Joan stops in the middle of the diner. \"He asked,\" she says to the cook, loudly enough for both ends. \"Write that down somewhere. He asked me, and I said, 'Go.'\" Then she sits down and eats his toast.",
    "cornered": "He tells her that same evening. They're sitting next to each other by the end of April, and she's cried, and she's thrown a cup, and she's laughed again. When you come in, she moves her hat so that you can sit down. He doesn't look up. You were right, and he'd been about to do it himself, and now he'll never know that for sure.",
    "aloud": "\"I asked you!\" Wes shouts. Nobody in the diner has ever heard him shout. \"I said, 'Clear?', and you said, 'Go!'\" The cook turns off the radio. Joan stands there with one arm in her jacket. She's the last person in the room to understand it, and everybody is watching her do it.",
    "tookback": "You say it in front of everybody: that he never said so, and that you made it up. Joan doesn't take your head off. She looks at you as if you were a bad check. Then she walks the whole length of the counter, past all nine stools, and says something to Wes that nobody else can hear. He shakes his head, and then he nods.",
    "shut": "Wes still comes on Saturdays. So does Joan. The ten-dollar bill goes down the counter and comes back, and somebody else carries it now. When you sit down in the middle, the talk stops at both ends. It's the first thing they've agreed on since the accident.",
    "kept": "The ten-dollar bill doesn't come down the counter anymore. She lets him pay. \"Thank you, Wes,\" says Joan every Saturday, in the voice that she has for customers. He looks as if he'd been waiting for a letter, and it had come, and it was for somebody else.",
    "salt": "By summer they've got as far as the weather. Then the bowling. Once she takes his toast, without looking, and he stops breathing until she's eaten it. There's something that she doesn't ask, and something that he doesn't say, and it sits there with them, like somebody who was invited.",
    "back": "The next Saturday he's at his end again. She looks at the empty stool, and then at you. She doesn't move back to the door. She stays where she is, in his old place, next to the kitchen, and so he has to go and sit by the window.",
    "oakridge": "You hear about it from the cook. A milk truck was standing across two parking spaces in Oakridge, with the lights on. Wes stood next to her booth with his cap in his hands and couldn't think of anything. \"Sit down,\" said Joan at last. \"You're keeping the light off my eggs.\"",
    "apart": "By summer there are other people on those two stools. They get along fine. Once, in the grocery, you see Joan and Wes reach for the same can of coffee. \"After you,\" says one of them. \"No, please,\" says the other. They could be anybody.",
    "thermos": "He puts it down in front of her, and doesn't say anything. Joan holds it between her knees, and unscrews the lid, and smells it. \"You've been washing it,\" she says. \"With soap. You've ruined it.\" She pours two cups. She pushes one of them along the counter, as far as her arm reaches, and waits for him to come and get it.",
    "lot": "He tells her, standing up, with his cap on. Third floor, second window from the left. Joan puts down her fork. \"That was you,\" she says. \"I thought it was somebody waiting for his wife. I used to wave.\" He says that he knows. He says that he waved back."}
FIXED = ("Wes had asked her, \"Clear?\" Joan had said, \"Go.\" Then she saw her glove, and reached back in for it. Afterward she couldn't remember that, and when she asked him why he hadn't waited, "
         "he told her that he hadn't asked, so that she wouldn't blame herself. He hadn't been drinking. And for two weeks he sat in the hospital parking lot every night. All of that was true before you sat down, in every way this can be played.")
# What followed from the player. Shown in this order, if all of it is remembered.
FOLLOWED = [
    (("?liar",), "You kept Joan's ten dollars, and told Wes that she'd said thanks."), (("?came clean",), "Joan got her ten dollars back."),
    (("?kept lying",), "Joan never believed you about the ten dollars. She didn't say so."),
    (("?laughed",), "You told Wes what she'd said about the toast, although she'd changed her mind. He laughed."),
    (("?road:told",), "You gave Joan his message about the road."), (("?road:kept",), "You kept his message about the road to yourself. Wes noticed."),
    (("?truth",), "You gave Wes time, and he told you what he'd never told anybody."), (("?bag",), "Wes didn't tell you what had happened. He gave you the glove."),
    (("!truth", "!bag"), "Wes didn't tell you what had really happened."),
    (("?word:promised", "?told"), "You gave him your word that you wouldn't tell her, and then you told her."),
    (("?word:promised", "!told"), "You gave him your word, and you didn't tell her."),
    (("!word:promised", "?told"), "You told Joan."), (("?brought it",), "You gave Joan the glove, and she remembered."),
    (("?joan:hint",), "You told Joan that there was more to it."), (("?joan:sober",), "You told Joan that he hadn't been drinking, and she believed you."),
    (("?joan:glove",), "You told Joan about the glove."),
    (("?joan:drunk", "?truth"), "You knew what had happened, and you let Joan think that he'd been drinking. It reached the milk company."),
    (("?joan:drunk", "!truth", "?sober"), "Wes had told you that he hadn't been drinking, and you let Joan think that he had. It reached the milk company."),
    (("?joan:drunk", "!truth", "!sober"), "You didn't know, and you said that he might have been drinking. It reached the milk company."),
    (("?event:crossed",), "She went to him that same night."), (("?event:home",), "She went home with it, and shut the door."),
    (("?event:asks", "!joan:drunk"), "You sent her to ask him again."), (("?event:moved", "!joan:drunk"), "You told her to sit down next to him, and she did."),
    (("?event:gone", "!joan:drunk"), "You told her to let it go, and she did."), (("?event:message", "!joan:drunk"), "You asked Joan what she'd like to hear from him."),
    (("?said done",), "You told Wes that she was done with him. She'd never said that.")]
# And how it was left, by ending.
LEFT = {
    "glove": "Joan remembered, and this time Wes was there.", "saturdays": "They have their Saturdays back.", "slowly": "You told them to take their time, and they did.", "even": "You told him that they were even, and he believed you.",
    "porch": "He didn't leave her alone with it a second time.", "truth": "Joan is alone with it.", "said": "Wes told her himself.",
    "cornered": "Wes told her because you said that you would.", "aloud": "Joan heard it at the same time as everybody else.", "tookback": "You took it back in front of everybody.",
    "shut": "Neither of them gives you anything to carry anymore.", "kept": "Joan still doesn't know.", "salt": "Joan still doesn't know. They sit next to each other.",
    "back": "Joan still doesn't know, and he's afraid to sit next to her.", "oakridge": "Joan still doesn't know. But he drove after her.",
    "apart": "Joan still doesn't know, and nobody's asking.", "thermos": "Joan still doesn't know what she said that day. She has her thermos back.", "lot": "Joan knows that he came. She doesn't know what she said that day."}
