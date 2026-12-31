"""Extra features 291 to 324: help with writing. check() finds problems in a text, for the chat and for the Writing page.
It's made of rules, not AI: it runs at once, says why, and would rather miss a mistake than mark something that's right.
Sounds come from the CMU Pronouncing Dictionary, and synonyms from WordNet 3.0 (see NOTICE.txt)."""
import collections
import difflib
import functools
import gzip
import json
import math
import os
import re
import zlib

from puzzles import words
from workshop import I, f, g, say

S = re.S
HERE = os.path.dirname(os.path.abspath(__file__))


@functools.lru_cache(maxsize=1)
def language():
    with gzip.open(os.path.join(HERE, "language.gz"), "rt", encoding="utf-8") as f_:
        return json.load(f_)


# ---------------------------------------------------------------- spelling
WRONG = dict(x.split(":") for x in """recieve:receive recieved:received beleive:believe belive:believe acheive:achieve wierd:weird freind:friend freinds:friends seperate:separate seperately:separately definately:definitely definatly:definitely defiantly_:definitely occured:occurred occuring:occurring occurence:occurrence untill:until tommorow:tomorrow tommorrow:tomorrow tomorow:tomorrow neccessary:necessary necesary:necessary accomodate:accommodate adress:address begining:beginning calender:calendar collegue:colleague comming:coming commitee:committee concious:conscious dissapear:disappear dissapoint:disappoint embarass:embarrass enviroment:environment exagerate:exaggerate existance:existence experiance:experience finaly:finally foriegn:foreign fourty:forty goverment:government grammer:grammar garantee:guarantee gaurd:guard happend:happened harrass:harass hieght:height heighth:height immediatly:immediately independant:independent intresting:interesting knowlege:knowledge libary:library lisence:license maintainance:maintenance millenium:millennium mispell:misspell noticable:noticeable ocasion:occasion occassion:occasion parrallel:parallel peice:piece peices:pieces percieve:perceive persistant:persistent posession:possession prefered:preferred priviledge:privilege privelege:privilege probaly:probably probly:probably pronounciation:pronunciation publically:publicly realy:really reccomend:recommend recomend:recommend refered:referred religous:religious repitition:repetition resturant:restaurant rythm:rhythm saftey:safety schedual:schedule sieze:seize similiar:similar sincerly:sincerely speach:speech strenght:strength succesful:successful successfull:successful suprise:surprise suprised:surprised teh:the hte:the thier:their themselfs:themselves therefor_:therefore thru_:through tounge:tongue truely:truly twelth:twelfth tyrany:tyranny unforseen:unforeseen unfortunatly:unfortunately usefull:useful vaccum:vacuum vegtable:vegetable visable:visible wether_:whether wich:which writting:writing writen:written becuase:because becasue:because beacuse:because becuse:because alot:a_lot infact:in_fact aswell:as_well incase:in_case atleast:at_least eachother:each_other noone:no_one basicly:basically completly:completely differant:different diffrent:different arguement:argument buisness:business bussiness:business catagory:category cemetary:cemetery definate:definite desparate:desperate dilema:dilemma equiptment:equipment excercise:exercise familar:familiar febuary:February wednsday:Wednesday wensday:Wednesday interupt:interrupt judgement_:judgment knowledgable:knowledgeable labratory:laboratory liason:liaison lightening_:lightning medeval:medieval mischievious:mischievous neice:niece ninty:ninety paralel:parallel politican:politician posible:possible questionaire:questionnaire recieving:receiving relevent:relevant sargent:sergeant sentance:sentence sence_:sense shoud:should soilder:soldier stoped:stopped studing:studying temperture:temperature threshhold:threshold tommorows:tomorrow's tring:trying useing:using usualy:usually whereever:wherever wont_:won't yeild:yield abd:and nad:and adn:and waht:what taht:that jsut:just knwo:know liek:like mkae:make smae:same thna:than tiem:time whihc:which wrod:word yuo:you""".split() if "_:" not in x)
WRONG = {k: v.replace("_", " ") for k, v in WRONG.items()}
APOS = dict(x.split(":") for x in "dont:don't doesnt:doesn't didnt:didn't cant:can't couldnt:couldn't wouldnt:wouldn't shouldnt:shouldn't isnt:isn't arent:aren't wasnt:wasn't werent:weren't hasnt:hasn't havent:haven't hadnt:hadn't wont:won't im:I'm ive:I've youre:you're youve:you've theyre:they're theyve:they've weve:we've thats:that's whats:what's heres:here's theres:there's hes:he's shes:she's couldve:could've shouldve:should've wouldve:would've youll:you'll theyll:they'll itll:it'll".split())
KNOWN = set("""app apps blog blogs blogger email emails emailed internet online offline website websites webpage wifi smartphone smartphones laptop laptops usb led leds arduino raspberry servo servos microcontroller microcontrollers firmware filament prototyping breadboard breadboards robotics chatbot chatbots podcast podcasts selfie selfies emoji emojis google youtube youtuber youtubers tiktok instagram github python javascript html css json url urls pdf pdfs video videos gamer gamers gaming streamer streaming screenshot screenshots username usernames login logins signup dropdown touchscreen dataset datasets backend frontend codebase plugin plugins config bluetooth gigabyte gigabytes megabyte megabytes kilobyte malware spam wiki wikipedia hashtag hashtags influencer influencers vlog vlogs ebook ebooks crowdfunding cryptocurrency bitcoin blockchain cybersecurity autocorrect autocomplete tutoring okay ok yeah lol hmm yay wow anime manga pizza taco tacos sushi ramen boba covid vape vegan vegans multitasking multitask mindset mindsets
workspace timeline timelines lifestyle lifestyles healthcare standalone checkbox checkboxes homepage toolbar barcode mah kwh rgb lidar gps cpu gpu ram ssd lipo pcb pcbs cad stl gcode pwm adc quadcopter hexapod gearbox gearboxes heatsink actuator actuators multimeter potentiometer potentiometers soldering onboarding upvote downvote unboxing livestream webcam webcams headset headsets motherboard motherboards ultrasonic infrared colour colours favourite favourites centre centres metre metres litre litres theatre grey organise organised organising realise realised apologise analyse analysed travelling cancelled labelled modelling defence licence programme programmes catalogue dialogue behaviour neighbour neighbours flavour humour honour labour rumour savings""".split())
LETTERS = "abcdefghijklmnopqrstuvwxyz"


@functools.lru_cache(maxsize=1)
def quiet():
    return frozenset(language()["quiet"])


@functools.lru_cache(maxsize=4000)
def suggest(w):
    """Words one slip away, the likeliest first: swapped letters, then a missing or doubled one."""
    common = set(words()[0]) | KNOWN
    cut = [(w[:i], w[i:]) for i in range(len(w) + 1)]
    ways = [[a + b[1] + b[0] + b[2:] for a, b in cut if len(b) > 1], [a + b[1:] for a, b in cut if len(b) > 1 and (a[-1:] == b[0] or b[0] == b[1])], [a + c + b for a, b in cut for c in LETTERS if c in (a[-1:], b[:1])],
            [a + c + b for a, b in cut for c in LETTERS], [a + b[1:] for a, b in cut if b], [a + c + b[1:] for a, b in cut if b for c in LETTERS]]
    out = []
    for k, way in enumerate(ways):
        if k == 3 and out and len(w) > 5:                        # (a swapped or missing double letter is almost always it)
            break
        out += sorted({x for x in way if x in common and x not in out and x != w and (x[0] == w[0] or len(w) > 6)})
    return out[:4]


def right(w):
    w = w.lower().replace("\u2019", "'")
    all_ = words()[1]
    if zlib.crc32(w.encode()) in quiet():                        # (rude words are spelled right too. They just never get suggested)
        return True
    if w in all_ or w in KNOWN or len(w) < 4 and w not in WRONG:
        return True
    if "'" in w:
        a, _, b = w.partition("'")
        return b in ("s", "t", "re", "ve", "ll", "d", "m", "") and (a in all_ or a in KNOWN or a + "'" + b in APOS.values() or len(a) < 3) or w in APOS.values()
    return any(w.endswith(e) and (w[:-len(e)] in KNOWN or w[:-len(e)] in all_) for e in ("s", "ing", "ed", "er", "ers", "ly", "ness", "less")) or any(w.startswith(p) and w[len(p):] in all_ for p in ("re", "un", "non", "pre", "over", "anti", "micro", "multi", "super", "self", "co", "auto", "nano"))


# ---------------------------------------------------------------- grammar and punctuation: (pattern, title, why, what to put there or None)
keepcap = lambda old, new: new[0].upper() + new[1:] if old[:1].isupper() and new[:1].islower() else new
IRREG = "been written seen done made taken given known shown found built held kept left lost sent told thought brought bought caught taught chosen broken driven eaten fallen forgotten frozen gotten hidden ridden spoken stolen thrown worn torn drawn grown flown blown sung begun put set cut hit hurt read led met paid sold won understood stuck struck shot spent".split()
RULES = [
    (r"\b(\w+)(\s+)\1\b(?!['\u2019-])", "The same word twice", "Take one out", lambda m: m[1] if m[1].lower() not in ("had", "that", "bye", "very", "really", "so", "no", "ha", "blah", "knock", "is", "do", "you", "her", "tut", "hear", "there", "well", "now", "come") and not m[1].isdigit() and "\n" not in m[2] else None),
    (r"\b(could|should|would|must|might)\s+of\b(?!\s+course)", "\"of\" should be \"have\"", "It sounds like *of*, but it's short for *have*", lambda m: m[1] + " have"),
    (r"\b(their)\s+(is|are|was|were|isn't|aren't|wasn't|weren't)\b", "their / there", "*Their* means it belongs to them. *There* is for a place, or *there is*", lambda m: keepcap(m[1], "there") + " " + m[2]),
    (r"\b(there|their)\s+(going to|not going|trying to|coming to|doing|making|playing|getting|working on|looking for|always|never)\b(?!\s+(?:is|was))", "they're", "*They're* is short for *they are*", lambda m: keepcap(m[1], "they're") + " " + m[2]),
    (r"\b(your)\s+(welcome|going to|not|doing|making|getting|the (?:best|one|worst|only)|an?|so|too|very|really|being|trying)\b(?!-)", "your / you're", "*You're* is short for *you are*. *Your* means it belongs to you", lambda m: keepcap(m[1], "you're") + " " + m[2]),
    (r"\b(you're)\s+(own|name|house|phone|computer|car|dog|cat|friend|friends|mom|dad|parents|family|robot|code|idea|ideas|work|homework|project|turn|book|teacher|school|life|job|email|password)\b", "you're / your", "*Your* means it belongs to you. *You're* is short for *you are*", lambda m: keepcap(m[1], "your") + " " + m[2]),
    (r"\b(its)\s+(an?|the|been|not (?:a|the|my|your|just|like|even|that|fair|good|right|working|hard|easy|true|too|so|going|always)|going to|really|too|so|just|always|never|because|also|only|important|possible|hard|easy|time to|like)\b(?!-)", "its / it's", "*It's* is short for *it is* or *it has*", lambda m: keepcap(m[1], "it's") + " " + m[2]),
    (r"\b(it's)\s+(own|name|color|size|way|place|purpose|battery|wheels?|motors?|legs?|tail|head|body|job|owner|parts?|surface|weight|shape)\b(?!\s+(?:is|was))", "it's / its", "*Its* means it belongs to it, with no apostrophe", lambda m: keepcap(m[1], "its") + " " + m[2]),
    (r"\b(more|less|better|worse|bigger|smaller|faster|slower|higher|lower|older|younger|longer|shorter|stronger|weaker|rather|greater|fewer|easier|harder|cheaper|earlier|other|taller|smarter|heavier|lighter|closer|later|hotter|colder|warmer|cooler|richer|nicer|brighter|louder|quieter|wider|deeper|newer|safer|simpler|stricter|thicker|thinner|funnier|happier|busier)\s+then\b(?!\s*[,.])", "then / than", "*Than* compares two things. *Then* is about time", lambda m: m[1] + " than"),
    (r"\b(to|will|going to|might|could|can|don't|didn't|not|would)\s+loose\s+(the|my|your|his|her|our|their|it|a|this|that|weight|money|time|points?|control)\b", "loose / lose", "*Lose* is the opposite of win or find. *Loose* means not tight", lambda m: m[1] + " lose " + m[2]),
    (r"\b(its|it's)\s+to\s+(big|small|hot|cold|late|early|long|short|slow|expensive|hard|loud|heavy|old|young|high|far|dark|bad|easy)\b(?=\s*(?:[.,!?]|(?:to|for|now|today|already|here|outside|inside|and|but|so)\b|$))", "too, not to", "*Too* means more than enough, and *it's* is short for *it is*", lambda m: "%s too %s" % (keepcap(m[1], "it's"), m[2])),
    (r"\b(have|has|had|have already|has already|having|'ve|\u2019ve)\s+(went|saw|did|ate|wrote|broke|took|gave|drove|came|began|drank|ran|sang|swam|knew|grew|threw|flew|spoke|stole|chose|froze|forgot|rode|wore|fell)\b", "The form after have", "After *have*, use the other past form, like *have gone*", lambda m: "%s %s" % (m[1], {"went": "gone", "saw": "seen", "did": "done", "ate": "eaten", "wrote": "written", "broke": "broken", "took": "taken", "gave": "given", "drove": "driven", "came": "come", "began": "begun", "drank": "drunk", "ran": "run", "sang": "sung", "swam": "swum", "knew": "known", "grew": "grown", "threw": "thrown", "flew": "flown", "spoke": "spoken", "stole": "stolen", "chose": "chosen", "froze": "frozen", "forgot": "forgotten", "rode": "ridden", "wore": "worn", "fell": "fallen"}[m[2].lower()])),
    (r"(?:(?<=^)|(?<=[.!?]\s)|(?<=\band\s)|(?<=\bbut\s)|(?<=\bbecause\s))(he|she|it)\s+have\b", "have / has", "With *he*, *she* and *it*, use *has*", lambda m: m[1] + " has"),
    (r"\b(going|went|go|goes|come|came|want|wants|wanted|need|needs|needed|listen|talk|talked|next|used|able|have|has|had)\s+too\s+(the|a|an|my|your|his|her|our|their|school|be|go|get|see|make|do|find|build|use|learn|play|work|help|say)\b", "too / to", "*Too* means also, or more than enough. Here it's *to*", lambda m: "%s to %s" % (m[1], m[2])),
    (r"\b(your)\s+(right|wrong)(?=\s*[.,!?]|$)", "your / you're", "*You're* is short for *you are*", lambda m: keepcap(m[1], "you're") + " " + m[2]),
    (r"\b(can|could|can't|couldn't|did|didn't)((?:\s+(?:you|I|he|she|they|we))?)\s+here\s+(me|you|him|them|it|us)\b", "here / hear", "You *hear* with your *ear*. *Here* is a place", lambda m: "%s%s hear %s" % (m[1], m[2], m[3])),
    (r"\b(principle)\s+of\s+(my|our|the|his|her|your)\s+(\w+ )?school\b", "principle / principal", "The *principal* runs a school. A *principle* is a rule", lambda m: m[0].replace(m[1], keepcap(m[1], "principal"), 1)),
    (r"\b(is|are|was|were|have|has|had|got|way|far|ate|made|spent|with|be|took|not)\s+to\s+(much|many)\b", "to / too", "*Too* means more than enough", lambda m: "%s too %s" % (m[1], m[2])),
    (r"\b(is|was|are|were|it's|be)\s+to\s+(big|small|hot|cold|late|early|long|short|slow|expensive|hard|loud|heavy|old|young|high|tired|far)\b", "to / too", "*Too* means more than enough", lambda m: "%s too %s" % (m[1], m[2])),
    (r"\b(an|the|any|no|big|bad|good|positive|negative|huge|little|great|side)\s+affect(s?)\b(?!\s+(?:the|my|your|our|how|people|us|you|it))", "affect / effect", "The thing is an *effect*. To change something is to *affect* it", lambda m: "%s effect%s" % (m[1], m[2])),
    (r"\b(will|can|could|does|doesn't|did|didn't|may|might|to|not|would)\s+effect\s+(the|my|your|our|how|people|us|you|it|his|her|their)\b", "effect / affect", "To change something is to *affect* it. *Effect* is the thing that happens", lambda m: "%s affect %s" % (m[1], m[2])),
    (r"\b([Hh]e|[Ss]he|[Ii]t|[Tt]his|[Tt]hat)\s+don't\b", "don't / doesn't", "With *he*, *she* and *it*, use *doesn't*", lambda m: m[1] + " doesn't"),
    (r"\b(they|we|you)\s+was\b", "was / were", "With *they*, *we* and *you*, use *were*", lambda m: m[1] + " were"),
    (r"\b(I|we|they|he|she|you)\s+(seen|done)\s+(the|a|an|it|my|him|her|them|that|this)\b", "seen / saw", "Use *saw* and *did*, or put *have* in front", lambda m: "%s %s %s" % (m[1], {"seen": "saw", "done": "did"}[m[2].lower()], m[3])),
    (r"(?:(?<=^)|(?<=[.!?]\s)|(?<=\n))[Mm]e and (my \w+|[A-Z]\w+)\s+(?=(?:am|are|was|were|went|had|have|made|built|played|want|like|will|can|did|got|love)\b)", "Me and ...", "Before a verb it's *... and I*", lambda m: "%s and I " % (m[1][0].upper() + m[1][1:])),
    (r"(?:(?<=^)|(?<=[.!?]\s)|(?<=\n)|(?<=\band\s)|(?<=\bso\s)|(?<=\bthen\s)|(?<=,\s))lets\s+(?=(?:go|see|make|do|try|get|start|play|look|say|build|take|talk|eat)\b(?!\s+of\b))", "lets / let's", "*Let's* is short for *let us*", lambda m: keepcap(m[0], "let's ")),
    (r"\bcould care less\b", "could care less", "If you don't care at all, you *couldn't* care less", lambda m: "couldn't care less"),
    (r"\b(\w+)\s+everyday(?=[.!?,])", "everyday / every day", "*Every day* is how often. *Everyday* means normal, like *everyday clothes*", lambda m: m[1] + " every day" if m[1].lower() not in ("an", "the", "a", "my", "your") else None),
    (r"\b(who's)\s+(\w+)\s+(?:is|are) (?:this|that|it|these)\b", "who's / whose", "*Whose* asks who owns it", lambda m: m[0].replace(m[1], keepcap(m[1], "whose"), 1)),
    (r"(?<![\w.'\u2019-])i(?=(?:'(?:m|ve|ll|d)|\u2019(?:m|ve|ll|d))?(?:\s+(?!\.)|[,.!?]|$))(?!\.e)(?!\))", "Capital I", "*I* is always a capital letter", lambda m: "I"),
    (r"(?<![\w-])(monday|tuesday|wednesday|thursday|friday|saturday|sunday|january|february|april|june|july|september|october|november|december|english|spanish|french|american|christmas|halloween|thanksgiving)\b", "Needs a capital", "Names of days, months, languages and holidays start with a capital", lambda m: m[1].capitalize()),
    (r"(?<=[A-Za-z0-9])[ \t]+(?=[,;:!?.](?:\s|$))", "Space before a mark", "The mark goes right after the word", lambda m: ""),
    (r"(?<=[a-z]),(?=[A-Za-z])", "No space after the comma", "Put one space after a comma", lambda m: ", "),
    (r"(?<=[a-z]{2})([.!?])(?=[A-Z][a-z])", "No space after the sentence", "Put one space between sentences", lambda m: m[1] + " "),
    (r"(?<=\S)  +(?=\S)", "Extra spaces", "One space is enough", lambda m: " "),
    (r"([!?])\1+", "Too many marks", "One is enough", lambda m: m[1]),
    (r",{2,}", "Two commas", "One is enough", lambda m: ","),
]
WORDY = dict(x.split("=") for x in "in order to=to|due to the fact that=because|at this point in time=now|at the present time=now|in the event that=if|for the purpose of=for|has the ability to=can|have the ability to=can|is able to=can|are able to=can|in spite of the fact that=although|despite the fact that=although|a large number of=many|a majority of=most|the majority of=most|in the near future=soon|on a daily basis=daily|on a regular basis=regularly|with regard to=about|in regards to=about|with respect to=about|make a decision=decide|made a decision=decided|come to the conclusion=conclude|came to the conclusion=concluded|give consideration to=consider|in close proximity to=near|each and every=every|first and foremost=first|the reason why is that=because|until such time as=until|it is important to note that=|it should be noted that=|as a matter of fact=in fact|a total of=|completely finished=finished|end result=result|final outcome=outcome|free gift=gift|past history=history|future plans=plans|unexpected surprise=surprise|added bonus=bonus|advance planning=planning|close proximity=closeness|return back=return|repeat again=repeat|refer back=refer|combine together=combine|join together=join|very unique=unique|absolutely essential=essential|basic fundamentals=basics|whether or not=whether|in my opinion, i think=I think|the fact that=that".split("|"))
WEAK = "very|really|quite|basically|actually|literally|totally|kind of|sort of|pretty much|a lot|stuff|things|just"
CLICHE = "at the end of the day|think outside the box|only time will tell|in this day and age|easier said than done|last but not least|better late than never|avoid it like the plague|crystal clear|the calm before the storm|needle in a haystack|low-hanging fruit|hit the nail on the head|since the dawn of time|in today's society|needless to say|every cloud has a silver lining|actions speak louder than words|piece of cake|blood, sweat,? and tears"
UK = dict(x.split(":") for x in "color:colour colors:colours colored:coloured colorful:colourful favorite:favourite favorites:favourites center:centre centers:centres centered:centred meter:metre meters:metres liter:litre liters:litres theater:theatre theaters:theatres fiber:fibre gray:grey organize:organise organized:organised organizing:organising organization:organisation realize:realise realized:realised realizing:realising recognize:recognise recognized:recognised apologize:apologise analyze:analyse analyzed:analysed analyzing:analysing traveling:travelling traveled:travelled traveler:traveller canceled:cancelled canceling:cancelling labeled:labelled modeling:modelling modeled:modelled defense:defence offense:offence catalog:catalogue dialog:dialogue behavior:behaviour behaviors:behaviours neighbor:neighbour neighbors:neighbours neighborhood:neighbourhood flavor:flavour flavors:flavours humor:humour honor:honour honored:honoured labor:labour rumor:rumour savior:saviour aluminum:aluminium airplane:aeroplane airplanes:aeroplanes jewelry:jewellery mom:mum mold:mould plow:plough tire:tyre tires:tyres pajamas:pyjamas skeptical:sceptical fulfill:fulfil enroll:enrol specialty:speciality math:maths memorize:memorise emphasize:emphasise summarize:summarise customize:customise minimize:minimise maximize:maximise armor:armour harbor:harbour vapor:vapour odor:odour".split())
US = {v: k for k, v in UK.items()}


def pieces(t):
    """Every sentence as (start, end). "Mr. Lee" and "3.5" don't end one."""
    out, a = [], 0
    for m in re.finditer(r"[.!?\u2026]+[\"'\u201d\u2019)\]]*(?=\s|$)|\n\s*\n|\n(?=\s*[-*\u2022#\d])", t):
        before = t[a:m.start()]
        if t[m.start()] == "." and re.search(r"(?:\b(?:Mr|Mrs|Ms|Dr|Prof|St|vs|etc|e\.g|i\.e|No|Fig|approx|Jr|Sr|Inc|U\.S)|\b[A-Z])$", before) and re.match(r"\s*\S", t[m.end():]) and not (before.endswith("etc") and re.match(r"\s+[A-Z]", t[m.end():])):
            continue
        out.append((a, m.end()))
        a = m.end()
    out.append((a, len(t)))
    fixed = []
    for a, b in out:
        s = t[a:b]
        if re.search(r"\w", s):
            fixed.append((a + len(s) - len(s.lstrip()), b - len(s) + len(s.rstrip())))
    return fixed


WORD = re.compile(r"[A-Za-z]+(?:['\u2019][A-Za-z]+)*")


def vowel(w):
    """Does it start with a vowel sound? None if that isn't known."""
    p = language()["sounds"].get(w.lower())
    return p[0] in "AEIOU" and p[1] in "AEIOUHYWR" and p.split()[0].rstrip("012") in ("AA", "AE", "AH", "AO", "AW", "AY", "EH", "ER", "EY", "IH", "IY", "OW", "OY", "UH", "UW") if p else None


def last_word(t):
    m = re.search(r"([A-Za-z'\u2019-]+)\W*$", t)
    return re.split(r"[-'\u2019]", m[1])[0].lower() if m else ""


def check(t, style=True):
    """Every problem, in order: {"at", "end", "kind": fix, spelling or style, "title", "why", "to": [what to put there]}"""
    out = []
    add = lambda a, b, kind, title, why, to=(): out.append({"at": a, "end": b, "kind": kind, "title": title, "why": why, "to": list(to)})
    skip = [m.span() for m in re.finditer(r"```.*?```|`[^`\n]+`|https?://\S+|\b[\w.+-]+@[\w-]+\.\w+|\b\w+\.(?:com|org|net|py|ino|js|html|txt|pdf|io)\b", t, S)]
    inside = lambda a, b: any(x < b and a < y for x, y in skip)
    for rx, title, why, fix in RULES:
        for m in re.finditer(rx, t, 0 if "[A-Z]" in rx or "(?<![\\w." in rx or "monday" in rx or "[Hh]e" in rx else I):
            to = fix(m)
            if to is not None and not inside(*m.span()):
                add(m.start(), m.end(), "fix", title, why, [to])
    all_, sent = words()[1], pieces(t)
    starts = {a for a, _ in sent}
    for m in WORD.finditer(t):
        w, low = m[0], m[0].lower().replace("\u2019", "'")
        if inside(*m.span()) or m.start() and t[m.start() - 1] in "@#/_\\" or t[m.end():m.end() + 1] in ("_", "@"):
            continue
        if low in WRONG and low not in all_ and (w.islower() or m.start() in starts):
            add(m.start(), m.end(), "spelling", "Spelling", "It's written *%s*" % WRONG[low], [keepcap(w, WRONG[low])])
        elif low in APOS and (low not in all_ or low in ("wont", "cant")) and not (w.isupper() and len(w) < 4):
            add(m.start(), m.end(), "fix", "Missing apostrophe", "It's short for two words", [keepcap(w, APOS[low])])
        elif not right(w) and w.islower() and "'" not in low:
            s = suggest(low)
            if s:
                add(m.start(), m.end(), "spelling", "Is this spelled right?", "It isn't in my word list", [keepcap(w, x) for x in s[:3]])
        if low in ("a", "an") and (w.islower() or m.start() in starts):
            n = re.match(r"\s+([A-Za-z]+)\b(?!')", t[m.end():])
            if n and (n[1].islower() or n[1].istitle() and len(n[1]) > 1):
                v = vowel(n[1])
                if v is not None and v != (low == "an") and not (n[1].lower() in ("historic", "historical", "herb", "herbs", "honor", "hour", "heir", "honest") and low == "an"):
                    add(m.start(), m.end(), "fix", "a / an", "*An* goes before a vowel **sound**: an hour, but a unicorn", [keepcap(w, "an" if v else "a")])
    for a, b in sent:
        s = t[a:b]
        if re.match(r"[a-z]", s) and not re.match(r"(?:https?:|www\.|\w+[._/]\w|iPhone|iPad|eBay)", s) and not inside(a, a + 1) and not re.search(r"(?:^|[\s(])(?:\w{1,2}|[\w-]*\.\w+|[\d-]+\s*\w{1,4})\.\s+$", t[:a]) and (a == 0 or last_word(t[:a]) in all_ or not last_word(t[:a])) and (a == 0 or re.search(r"[.!?]\)?\s+$|\n\s*\n\s*$", t[:a])) and len(sent) > 1:
            add(a, a + 1, "fix", "Capital letter", "A sentence starts with a capital", [s[0].upper()])
    if len(sent) > 1 and re.search(r"[A-Za-z0-9]$", t.rstrip()) and re.search(r"[.!?]", t) and len(t[sent[-1][0]:].split()) > 3:
        e = len(t.rstrip())
        w = re.search(r"\S+$", t[:e])
        add(w.start(), e, "fix", "No mark at the end", "End the last sentence with . ! or ?", [w[0] + "."])
    elif len(sent) == 1 and re.match(r"(?:where|what|why|how|who|when)\s+(?:is|are|do|does|did|can|will|was|were|should|would)\s+\S+\s+\S+", t.strip(), I) and re.search(r"[A-Za-z0-9]$", t.rstrip()) and "\n" not in t.strip():
        e = len(t.rstrip())
        w = re.search(r"\S+$", t[:e])
        add(w.start(), e, "fix", "No question mark", "A question ends with ?", [w[0] + "?"])
    for a, b, name in (("(", ")", "bracket"), ("\u201c", "\u201d", "quote")):
        if t.count(a) > t.count(b):
            at = t.rfind(a)
            add(at, at + 1, "fix", "Never closed", "This %s has no partner" % name)
    if style:
        add_style(t, sent, add, inside)
    rank = {"fix": 0, "spelling": 1, "style": 2}
    done = []
    for x in sorted(out, key=lambda x: (rank[x["kind"]], x["at"], -(x["end"] - x["at"]))):
        if not any(y["at"] < x["end"] and x["at"] < y["end"] for y in done if not (x["kind"] == "style" and x["end"] - x["at"] > 60)):
            done.append(x)
    return sorted(done, key=lambda x: (x["at"], x["end"]))


def add_style(t, sent, add, inside):
    for a, b in sent:
        n = len(WORD.findall(t[a:b]))
        if n > 30:
            add(a, b, "style", "Long sentence", "%d words. Try splitting it in two: most good sentences have under 25" % n)
    for m in re.finditer(r"\b(am|is|are|was|were|be|been|being)\s+(?:(?:\w+ly|not|also|then|often|still|already)\s+)?(\w+ed|%s)\b(\s+by\b)?" % "|".join(IRREG), t, I):
        if m[2].lower() not in ("red", "bed", "need", "speed", "tired", "excited", "interested", "bored", "scared", "worried", "surprised", "pleased", "married", "used", "supposed", "allowed", "advanced", "limited", "indeed", "seed", "feed", "left", "lost", "gotten", "hundred", "sacred", "naked", "stuck", "set", "read", "done", "sophisticated", "talented", "experienced", "complicated", "detailed", "crowded", "relaxed", "confused", "embarrassed", "amazed", "involved", "concerned", "skilled", "hurt") or m[3]:
            add(m.start(), m.end(), "style", "Passive", "It doesn't say who does it first. *Sam threw the ball* is stronger than *the ball was thrown by Sam*. It's fine if who did it doesn't matter")
    for k, v in WORDY.items():
        for m in re.finditer(r"\b%s\b%s" % (re.escape(k), r"\s+" if not v else ""), t, I):
            if k == "the fact that" and re.search(r"(?:due to|spite of|despite)\s+$", t[:m.start()], I):
                continue
            to = keepcap(m[0], v) if v else ""
            if not v and m[0][0].isupper():
                n = re.match(r"\w", t[m.end():])
                add(m.start(), m.end() + 1, "style", "Wordy", "You can leave this out", [n[0].upper()]) if n else None
            else:
                add(m.start(), m.end(), "style", "Wordy", "Say it shorter" if v else "You can leave this out", [to])
    for m in re.finditer(r"\b(?:%s)\b" % WEAK, t, I):
        if not re.match(r"\s+(?:like|as)\b", t[m.end():]) or m[0].lower() != "just":
            add(m.start(), m.end(), "style", "Weak word", "It often says nothing. Take it out, or pick a stronger word")
    for m in re.finditer(r"\b(?:%s)\b" % CLICHE, t, I):
        add(m.start(), m.end(), "style", "Clich\u00e9", "Everyone has read this many times. Say it your own way")
    first = [(a, (WORD.search(t[a:b]) or [""])[0]) for a, b in sent]
    k = 0
    while k + 2 < len(first):
        w = first[k][1].lower()
        n = k
        while n < len(first) and first[n][1].lower() == w:
            n += 1
        if w and n - k > 2:
            a = first[n - 1][0]
            add(a, a + len(w), "style", "Same start", "%d sentences in a row start with *%s*" % (n - k, first[k][1]))
        k = max(n, k + 1)
    seen = collections.defaultdict(list)
    for i, m in enumerate(WORD.finditer(t)):
        w = m[0].lower()
        if len(w) > 4 and w not in STOP and m[0].islower() and not inside(*m.span()):
            seen[w].append((i, m.span()))
    for w, l in seen.items():
        for x in range(len(l) - 2):
            if l[x + 2][0] - l[x][0] < 45:
                add(*l[x + 2][1], "style", "Repeated word", "*%s* is here 3 times close together" % w, alike(w)[:3])
                break
    uk, us = [m for m in WORD.finditer(t) if m[0].lower() in US], [m for m in WORD.finditer(t) if m[0].lower() in UK and m[0].lower() not in ("meter", "meters", "tire", "tires", "mold", "catalog", "math", "mom")]
    if uk and us:
        less, to, name = (uk, US, "American") if len(uk) <= len(us) else (us, UK, "British")
        for m in less:
            add(m.start(), m.end(), "style", "Two kinds of English", "The rest is %s spelling" % name, [keepcap(m[0], to[m[0].lower()])])


STOP = set("about above after again against because before being below between could doing during every first from further having hers herself himself itself might more most myself never often other others ourselves should since some still such than that their theirs them themselves then there these they thing this those through together under until upon using very want wants were what when where which while whose will with without would yourself yourselves always another around people really maybe second third think right going there's they're".split())


def alike(w):
    out = []
    for _, _, s, _, _ in language()["like"].get(w, []):
        out += [x for x in s if x not in out and " " not in x]
    c = set(words()[0])
    return sorted(out, key=lambda x: x not in c)


def fix_all(t, issues=None):
    """The text with everything put right that has one clear answer."""
    for x in sorted(issues if issues is not None else check(t, False), key=lambda x: -x["at"]):
        if x["kind"] != "style" and len(x["to"]) and (x["kind"] == "fix" or len(x["to"]) == 1):
            t = t[:x["at"]] + x["to"][0] + t[x["end"]:]
    return t


def fix_fully(t, only=lambda x: True):
    """Fixing one mistake can show another one ("should of went"). Gives the new text, and everything that was fixed."""
    done = []
    for _ in range(4):
        x = [i for i in check(t, False) if only(i)]
        new = fix_all(t, x)
        done += [(t[i["at"]:i["end"]], i) for i in x]
        if new == t:
            break
        t = new
    return t, done


def syllables(w):
    p = language()["sounds"].get(w.lower().replace("\u2019", "'"))
    if p:
        return len(re.findall(r"\d", p))
    import school
    return school.syllables(w)


def numbers(t):
    w, s = WORD.findall(t), pieces(t)
    n = len(re.findall(r"\S*\w\S*", t))
    syl = sum(map(syllables, w))
    grade = 0.39 * len(w) / max(1, len(s)) + 11.8 * syl / max(1, len(w)) - 15.59 if len(w) > 7 else None
    return {"words": n, "letters": len(t), "nospaces": len(re.sub(r"\s", "", t)), "sentences": len(s), "paragraphs": len([p for p in re.split(r"\n\s*\n|\n", t) if p.strip()]), "read": n / 230, "speak": n / 140, "grade": None if grade is None else round(max(0, grade), 1), "lengths": [len(WORD.findall(t[a:b])) for a, b in s][:400], "different": len({x.lower() for x in w})}


# ---------------------------------------------------------------- in the chat
def body(q, rx):
    """The text after a command: in a block, after a colon, or on the next lines."""
    b = re.match(r"^([^`]{3,160}?)\s*:?\s*```\w*\n?(.*?)```\s*$", q, S)
    if b:
        return b[2].strip("\n") if re.search(rx, b[1], I) else None
    m = re.match(r"^([^:\n]{3,120}?):\s*(.+)$", q, S) or re.match(r"^([^\n]{3,120})\n+(.+)$", q, S)
    return m[2].strip() if m and re.search(rx, m[1], I) else None


def quoted(t):
    if "```" in t:
        raise ValueError
    return "```text\n%s\n```" % t


def proof(q):
    t = body(q, r"^(?:please\s+|can you\s+)?(?:check|proofread|correct|fix|look over|edit)\s+(?:the\s+)?(?:(?:grammar|spelling|writing|punctuation|mistakes)\s*(?:and|,|&)?\s*)*(?:in|of|on|for)?\s*(?:my|this|the|these)?\s*(?:essay|writing|text|sentence|sentences|paragraph|email|letter|story|grammar|spelling|punctuation|draft|homework|speech|report|mistakes)?\s*(?:for (?:me|mistakes|grammar|spelling(?: mistakes)?))?$")
    if not t or not re.search(r"[A-Za-z]{2}.*\s", t, S) or re.search(r"[{};]\s*$|^\s*(?:def|import|#include)\b", t, re.M) or re.match(r"^\s*(?:check|fix|correct|look over|edit)\s+(?:this|these)?\s*:", q, I) and len(t.split()) < 3:
        return None
    only = bool(re.search(r"^\W*(?:please\s+)?(?:check|fix|correct)\s+(?:my\s+|the\s+)?spelling\b", q, I)) and not re.search(r"grammar", q.split(":")[0], I)
    x = [] if only else check(t)
    good, must = fix_fully(t, lambda i: not only or i["kind"] == "spelling")
    n = numbers(t)
    out = []
    if must:
        out.append("**With the mistakes fixed:**\n\n%s" % (quoted(good) if "\n" in good else "> " + good))
        row = lambda old, i: "- **%s**%s: %s" % (old.strip() or "(a space)", " \u2192 **%s**" % " or ".join(i["to"]) if i["to"] and i["to"][0].strip() else "", i["why"])
        out.append("\n".join(list(dict.fromkeys(row(*i) for i in must))[:25]))
    else:
        out.append("**I found no mistakes.**")
    style = [i for i in x if i["kind"] == "style"]
    if style and not only:
        out.append("**To make it stronger** (these aren't mistakes):\n\n" + "\n".join(dict.fromkeys("- **%s**: %s%s" % (i["title"], "*%s*" % re.sub(r"\s+", " ", (lambda s: s if len(s) < 60 else s[:57] + "...")(t[i["at"]:i["end"]])), " \u2192 *%s*" % " or ".join(i["to"]) if i["to"] and i["to"][0] else "") for i in style[:8])))
    return say("\n\n".join(out), *(["%d words in %d sentence%s%s" % (n["words"], n["sentences"], "" if n["sentences"] == 1 else "s", ", reads like grade %s" % g(n["grade"]) if n["grade"] else "")] if not only else []), "I use rules, so I can miss things. The Writing page marks them while you type")


def spelled(q):
    m = re.match(r"^\s*(?:how do (?:you|i) spell|is|did i spell)\s+[\"'`]?([a-z]+)[\"'`]?\s*(?:spelled (?:right|correctly)|right|correctly|the right spelling)?\s*\??\s*$", q, I)
    if not m or not re.search(r"\bspell", q, I):
        return None
    w = m[1].lower()
    if right(w) and w not in WRONG:
        return say("**Yes**, *%s* is right" % w if not re.match(r"\s*how", q, I) else "**%s**" % w)
    s = [WRONG[w]] if w in WRONG else suggest(w)
    return say("It's spelled **%s**" % s[0] if len(s) == 1 else "Did you mean **%s**?" % " or ".join(s)) if s else None


def count(q):
    t = body(q, r"\b(?:count|how many|number of|word count|character count|letter count)\b.*\b(?:words?|characters?|letters?|sentences?|paragraphs?|count)\b|^(?:count (?:this|my text)|word count|character count)$")
    if not t:
        return None
    n = numbers(t)
    return say("**%s word%s**, %s characters (%s without spaces)" % ("{:,}".format(n["words"]), "" if n["words"] == 1 else "s", "{:,}".format(n["letters"]), "{:,}".format(n["nospaces"])), "%d sentence%s, %d different words" % (n["sentences"], "" if n["sentences"] == 1 else "s", n["different"]), *(["Reading takes about %s, and saying it out loud %s" % tuple("%d s" % round(x * 60) if x < 1.5 else "%s min" % g(x, 2) for x in (n["read"], n["speak"]))] if n["words"] > 30 else []))


def most_used(q):
    t = body(q, r"\b(?:most (?:used|common|frequent)|repeated|overused|word frequency|which words do i (?:use|repeat))\b")
    if not t:
        return None
    small = set("the a an and or but of to in on at for is are was were it its i you he she we they my your his her our their this that be as with by from not so if then than have has had do did".split())
    c = collections.Counter(w.lower() for w in WORD.findall(t) if w.lower() not in small)
    top = [x for x in c.most_common(10) if x[1] > 1]
    return say("\n".join("- **%s**: %d times" % x for x in top) or "**No word is used twice**, not counting small ones", "Small words like *the* and *and* aren't counted", *(["Instead of *%s*: %s" % (top[0][0], ", ".join(alike(top[0][0])[:5]))] if top and alike(top[0][0]) else []))


def only_one(title, rx, none, ok):
    def find(q):
        t = body(q, rx)
        if not t:
            return None
        x = [i for i in check(t) if i["title"] == title]
        if not x:
            return say("**%s**" % none)
        return say("\n".join("- %s%s" % ("*%s*" % re.sub(r"\s+", " ", t[i["at"]:i["end"]]), " \u2192 *%s*" % (i["to"][0] or "(leave it out)") if i["to"] else ": %s" % i["why"].split(".")[0] if title == "Long sentence" else "") for i in x[:20]), ok)
    return find


passive = only_one("Passive", r"\bpassive\b", "There's no passive voice in it", "Say who does it first: *Sam threw the ball*, not *the ball was thrown by Sam*. It's fine if who did it doesn't matter")
long_ones = only_one("Long sentence", r"\blong(?:est)? sentences?\b", "No sentence is over 30 words", "Split them where you'd take a breath")


def shorter(q):
    t = body(q, r"\b(?:wordy|filler|cut the fluff|unneeded words|unnecessary words)\b")
    if not t:
        return None
    x = [i for i in check(t) if i["title"] == "Wordy"]
    new = t
    for i in sorted(x, key=lambda i: -i["at"]):
        new = new[:i["at"]] + i["to"][0] + new[i["end"]:]
    if not x:
        return say("**It isn't wordy.** I found nothing to cut")
    a, b = numbers(t)["words"], numbers(new)["words"]
    return say(quoted(new) if "\n" in new else "> " + new, "%d words, before it was %d" % (b, a), "Weak words you could also cut: %s" % ", ".join(sorted({m[0].lower() for m in re.finditer(r"\b(?:%s)\b" % WEAK, new, I)})) if re.search(r"\b(?:%s)\b" % WEAK, new, I) else "No weak words left")


SMALL = set("a an the and but or nor for so yet as at by in of off on per to up via with from into onto over".split())


def title_case(t):
    w = re.split(r"(\s+)", t.strip())
    n = [i for i, x in enumerate(w) if x.strip()]
    for i in n:
        x = w[i]
        if re.search(r"[a-z][A-Z]|^[A-Z0-9]{2,}$", x) and not t.isupper():
            continue
        low = x.lower()
        small = low.strip("\"'()[],.:;!?\u201c\u201d") in SMALL and i not in (n[0], n[-1]) and not (i > 1 and w[i - 2][-1:] in ":.!?\u2014")
        w[i] = low if small else "-".join(re.sub(r"^([^a-z]*)([a-z])", lambda m: m[1] + m[2].upper(), p) if k == 0 or p not in SMALL else p for k, p in enumerate(low.split("-")))
    return "".join(w)


def case(q):
    b = re.match(r"^\s*(?:please\s+|can you\s+)?(?:(?:make|turn|convert|change|put|write)\s+(?:this|it|the text)?\s*(?:in|to|into|as)?\s*)?(title|sentence|upper|lower|all caps|capitals?|capitali[sz]e)[ -]?(?:case|letters)?\s*(?:this|the title)?\s*:\s*(.+)$", q, I | S)
    if not b:
        return None
    k, t = b[1].lower(), (body(q, r".") or b[2]).strip()
    if k == "title" or k.startswith("capitali"):
        return say("**%s**" % title_case(t), "Small words like *of* and *the* stay small, except first and last. Teachers can want it a little different")
    new = t.upper() if k in ("upper", "all caps", "capital", "capitals") else t.lower()
    if k == "sentence":
        new = re.sub(r"(^\s*|[.!?]\s+|\n\s*)([a-z])", lambda m: m[1] + m[2].upper(), t.lower())
        new = re.sub(r"\bi\b(?=['\u2019\s,.!?]|$)", "I", new)
    return say(quoted(new) if "\n" in new else "**%s**" % new, *(["Names need their capitals back"] if k in ("sentence", "lower") else []))


def quotes(q):
    t = body(q, r"\b(?:straight|curly|smart|fancy|fix)\b.{0,20}\bquotes?\b")
    if not t:
        return None
    if re.search(r"\b(?:make|to|into|use|with)\b.{0,12}\b(?:curly|smart|fancy)\b", q.split(":")[0], I):
        new = re.sub(r"(^|[\s(\[\u2014-])\"", "\\1\u201c", t).replace('"', "\u201d")
        new = re.sub(r"(^|[\s(\[\u201c])'(?=\w)", "\\1\u2018", new).replace("'", "\u2019")
    else:
        new = t.translate(str.maketrans({"\u201c": '"', "\u201d": '"', "\u201e": '"', "\u2018": "'", "\u2019": "'", "\u2013": "-", "\u2014": "-", "\u2026": "...", "\u00a0": " "}))
    return say(quoted(new), "Straight quotes are for code. Curly ones look better in an essay")


def join_lines(q):
    t = body(q, r"\b(?:remove|fix|join|clean|delete)\b.{0,25}\b(?:line ?breaks?|newlines?|pdf text|broken lines)\b|\bjoin\b.{0,15}\blines\b")
    if not t or "\n" not in t:
        return None
    new = re.sub(r"(\w)-\n(\w)", r"\1\2", t)
    new = "\n\n".join(re.sub(r"\s*\n\s*", " ", p).strip() for p in re.split(r"\n\s*\n", new) if p.strip())
    return say(quoted(new), "Empty lines still split the paragraphs, and words cut by a hyphen are whole again")


LONG = {"can't": "cannot", "won't": "will not", "shan't": "shall not", "let's": "let us", "ain't": "is not", "i'm": "I am", "y'all": "you all"}


def contractions(q):
    t = body(q, r"\bcontractions?\b|\bmore formal\b")
    if not t:
        return None
    n = 0
    if re.search(r"\b(?:use|add|make|with)\s+contractions\b", q.split(":")[0], I):
        def short(m):
            nonlocal n
            n += 1
            return keepcap(m[0], {"cannot": "can't", "will not": "won't"}.get(m[0].lower()) or (re.sub(r"\s+not$", "n't", m[0], flags=I) if m[0].lower().endswith("not") else re.sub(r"\s+(am|are|will|have)$", lambda k: {"am": "'m", "are": "'re", "will": "'ll", "have": "'ve"}[k[1].lower()], m[0], flags=I)))
        new = re.sub(r"\b(?:cannot|(?:is|are|was|were|do|does|did|has|have|had|could|would|should|will) not|I am|(?:you|we|they) are|(?:I|you|he|she|we|they) will|(?:I|you|we|they) have(?= \w+(?:ed|en)\b))\b", short, t, flags=I)
    else:
        def full(m):
            nonlocal n
            n += 1
            w = m[0].replace("\u2019", "'")
            low = w.lower()
            if low in LONG:
                return keepcap(w, LONG[low])
            a, b = w.split("'")
            if low.endswith("n't"):
                return a[:-1] + " not"
            if b.lower() == "s":
                if a.lower() not in ("it", "he", "she", "that", "there", "here", "what", "who", "where", "how", "when"):
                    n -= 1
                    return m[0]
                return a + (" has" if re.match(r"\s+(?:been|got|\w+ed)\b", t[m.end():]) else " is")
            if b.lower() == "d":
                return a + (" had" if re.match(r"\s+(?:better|been|\w+ed)\b", t[m.end():]) else " would")
            return a + {"re": " are", "ve": " have", "ll": " will", "m": " am"}[b.lower()]
        new = re.sub(r"\b[A-Za-z]+['\u2019](?:t|re|ve|ll|m|d|s)\b", full, t, flags=I)
    return say(quoted(new) if "\n" in new else "> " + new, "Changed %d" % n, *(["Essays for school usually don't use contractions"] if n else []))


def english(q):
    t = body(q, r"\b(?:british|american|uk|us)\b.*\b(?:spelling|english)\b|\b(?:to|in|into)\s+(?:british|american)\b")
    m = re.search(r"\b(?:to|in|into|use|make it)\s+(british|american|uk|us)\b", q.split(":")[0], I) or re.search(r"\b(british|american|uk|us)\b", q.split(":")[0], I)
    if not t or not m:
        return None
    d = UK if m[1].lower() in ("british", "uk") else US
    n = []

    def one(x):
        w = d.get(x[0].lower())
        if not w:
            return x[0]
        n.append("%s \u2192 %s" % (x[0], keepcap(x[0], w)))
        return keepcap(x[0], w)
    new = WORD.sub(one, t)
    return say(quoted(new) if "\n" in new else "> " + new, "Changed: %s" % ", ".join(dict.fromkeys(n)) if n else "Nothing had to change")


# ---------------------------------------------------------------- words and sounds
def tail(p):
    """The sounds from the last stressed vowel on. Words rhyme if they share these."""
    x = p.split()
    i = max([k for k, s in enumerate(x) if s[-1] in "12"] or [k for k, s in enumerate(x) if s[-1] == "0"] or [0])
    return " ".join(re.sub(r"\d", "", s) for s in x[i:])


def rhymes(w):
    s = language()["sounds"]
    p = s.get(w.lower())
    if not p:
        return None
    k, first = tail(p), re.sub(r"\d", "", p)
    return [x for x, y in s.items() if x != w.lower() and tail(y) == k and re.sub(r"\d", "", y) != first]


def rhyme(q):
    m = re.search(r"\brhymes?\s+(?:with|for|of)\s+[\"'`]?([a-z']+)\b", q, I) or re.search(r"\bwords?\s+(?:that|to)\s+rhymes?\s+with\s+[\"'`]?([a-z']+)\b", q, I)
    if not m or re.search(r"\b(?:poem|song|rap|write|story)\b", q, I):
        return None
    r = rhymes(m[1])
    if r is None:
        return None
    by = {}
    for x in r:
        by.setdefault(syllables(x), []).append(x)
    return say("\n".join("- **%d syllable%s:** %s" % (k, "" if k == 1 else "s", ", ".join(sorted(by[k], key=lambda x: (len(x), x))[:18])) for k in sorted(by)[:4]) if r else "**Nothing really rhymes with *%s***" % m[1], "They sound the same from the last stressed vowel on" if r else "Try a word that sounds close, or put another word at the end of the line")


def syllable(q):
    m = re.search(r"\b(?:how many )?syllables?\b.*?\b(?:in|does|of|for)\s+(?:the (?:word|sentence|line)\s+)?[\"'`]?([a-z][a-z' ,]*?)[\"'`]?\s*(?:have)?\s*[?.]?\s*$", q, I)
    if not m or len(m[1]) > 200:
        return None
    w = WORD.findall(m[1])
    n = [(x, syllables(x)) for x in w]
    p = language()["sounds"].get(w[0].lower()) if len(w) == 1 else None
    beat = [i + 1 for i, s in enumerate(re.findall(r"\d", p)) if s == "1"] if p else []
    return say("**%d syllable%s**" % (sum(k for _, k in n), "" if sum(k for _, k in n) == 1 else "s"), *([", ".join("%s %d" % x for x in n)] if len(w) > 1 else []), *(["The stress is on number %d" % beat[0]] if beat and n[0][1] > 1 else []), *(["It isn't in my sound list, so I counted the vowels: this can be off by one"] if len(w) == 1 and not p else []))


def poem_lines(t):
    return [x.strip() for x in (t.split("\n") if "\n" in t.strip() else re.split(r"\s*/\s*", t)) if x.strip()]


def haiku(q):
    t = body(q, r"\bhaiku\b")
    if not t:
        return None
    l = poem_lines(t)
    n = [sum(map(syllables, WORD.findall(x))) for x in l]
    good = n == [5, 7, 5]
    return say("**%s**" % ("Yes, it's a haiku" if good else "Not yet: a haiku has 5, 7 and 5 syllables"), *("%s: %d%s" % (x, k, "" if i > 2 or k == (5, 7, 5)[i] else " (%s %d)" % ("add" if k < (5, 7, 5)[i] else "cut", abs(k - (5, 7, 5)[i]))) for i, (x, k) in enumerate(zip(l, n))), *(["It has %d lines, and a haiku has 3" % len(l)] if len(l) != 3 else []))


def scheme(q):
    t = body(q, r"\brhyme scheme\b") or (lambda m: m and m[1])(re.search(r"\brhyme scheme (?:of|for)\s+(.+)$", q, I | S))
    if not t:
        return None
    l = poem_lines(t)
    ends = [(WORD.findall(x) or [""])[-1].lower() for x in l]
    if len(l) < 2 or len(l) > 40:
        return None
    s, out = language()["sounds"], []
    for i, w in enumerate(ends):
        k = next((j for j in range(i) if ends[j] == w or w in s and ends[j] in s and tail(s[w]) == tail(s[ends[j]])), None)
        out.append(out[k] if k is not None else chr(65 + len(set(out))) if len(set(out)) < 26 else "?")
    return say("**%s**" % "".join(out), *("%s: %s" % (a, x) for a, x in zip(out, l[:14])), *(["I don't know how these sound: %s" % ", ".join(sorted({w for w in ends if w not in s}))] if any(w not in s for w in ends) else []))


def synonyms(q):
    m = re.search(r"\b(?:synonyms?|another word|other words?|a better word|a stronger word|a different word|words? like|similar words?)\s+(?:for|of|to|as)?\s*[\"'`]?([a-z]+)[\"'`]?\s*[?.]?\s*$", q, I)
    if not m or m[1].lower() in ("this", "that", "it", "these"):
        return None
    w = m[1].lower()
    l = language()["like"].get(w)
    if not l:
        base = next((b for b in (w[:-1], w[:-2], w[:-3], w[:-1] + "e", w[:-3] + "e", w[:-2] + "e") if b in language()["like"] and w.endswith(("s", "ed", "ing", "er", "ly"))), None)
        if not base:
            return None
        w, l = base, language()["like"][base]
    c = set(words()[0])
    rows = ["- **%s** (%s, %s)" % (", ".join(sorted(s, key=lambda x: x not in c)[:8]), p, gl) for p, gl, s, _, _ in l if s][:7]
    return say("For *%s*:\n\n%s" % (w, "\n".join(rows)), "Pick the row with your meaning. They aren't all the same, so check that it fits your sentence") if rows else None


def opposites(q):
    m = re.search(r"\b(?:opposite|antonyms?)\s+(?:of|for|to)\s+[\"'`]?([a-z]+)[\"'`]?\s*[?.]?\s*$", q, I)
    if not m:
        return None
    l = [[x for x in a] for _, _, _, a, _ in language()["like"].get(m[1].lower(), []) if a]
    more = [x for a in l[1:] for x in a if x not in l[0]] if l else []
    return say("**%s**" % ", ".join(l[0][:4]), *(["With another meaning: %s" % ", ".join(list(dict.fromkeys(more))[:5])] if more else [])) if l else None


SAME = "sheep fish deer moose series species aircraft shrimp salmon trout offspring".split()
PLURAL = {"cactus": "cacti or cactuses", "octopus": "octopuses", "fungus": "fungi", "nucleus": "nuclei", "radius": "radii", "person": "people", "die": "dice", "index": "indexes or indices", "appendix": "appendices", "virus": "viruses", "bus": "buses", "hero": "heroes", "potato": "potatoes", "tomato": "tomatoes", "photo": "photos", "piano": "pianos", "quiz": "quizzes", "criterion": "criteria", "phenomenon": "phenomena", "datum": "data", "medium": "media", "roof": "roofs", "chief": "chiefs", "belief": "beliefs", "echo": "echoes", "leaf": "leaves", "knife": "knives", "wife": "wives", "life": "lives", "wolf": "wolves", "shelf": "shelves", "half": "halves", "thief": "thieves", "loaf": "loaves", "calf": "calves", "ox": "oxen", "child": "children", "foot": "feet", "tooth": "teeth", "goose": "geese", "mouse": "mice", "louse": "lice", "man": "men", "woman": "women", "axis": "axes", "crisis": "crises", "analysis": "analyses", "thesis": "theses", "oasis": "oases", "basis": "bases", "hypothesis": "hypotheses", "bacterium": "bacteria", "alumnus": "alumni", "stimulus": "stimuli", "formula": "formulas or formulae", "syllabus": "syllabuses or syllabi", "matrix": "matrices", "vertex": "vertices", "zero": "zeros"}


def plural(q):
    m = re.search(r"\bplural\s+(?:form\s+)?(?:of|for)\s+[\"'`]?([a-z]+)\b", q, I) or re.search(r"\bmore than one\s+([a-z]+)\s+(?:is )?called\b", q, I)
    if not m or not right(m[1]):
        return None
    w = m[1].lower()
    if w in SAME:
        return say("**%s**" % w, "It's the same for one and for many")
    p = PLURAL.get(w) or (w + "es" if re.search(r"(?:s|x|z|ch|sh)$", w) else w[:-1] + "ies" if re.search(r"[^aeiou]y$", w) else w + "s")
    return say("**%s**" % p, *(["It doesn't follow the rule, so learn it by heart"] if w in PLURAL and not p.startswith(w) else []))


PAST = {"be": ("was or were", "been"), "go": ("went", "gone"), "have": ("had", "had"), "do": ("did", "done"), "say": ("said", "said"), "lie": ("lay (or lied, for not telling the truth)", "lain (or lied)"), "lay": ("laid", "laid"), "hang": ("hung", "hung"), "read": ("read, said like *red*", "read"), "lead": ("led", "led"), "get": ("got", "gotten or got"), "put": ("put", "put"), "cut": ("cut", "cut"), "hit": ("hit", "hit"), "set": ("set", "set"), "let": ("let", "let"), "hurt": ("hurt", "hurt"), "cost": ("cost", "cost"), "shut": ("shut", "shut"), "quit": ("quit", "quit"), "beat": ("beat", "beaten"), "come": ("came", "come"), "become": ("became", "become"), "run": ("ran", "run"), "begin": ("began", "begun"), "bite": ("bit", "bitten"), "blow": ("blew", "blown"), "break": ("broke", "broken"), "bring": ("brought", "brought"), "build": ("built", "built"), "buy": ("bought", "bought"), "catch": ("caught", "caught"), "choose": ("chose", "chosen"), "dig": ("dug", "dug"), "draw": ("drew", "drawn"), "dream": ("dreamed or dreamt", "dreamed or dreamt"), "drink": ("drank", "drunk"), "drive": ("drove", "driven"), "eat": ("ate", "eaten"), "fall": ("fell", "fallen"), "feed": ("fed", "fed"), "feel": ("felt", "felt"), "fight": ("fought", "fought"), "find": ("found", "found"), "fly": ("flew", "flown"), "forget": ("forgot", "forgotten"), "forgive": ("forgave", "forgiven"), "freeze": ("froze", "frozen"), "give": ("gave", "given"), "grow": ("grew", "grown"), "hear": ("heard", "heard"), "hide": ("hid", "hidden"), "hold": ("held", "held"), "keep": ("kept", "kept"), "know": ("knew", "known"), "leave": ("left", "left"), "lend": ("lent", "lent"), "light": ("lit", "lit"), "lose": ("lost", "lost"), "make": ("made", "made"), "mean": ("meant", "meant"), "meet": ("met", "met"), "pay": ("paid", "paid"), "ride": ("rode", "ridden"), "ring": ("rang", "rung"), "rise": ("rose", "risen"), "see": ("saw", "seen"), "sell": ("sold", "sold"), "send": ("sent", "sent"), "shake": ("shook", "shaken"), "shine": ("shone or shined", "shone or shined"), "shoot": ("shot", "shot"), "show": ("showed", "shown"), "sing": ("sang", "sung"), "sink": ("sank", "sunk"), "sit": ("sat", "sat"), "sleep": ("slept", "slept"), "speak": ("spoke", "spoken"), "spend": ("spent", "spent"), "spin": ("spun", "spun"), "stand": ("stood", "stood"), "steal": ("stole", "stolen"), "stick": ("stuck", "stuck"), "swear": ("swore", "sworn"), "sweep": ("swept", "swept"), "swim": ("swam", "swum"), "swing": ("swung", "swung"), "take": ("took", "taken"), "teach": ("taught", "taught"), "tear": ("tore", "torn"), "tell": ("told", "told"), "think": ("thought", "thought"), "throw": ("threw", "thrown"), "understand": ("understood", "understood"), "wake": ("woke", "woken"), "wear": ("wore", "worn"), "win": ("won", "won"), "write": ("wrote", "written")}


def past(q):
    m = re.search(r"\bpast\s+(?:tense|participle|form)\s+(?:of|for)\s+(?:to\s+)?[\"'`]?([a-z]+)\b", q, I)
    if not m or not right(m[1]):
        return None
    w = m[1].lower()
    if w not in PAST:
        double = re.fullmatch(r"[^aeiou]*[aeiou][^aeiouwxy]", w)
        p = w + "d" if w.endswith("e") else w[:-1] + "ied" if re.search(r"[^aeiou]y$", w) else w + w[-1] + "ed" if double else w + "ed"
        if not right(p) and language()["verb"].get(w):
            return None
        return say("**%s**" % p, "I %s yesterday. I have %s" % (p, p))
    a, b = PAST[w]
    return say("**%s**, and with *have*: **%s**" % (a, b), "%s yesterday. I have %s" % ("I " + a.split(" or ")[0].split(",")[0].split(" (")[0], b.split(" or ")[0].split(" (")[0]))


def a_or_an(q):
    m = re.search(r"\ba\s+or\s+an\s+[\"'`]?([a-z]+)\b", q, I) or re.search(r"\b(?:is it|should i (?:say|write|use))\s+an?\s+([a-z]+)\s+or\s+an?\s+\1\b", q, I)
    v = m and vowel(m[1])
    return say("**%s %s**" % ("an" if v else "a", m[1]), "It's about the sound, not the letter: *%s*" % ("an hour, because the h is silent" if v else "a university, because it sounds like *you*")) if m and v is not None else None


ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "- - twenty thirty forty fifty sixty seventy eighty ninety".split()


def in_words(n):
    if n < 0:
        return "minus " + in_words(-n)
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ("-" + ONES[n % 10] if n % 10 else "")
    if n < 1000:
        return ONES[n // 100] + " hundred" + (" " + in_words(n % 100) if n % 100 else "")
    for v, name in ((10 ** 15, "quadrillion"), (10 ** 12, "trillion"), (10 ** 9, "billion"), (10 ** 6, "million"), (1000, "thousand")):
        if n >= v:
            return in_words(n // v) + " " + name + (" " + in_words(n % v) if n % v else "")


def number_words(q):
    m = re.search(r"(?<![\w.])(\$?)(-?\d[\d,]*)(?:\.(\d{1,2}))?\s*(?:dollars\s+)?(?:in|into|as|to|with)\s+(?:english\s+)?(?:words|letters)\b", q, I) or re.search(r"\b(?:spell out|how do (?:you|i) (?:write|spell|say))\s+(?:the number\s+)?(\$?)(-?\d[\d,]*)(?:\.(\d{1,2}))?\b", q, I)
    if not m:
        return None
    n = int(m[2].replace(",", ""))
    if abs(n) >= 10 ** 18:
        return None
    if m[1]:
        return say("**%s dollar%s and %02d/100**" % (in_words(n).capitalize(), "" if n == 1 else "s", int((m[3] or "0").ljust(2, "0"))), "That's how you write it on a check")
    return say("**%s**" % (in_words(n) + (" point " + " ".join(ONES[int(c)] for c in m[3]) if m[3] else "")), *(["In essays, numbers up to nine or ten are usually written as words"] if abs(n) < 100 and not m[3] else []))


PAIRS = {("affect", "effect"): "**Affect** is what you do: rain *affects* my mood. **Effect** is what you get: rain has an *effect*", ("their", "there", "they're"): "**Their** belongs to them, **there** is a place, and **they're** is *they are*: *they're putting their coats over there*", ("your", "you're"): "**Your** belongs to you. **You're** is *you are*. If *you are* fits, write *you're*", ("its", "it's"): "**It's** is *it is* or *it has*. **Its** belongs to it: *it's wagging its tail*", ("then", "than"): "**Than** compares: *faster than me*. **Then** is about time: *eat, then sleep*", ("to", "too", "two"): "**Too** means also, or more than enough. **Two** is 2. **To** is for everything else", ("lose", "loose"): "**Lose** is the opposite of win or find. **Loose** means not tight", ("who", "whom"): "If the answer is *he*, use **who**. If it's *him*, use **whom**: *Whom did you call? I called him*", ("fewer", "less"): "**Fewer** is for things you can count: *fewer cars*. **Less** is for the rest: *less water*", ("lie", "lay"): "You **lie** down by yourself. You **lay** something down. Tricky: yesterday you *lay* down", ("accept", "except"): "**Accept** means to say yes to. **Except** means not including", ("advice", "advise"): "**Advice** is the thing you give. **Advise** is giving it", ("principal", "principle"): "The **principal** runs a school (your *pal*), and also means *main*. A **principle** is a rule", ("complement", "compliment"): "A **compliment** is something nice you say. A **complement** makes something complete",
         ("farther", "further"): "**Farther** is for real distance. **Further** is for more of something: *further questions*", ("i.e.", "e.g."): "**e.g.** means *for example*. **i.e.** means *in other words*", ("ie", "eg"): "**e.g.** means *for example*. **i.e.** means *in other words*", ("whose", "who's"): "**Whose** asks who owns it. **Who's** is *who is* or *who has*", ("breath", "breathe"): "**Breath** is the air. **Breathe** is doing it", ("good", "well"): "**Good** describes things: *a good robot*. **Well** says how: *it runs well*", ("i", "me"): "Take the other person out: *Sam and I went* (I went), but *she saw Sam and me* (she saw me)", ("everyday", "every day"): "**Every day** is how often. **Everyday** means normal: *everyday clothes*", ("desert", "dessert"): "A **desert** is dry and sandy. **Dessert** is sweet, so it has two s's: you want more", ("weather", "whether"): "**Weather** is rain and sun. **Whether** means *if*", ("stationary", "stationery"): "**Stationary** means not moving. **Stationery** is paper, with an e like *envelope*", ("capital", "capitol"): "The **capital** is a city, money, or a big letter. The **Capitol** is the building", ("allowed", "aloud"): "**Allowed** means you may. **Aloud** means out loud", ("break", "brake"): "A **brake** stops a car. To **break** something is to damage it", ("bring", "take"): "You **bring** something here, and **take** it there", ("can", "may"): "**Can** means you're able to. **May** asks if it's allowed", ("that", "which"): "Use **that** if the sentence needs it: *the robot that I built*. Use **, which** for extra facts: *my robot, which is red, ...*", ("between", "among"): "**Between** is for two, or for separate things. **Among** is for a group"}


def pair(q):
    t = re.sub(r"\u2019", "'", q.lower())
    m = re.match(r"^\s*(?:is it|should i (?:use|write|say)|when (?:do|should) i use|what(?:'s| is) the difference between|difference between|how do i use)?\s*[\"'`]?([a-z'.]+)[\"'`]?\s*(?:,\s*([a-z']+)\s*,?)?\s*(?:or|vs\.?|versus|and|/)\s*[\"'`]?([a-z'.]+(?: day)?)[\"'`]?\s*[?]?\s*$", t)
    if not m:
        return None
    w = {x.strip(".") if x not in ("i.e.", "e.g.") else x for x in (m[1], m[2], m[3]) if x}
    if w <= {"i", "me"} and not re.search(r"\b(?:is it|should|when|difference|use)\b", t) or w in ({"can", "may"}, {"to", "two"}) and " or " in t and len(t) < 8:
        return None
    if {"bring", "take"} == w and "difference" not in t and "should" not in t and "use" not in t:
        return None
    k = next((v for k, v in PAIRS.items() if w <= set(k) and len(w) > 1), None)
    return say(k) if k else None


def acronym(q):
    m = re.search(r"\b(?:acronym|initials|abbreviation)\s+(?:for|of|from|out of)\s*:?\s*(.+?)\s*[?.]?\s*$", q, I)
    w = WORD.findall(m[1]) if m else []
    if not 2 <= len(w) <= 12 or re.search(r"\bwhat(?:'s| is) the (?:acronym|abbreviation)\b", q, I):
        return None
    a = "".join(x[0] for x in w if x.lower() not in SMALL).upper()
    b = "".join(x[0] for x in w).upper()
    real = [x for x in dict.fromkeys((a, b)) if x.lower() in words()[1] and len(x) > 2]
    return say("**%s**%s" % (a, " or **%s**" % b if b != a else ""), *(["*%s* is a real word, so it's easy to remember" % real[0].lower()] if real else []))


def alliteration(q):
    m = re.search(r"\b(?:alliterations?|adjectives? (?:that starts?|starting) with the same (?:letter|sound))\s+(?:for|with|of|as|to describe)\s+(?:the word\s+)?[\"'`]?([a-z]+)\b", q, I)
    if not m or re.search(r"\b(?:poem|sentence|story|example)\b", q, I):
        return None
    w = m[1].lower()
    s, l = language()["sounds"], language()["like"]
    if w not in s:
        return None
    k = s[w].split()[0].rstrip("012")
    c = set(words()[0])
    a = [x for x, v in l.items() if x in c and x in s and s[x].split()[0].rstrip("012") == k and v[0][0] == "adjective" and x != w and 3 < len(x) < 11 and not x.endswith(("est", "ed", "er"))]
    import puzzles
    pick = sorted(puzzles.rng.sample(a, min(15, len(a))))
    return say("**%s**" % ", ".join("%s %s" % (x, w) for x in pick[:4]), "More: %s" % ", ".join(pick[4:]), "Ask again for others") if pick else None


# ---------------------------------------------------------------- planning
def heading(q):
    m = re.search(r"\b(mla|apa)\b.{0,20}\b(?:heading|header|format|title page|cover page)\b", q, I)
    if not m or not re.search(r"\b(?:make|write|create|show|give|how|for|example)\b", q, I) or re.search(r"\bcit(?:e|ation)\b", q, I):
        return None
    import datetime
    d = datetime.date.today()
    if m[1].lower() == "mla":
        return say(quoted("Your Name\nMs. Teacher\nClass Name, Period 3\n%d %s %d\n\n%s" % (d.day, d.strftime("%B") if d.month in (5, 6, 7) else "Sept." if d.month == 9 else d.strftime("%b."), d.year, " " * 24 + "Your Title in Title Case")), "Top left, on the first page only", "Your last name and the page number go at the top right of every page", "Double-spaced, 12-point Times New Roman, 1-inch margins", "The title is in the middle, with no bold and no underline")
    return say(quoted("%sYour Title in Title Case\n\n%sYour Name\n%sYour School\n%sClass Name and Number\n%sTeacher's Name\n%s%s %d, %d" % (" " * 12, *([" " * 20] * 5), d.strftime("%B"), d.day, d.year)), "On its own page, in the middle, with the title in bold", "The page number goes at the top right", "Double-spaced, 1-inch margins. 12-point Times New Roman is fine")


def plan(q):
    m = re.search(r"\b(\d[\d,]*)[- ]?\s*words?\b", q, I)
    if not m or not re.search(r"\b(?:plan|split|structure|outline|budget|divide|organi[sz]e)\b", q, I) or not re.search(r"\b(?:essay|paper|report|paragraphs?|speech|story)\b", q, I) or re.search(r"\b(?:about|on)\s+(?!how\b)\w", q, I) or re.search(r"\bhow long\b.*\b(?:take|to write|read)\b", q, I):
        return None
    n = int(f(m[1]))
    p = re.search(r"\b(\d{1,2}|three|four|five|six|seven)[- ]?\s*paragraphs?\b", q, I)
    k = {"three": 3, "four": 4, "five": 5, "six": 6, "seven": 7}.get(p[1].lower()) if p and not p[1].isdigit() else int(p[1]) if p else max(5, round(n / 150))
    if not 100 <= n <= 20000 or not 3 <= k <= 60:
        return None
    five = lambda x: round(x / 5) * 5
    a, z = five(n * 0.1) if n > 400 else five(n * 0.15), five(n * 0.1) if n > 400 else five(n * 0.15)
    mid = (n - a - z) / (k - 2)
    return say("| Part | Words |\n|---|---|\n| Introduction | %d |\n%s\n| Conclusion | %d |" % (a, "\n".join("| Body %s | about %d |" % (i + 1, five(mid)) for i in range(k - 2)) if k <= 9 else "| Each of %d body paragraphs | about %d |" % (k - 2, five(mid)), z), "Introduction: something interesting, what it's about, and your main point last", "Each body paragraph: one idea, proof, and why the proof matters", "Conclusion: say the main point in a new way. No new ideas here")


def writing_time(q):
    m = re.search(r"\bhow long\b.*\b(?:write|type|writing)\b.*?\b(\d[\d,]*)[- ]?\s*(words?|pages?)\b", q, I)
    if not m:
        return None
    n = f(m[1]) * (250 if m[2].lower().startswith("page") else 1)
    show = lambda x: "%d minutes" % (round(x / 5) * 5 or 5) if x < 90 else "%s hours" % g(x / 60, 2)
    return say("About **%s** for a good draft, and **%s** with research and fixing it" % (show(n / 15), show(n / 5)), "Typing alone takes %s, at 40 words a minute" % show(n / 40), *(["%s words, at 250 on a double-spaced page" % "{:,.0f}".format(n)] if m[2].lower().startswith("page") else []), "Everyone's different. Time yourself once, and you'll know")


LINKS = {"adding": ("Also,|In addition,|Besides that,|What's more,|Another reason is|On top of that,", "add(?:ing|ition)?|more|another"), "contrast": ("However,|On the other hand,|Even so,|In contrast,|Instead,|Still,|Although ...,", "contrast|but|however|disagree|different|opposite"), "cause": ("Because of this,|As a result,|That's why|Therefore,|So,|This leads to", "cause|effect|result|because|therefore|reason"), "examples": ("For example,|For instance,|One example is|To show this,|In particular,", "example"), "order": ("First,|Next,|Then,|After that,|Meanwhile,|Finally,", "order|time|steps?|sequence|first|next"), "ending": ("In the end,|Overall,|In short,|All of this shows that|Looking back,", "end(?:ing)?|conclu\\w+|summar\\w+|last|final"), "comparing": ("Similarly,|In the same way,|Likewise,|Just like ...,", "compar\\w+|similar\\w*|same")}


def links(q):
    if not re.search(r"\b(?:transition|linking|connecting|signal)\s+(?:words?|phrases?)\b|\b(?:another|other|better) (?:way|ways) to say (?:however|but|also|because|in conclusion|for example)\b", q, I):
        return None
    k = next((k for k, (_, rx) in LINKS.items() if re.search(r"\b(?:%s)\b" % rx, re.sub(r"\b(?:transition|linking|connecting)\b", "", q), I)), None)
    row = lambda k: ", ".join("*%s*" % x for x in LINKS[k][0].split("|"))
    return say(row(k) if k else "\n".join("- **For %s:** %s" % (k, row(k)) for k in LINKS), "Not every sentence needs one. Use them where the idea turns")


def starters(q):
    if not re.search(r"\bsentence starters?\b|\bways? to start (?:a sentence|sentences|an essay|a paragraph|an introduction|a conclusion)\b|\bparagraph starters?\b", q, I):
        return None
    k = "conclusion" if re.search(r"\bconclu|\bend", q, I) else "opinion" if re.search(r"\bopinion|\bargu|\bpersua", q, I) else "evidence" if re.search(r"\bevidence|\bquot|\bproof", q, I) else "introduction"
    d = {"introduction": ["Imagine ...", "Most people think ..., but ...", "What would happen if ...?", "In [year], ...", "Every day, [number] people ...", "The first time I ..."], "conclusion": ["All of this shows that ...", "Next time you ..., remember ...", "That's why ...", "If we don't ..., then ...", "It started with ..., and it ends with ..."], "opinion": ["I believe ... because ...", "The strongest reason is ...", "Some people say ... However, ...", "It's only fair that ...", "Think about what happens when ..."], "evidence": ["According to [source], ...", "The author shows this when ...", "In the text, it says \"...\"", "A study in [year] found that ...", "This matters because ..."]}
    return say("\n".join("- %s" % x for x in d[k]), "Also for: %s" % ", ".join(x for x in d if x != k))


POSTS = {"tweet": 280, "x post": 280, "bluesky": 300, "text message": 160, "sms": 160, "youtube title": 100, "youtube description": 5000, "instagram caption": 2200, "instagram bio": 150, "tiktok caption": 4000, "linkedin post": 3000, "common app essay": 650, "meta description": 160, "email subject": 60}


def fits(q):
    m = re.match(r"^\s*(?:is\s+)?(?:my|this)\s+(%s)\s+(?:too long|short enough|okay|ok|fit)\s*\??\s*:?\s*(.+)$" % "|".join(POSTS), q, I | S) or re.match(r"^\s*(?:does this fit in|check|is this too long for)\s+(?:an?\s+|my\s+)?(%s)\s*\??\s*:\s*(.+)$" % "|".join(POSTS), q, I | S)
    if not m:
        n = re.search(r"\b(?:how long can|what(?:'s| is) the (?:character )?(?:limit|max\w*)|character limit)\b.*?\b(%s)\b" % "|".join(POSTS), q, I)
        if n:
            k = n[1].lower()
            return say("**%s %s**" % ("{:,}".format(POSTS[k]), "words" if k == "common app essay" else "characters"), *(["That's what shows on most screens. Longer ones get cut off"] if k in ("email subject", "meta description") else []), "Companies change these sometimes")
        return None
    k, t = m[1].lower(), (body(q, r".") or m[2]).strip()
    if k == "youtube title" and re.match(r"\s*check", q, I):     # (studio.py looks at more than the length)
        return None
    n, u = (numbers(t)["words"], "words") if k == "common app essay" else (len(t), "characters")
    if k in ("tweet", "x post"):
        n = len(re.sub(r"https?://\S+", "x" * 23, t))
    left = POSTS[k] - n
    return say("**It fits**, with %s %s left" % ("{:,}".format(left), u) if left >= 0 else "**Too long** by %s %s" % ("{:,}".format(-left), u), "%s of %s" % ("{:,}".format(n), "{:,}".format(POSTS[k])), *(["A link always counts as 23"] if "http" in t and k in ("tweet", "x post") else []))


def cited(q):
    t = body(q, r"\b(?:sort|alphabeti[sz]e|order)\b.{0,20}\b(?:works cited|bibliography|references|sources|citations)\b")
    if not t:
        return None
    x = [l.strip() for l in (t.split("\n") if "\n" in t else t.split(";")) if l.strip()]
    if len(x) < 2:
        return None
    key = lambda l: re.sub(r"^(?:the|a|an)\s+", "", re.sub(r"[^a-z0-9 ]", "", l.lower()).strip())
    return say(quoted("\n".join(sorted(x, key=key))), "By the first word, without *the*, *a* and *an*", "In MLA and APA, move every line after the first one in by half an inch", *(["%d are doubles" % (len(x) - len(set(x)))] if len(set(x)) < len(x) else []))


def compare(q):
    b = re.findall(r"```\w*\n?(.*?)```", q, S)
    if not re.search(r"\b(?:drafts?|versions?|essays?|paragraphs?|texts?)\b", q.split("```")[0].split("\n")[0], I) or not re.search(r"\b(?:compare|what changed|difference|changes)\b", q.split("```")[0].split("\n")[0], I):
        return None
    if len(b) == 1:
        b = re.split(r"\n\s*(?:-{3,}|={3,})\s*\n", b[0], maxsplit=1)
    if len(b) != 2:
        return None
    x, y = (re.findall(r"\S+|\n", t.strip()) for t in b)
    if len(x) + len(y) > 4000:
        return None
    out, add, cut = [], 0, 0
    for o, a, c, d, e in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes():
        if o == "equal":
            w = x[a:c]
            out.append(" ".join(w) if len(w) < 14 else " ".join(w[:5]) + " ... " + " ".join(w[-5:]))
            continue
        old, new = " ".join(w for w in x[a:c] if w != "\n"), " ".join(w for w in y[d:e] if w != "\n")
        cut += len(old.split())
        add += len(new.split())
        out.append(("~~%s~~ " % old if old else "") + ("**%s**" % new if new else ""))
    if not add + cut:
        return say("**They're the same**")
    return say(" ".join(out), "%d words added, and %d taken out" % (add, cut), "~~Crossed out~~ is gone, and **bold** is new")


def hide(q):
    t = body(q, r"\b(?:remove|hide|redact|black out|take out|censor|anonymi[sz]e)\b.{0,30}\b(?:personal|private|emails?|phone|address(?:es)?|names?|info\w*|details|data)\b|^(?:please\s+)?(?:redact|anonymi[sz]e)(?: this)?$")
    if not t:
        return None
    n = collections.Counter()

    def put(name):
        def go(m):
            n[name] += 1
            return "[%s]" % name
        return go
    for name, rx in (("email", r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b"), ("link", r"https?://\S+"), ("card number", r"\b(?:\d{4}[ -]?){3}\d{4}\b"), ("social security number", r"\b\d{3}-\d{2}-\d{4}\b"), ("phone", r"(?<![\w-])(?:\+?\d{1,2}[ .-]?)?(?:\(\d{3}\)\s?|\d{3}[ .-])\d{3}[ .-]?\d{4}(?!\w)"), ("address", r"\b\d{1,5}\s+(?:[NSEW]\.?\s+)?(?:[A-Z][a-z]+\s+){1,3}(?:Street|St|Avenue|Ave|Road|Rd|Lane|Ln|Drive|Dr|Court|Ct|Boulevard|Blvd|Way|Place|Pl)\b\.?(?:,?\s*(?:Apt|Unit|#)\s*\w+)?"), ("IP address", r"\b(?:\d{1,3}\.){3}\d{1,3}\b"), ("date of birth", r"(?i:(?<=born on )|(?<=birthday is )|(?<=birthday: )|(?<=DOB: ))[A-Z]?\w+[ /-]\d{1,2}(?:,?[ /-]\d{2,4})?")):
        t = re.sub(rx, put(name), t)
    for x in re.findall(r"\b(?:(?i:my name is)|I'm|I am|(?i:this is)|(?i:name:)|Dear|Hi|Hello|Sincerely,|Mr\.|Mrs\.|Ms\.|Dr\.)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)", t):
        if x.lower() not in words()[1] or re.search(r"\s", x) or re.search(r"\b(?:(?i:name is)|(?i:name:)|Dear|Mr\.|Mrs\.|Ms\.|Dr\.)\s+%s" % x, t):
            for y in [x] + (x.split() if " " in x else []):
                t = re.sub(r"\b%s\b" % re.escape(y), put("name"), t)
    if not n:
        return say("**I found nothing to hide**", "I look for emails, phones, addresses, cards and names after words like *Dear*. Check the rest yourself")
    return say(quoted(t), "Hidden: %s" % ", ".join("%d %s%s" % (v, k, "" if v == 1 or k == "date of birth" else "es" if k.endswith("ss") else "s") for k, v in n.items()), "**Read it once more before you share it.** I can miss names and places")


TOOLS = [spelled, hide, compare, cited, scheme, haiku, fits, proof, count, most_used, passive, long_ones, shorter, case, quotes, join_lines, contractions, english, rhyme, syllable, synonyms, opposites, plural, past, a_or_an, number_words, pair, acronym, alliteration, heading, plan, writing_time, links, starters]


def answer(q):
    q = (q or "").strip()
    if not q or len(q) > 20000:
        return None
    for t in TOOLS:
        try:
            r = t(q)
        except (ValueError, ZeroDivisionError, OverflowError, KeyError, IndexError, TypeError):
            r = None
        if r:
            return r
    return None


def install():
    """The chat splits a message into questions. A text to check has to stay in one piece."""
    import chat
    split = chat.split_questions
    chat.split_questions = lambda text, *a, **kw: ([text], []) if len(text) > 40 and answer(text) else split(text, *a, **kw)
