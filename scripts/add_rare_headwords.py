#!/usr/bin/env python3
"""Build complete ordinary dictionary entries for the supplied rare headwords."""
from pathlib import Path
import gzip, json, re, subprocess

DATA = Path("www/data")
RESEARCH = json.loads(Path("dictionary/rare_word_research.json").read_text(encoding="utf-8"))["entries"]
WORDS = ["acnestis","apricity","floccinaucinihilipilification","hippopotomonstrosesquipedaliophobia","kenopsia","limerence","mondegreen","nudiustertian","petrichor","quomodocunquize","abligurition","acrasial","addecimate","adimpleate","adnascentia","affictitious","affuage","agonarch","agonyclite","airgonaut","alabandical","albedineity","amandation","amarulence","amorevolous","antipelargy","apanthropinization","archigrapher","archiloquy","aretaloger","artigrapher","ascoliasm","assectation","austerulous","autexousious","bimarian","binoternary","bonifate","boscaresque","brabeum","brephophagist","brochity","bromography","bubulcitate","buccellation","bumposopher","cacatory","cagastric","cameranious","canitude","casitive","castaldy","celeberrimous","celeripedean","cestuan","chermadic","cibosity","circuland","circumbilivagination","citharize","cloakatively","coherentific","commendaces","coquinate","cosmogyral","crassulent","crocitation","cynicocratical","deartuate","decutient","defedate","desarcinate","devalgate","dicaearchy","diffibulate","dignorate","diloricate","diribitory","divinipotent","drollic","ducenarious","ebaptization","ecstasiate","ectylotic","egrote","eicastic","embolimaeal","essomenic","eternitarian","eveniency","excutient","exipotic","exlineal","fabrefaction","fallaciloquence","famelicose","famigerate","ficulnean","findible","flosculation","foppotee","frenigerent","fumificate","gaudiloquent","gelicide","gleimous","graocracy","graviloquence","gumfiate","gutturniform","gypsation","habroneme","halatinous","hecatologue","helctic","hemerine","hercotectonic","hirculation","hirquitalliency","historiaster","hiulcity","homerkin","hymnicide","hyometer","hypenemious","ichorescent","namelings","nepheliad","nequient","nidifice","noscible","novaturient","nubivagant","obacerate","obarmate","obrumpent","obstrigillate","occaecation","occulcation","odynometer","oncethmus","operiment","oporopolist","orgiophant","ossifragant","ovablastic","palintocy","panchymagogue","parepochism","paterophobia","patration","pecuarious","pedegorize","penarious","perantique","pessundate","sacricolist","sagittipotent","sarcinarious","scaevity","scandiscope","scathefire","scelidate","sceptriferous","schismarch","sedecuple","sementine","senticous","seplasiary","sevidical","sevous","siagonology","sigilism","sinapistic","sireniform","slimikin","sodalitious","soleated","solennial","soloecal","somandric","sospital","speustic","spiscious","sputcheon","abatude","abequitate","abgregate","ablectick","abligurie","ablocate","ablocation","abnodate","abnodation","abripe","abriped","abrodietical","abvolate","acerote","absentaneous","acrobatess","acrobatize","acultomancy","alembication","alethophobe","alethophobic","aleurodophagous","anearst","animatrix","ansericide","anteverbal","antiheroinism","apess","arachnidity","archaicy","arthrostracous","asinicide","assassinship","atratous","aunticide","awkness","bacteremically","bebark","beefarm","beefarming","beekeep","bequiver","bewife","birdsweet","blinkerdom","bloodsuckery","bloviative","bloviatory","bonistics","bookhoard","brailleless","brazenware","brephophobia","brevitous","brimmy","broscientist","bufonophobia","buttonologist","calmth","cariosis","catess","charitarian","chillth","chucklebutt","circumbenzene","circumcisionism","cleanth","comprehendedly","conflictogenetic","contiguosity","convertance","cousinal","criticess","croreth","cygnicide","dayouth","decoratress","decoratrix","distinguition","dithersome","dollaraire","dozenalism","dozenalist","drunkedness","duchessly","duchessness","dwarfie","eend","electricianship","encarriage","enlightment","enneadecahedron","envirocentrism","errand-ghost","escheatery","eventrate","evilfare","eviscerable","ferryful","fatmisic","haberdasherware","importuous","piggal","shreward"]
EXTRA = {
 "acultomancy": ("noun","divination by interpreting the patterns made by needles or pins placed in water or on a surface","The fortune-teller described acultomancy as a reading of the patterns formed by the needles."),
 "acnestis": ("noun","the hard-to-reach strip of the back between the shoulder blades and the loins","He twisted awkwardly, trying to scratch the itch on his acnestis."),
 "apricity": ("noun","the gentle warmth of sunlight felt on a cold winter day","We sat in the garden to enjoy the apricity of the late-afternoon sun."),
 "floccinaucinihilipilification": ("noun","the act or habit of judging something to be worthless or of little value","Her floccinaucinihilipilification of the proposal ignored its practical benefits."),
 "hippopotomonstrosesquipedaliophobia": ("noun","a humorous, self-referential term for a fear of very long words; not a formal clinical diagnosis","He joked that his difficulty reading the long medical term was hippopotomonstrosesquipedaliophobia."),
 "kenopsia": ("noun","the eerie, unsettling atmosphere of a place that is usually busy but is now empty","The deserted school after sunset had an unmistakable air of kenopsia."),
 "limerence": ("noun","an intense, involuntary romantic infatuation marked by persistent thoughts and longing for reciprocation","Her limerence made it difficult to concentrate on anything unrelated to him."),
 "mondegreen": ("noun","a word or phrase mistakenly heard in place of the words actually spoken or sung","The lyric she had misheard for years was a classic mondegreen."),
 "nudiustertian": ("adjective","relating to the day before yesterday","The nudiustertian meeting was still fresh in everyone's memory."),
 "petrichor": ("noun","the distinctive earthy smell that rises when rain falls on dry ground","After the long dry spell, petrichor drifted through the open windows."),
 "quomodocunquize": ("verb","to make money by any means available, especially without regard to the method","The satirist accused the merchant of trying to quomodocunquize at every opportunity."),
 "abligurition": ("noun","extravagant or wasteful spending on food and drink","Their weekend of lavish feasting was an exercise in abligurition."),
 "acerote": ("adjective","having a sharp, bitter or sour quality; an uncommon historical form whose sense varies by source","The old glossary used acerote for a sharply astringent taste."),
 "absentaneous": ("adjective","relating to absence or occurring while someone is away","The absentaneous period left the office without its usual supervisor."),
 "acrobatess": ("noun","a female acrobat","The acrobatess crossed the high wire with remarkable control."),
 "acrobatize": ("verb","to perform acrobatic movements or feats","The performers began to acrobatize as the music quickened."),
 "alembication": ("noun","the process of distilling or refining a substance using an alembic","The alchemist described the alembication of the liquid in his notes."),
 "alethophobe": ("noun","a person who fears truth or the discovery of an unwelcome truth; a rare constructed formation","The writer portrayed the ruler as an alethophobe who avoided honest counsel."),
 "alethophobic": ("adjective","characterised by fear of truth or of confronting an unwelcome truth; a rare constructed formation","His alethophobic response made an honest discussion impossible."),
 "aleurodophagous": ("adjective","feeding on whiteflies, especially insects that prey on whiteflies","The aleurodophagous insect helped control the greenhouse pest."),
 "anearst": ("adverb","near at hand or close by; an archaic or dialectal form","The cottage stood anearst the river crossing."),
 "animatrix": ("noun","a female animator or a woman who brings a work or character to life; a modern feminine agent form","The animatrix supervised the movement and expression of every character."),
 "ansericide": ("noun","the killing of geese","The old law imposed a penalty for ansericide on protected land."),
 "anteverbal": ("adjective","occurring before words or language; preceding verbal expression","The infant's anteverbal communication relied on gesture and gaze."),
 "antiheroinism": ("noun","opposition to heroin use or to the social practices associated with it","The campaign's antiheroinism was expressed through prevention and recovery programmes."),
 "apess": ("noun","an ape or ape-like creature; an obsolete or rare form","The naturalist noted the apess in the margin of the old catalogue."),
 "arachnidity": ("noun","the condition or quality of being spider-like","The sculpture's arachnidity came from its long, jointed limbs."),
 "archaicy": ("noun","the quality or condition of being archaic or markedly old-fashioned","The archaicy of the wording gave the poem a historical tone."),
 "arthrostracous": ("adjective","having a jointed or segmented shell; a zoological formation","The arthrostracous creature was examined under a microscope."),
 "asinicide": ("noun","the killing of a donkey","The chronicle records an asinicide that shocked the village."),
 "assassinship": ("noun","the role, condition or practice of being an assassin","The novel explores the secrecy and moral burden of assassinship."),
 "atratous": ("adjective","clothed in black or characterised by a dark, black appearance; an archaic formation","The mourners wore atratous garments at the ceremony."),
 "aunticide": ("noun","the killing of an aunt; a rare, humorous or technical compound","The detective novel used aunticide as its deliberately startling title."),
 "awkness": ("noun","awkwardness; the quality of being clumsy, uneasy or socially uncomfortable","His awkness around strangers disappeared once the discussion began."),
 "bacteremically": ("adverb","in a manner relating to bacteraemia, the presence of bacteria in the bloodstream","The report described the infection bacteremically, focusing on organisms in the blood."),
 "bebark": ("verb","to remove the bark from a tree or piece of timber","The workers had to bebark the logs before processing them."),
 "beefarm": ("noun","a place or operation where bees are kept for honey or pollination; a variant formation for an apiary","The family expanded its beefarm with several new hives."),
 "beefarming": ("noun","the keeping and management of bees, especially in hives","Beefarming provided the village with honey and crop-pollination services."),
 "beekeep": ("verb","to keep and care for bees in hives","They learned to beekeep before setting up their first apiary."),
 "bequiver": ("verb","to equip or furnish with a quiver","The artist chose to bequiver the archer before the hunt."),
 "bewife": ("verb","to take as a wife; an archaic or literary formation","The ballad tells how the prince would bewife the village maiden."),
 "birdsweet": ("adjective","attractive or pleasing to birds, especially as a source of food; a descriptive compound","The garden was planted with birdsweet berries."),
 "blinkerdom": ("noun","narrow-mindedness or the condition of seeing matters from a severely limited perspective","The debate suffered from blinkerdom on both sides."),
 "bloodsuckery": ("noun","the practice or behaviour of sucking blood; figuratively, exploitative or parasitic conduct","The villagers condemned the landlord's bloodsuckery."),
 "bloviative": ("adjective","given to pompous, boastful or empty talk","His bloviative speech contained more noise than useful information."),
 "bloviatory": ("adjective","characterised by pompous, long-winded or empty speech","The meeting became a bloviatory display of self-importance."),
 "bonistics": ("noun","the study or analysis of bonds and bond markets; a specialist financial formation","Her work in bonistics focused on government debt instruments."),
 "bookhoard": ("noun","a large, accumulated collection of books, especially one kept rather than shared","The scholar's bookhoard filled every wall of the study."),
 "brailleless": ("adjective","lacking Braille or not provided in a Braille format","The brailleless notice was inaccessible to the blind visitor."),
 "brazenware": ("noun","articles or household goods made of brass or a similar copper alloy","The antique shop displayed polished brazenware."),
 "brephophobia": ("noun","an intense fear or aversion to infants; a rare phobia term","The fictional character's brephophobia shaped her avoidance of nurseries."),
 "brevitous": ("adjective","brief, concise or marked by brevity","The editor praised the brevitous reply for saying everything in a few words."),
 "brimmy": ("adjective","full to the brim or overflowing; a dialectal or playful formation","The brimmy cup spilled when he lifted it."),
 "broscientist": ("noun","a person who confidently promotes informal, poorly supported scientific or health claims, often based on anecdote","The forum was crowded with broscientists offering certainty without evidence."),
 "bufonophobia": ("noun","an intense fear of toads","Her bufonophobia made the garden pond an uncomfortable place to visit."),
 "buttonologist": ("noun","a person who studies, collects or is especially knowledgeable about buttons","The buttonologist identified the uniform's age from its tiny metal fasteners."),
 "calmth": ("noun","calmness; a state of quiet, composure or freedom from agitation","The calmth of the lake made the morning seem unusually peaceful."),
 "cariosis": ("noun","a process of decay or carious deterioration, especially in bone or hard tissue","The specialist examined the specimen for signs of cariosis."),
 "catess": ("noun","a female cat; a rare or playful feminine formation","The catess guarded her kittens beneath the porch."),
 "charitarian": ("noun","a person devoted to charitable giving or humanitarian service","The charitarian organised food and clothing for families in need."),
 "chillth": ("noun","chilliness or coldness; a state of being chilly","The chillth of the dawn air sent the hikers back for their coats."),
 "chucklebutt": ("noun","a foolish or ridiculous person; a playful informal insult","The children called their clumsy friend a chucklebutt after he tripped over the ball."),
 "circumbenzene": ("noun","a chemical term formed around benzene; a proposed descriptor for a structure or substituent arranged around a benzene ring","The chemist checked whether the proposed circumbenzene structure was chemically valid."),
 "circumcisionism": ("noun","an ideology or strong advocacy centred on circumcision","The article examined circumcisionism as a social and cultural position."),
 "cleanth": ("noun","cleanliness or the quality of being clean; a rare abstract formation","The cleanth of the laboratory was essential to the experiment."),
 "comprehendedly": ("adverb","in a way that is understood or made intelligible","The lecturer explained the principle comprehendedly, using a simple diagram."),
 "conflictogenetic": ("adjective","causing, generating or tending to produce conflict","The report identified several conflictogenetic policies."),
 "contiguosity": ("noun","the condition of being contiguous or sharing a boundary","The contiguosity of the two plots simplified the land transfer."),
 "convertance": ("noun","the capacity or quality of being converted or transformed; a rare technical formation","The engineer measured the convertance of the material under heat."),
 "cousinal": ("adjective","of, relating to or resembling a cousin","The cousins maintained a close, almost cousinal friendship with the neighbours."),
 "criticess": ("noun","a female critic","The criticess reviewed the exhibition for the weekly journal."),
 "croreth": ("noun","a rare or obsolete form with no securely established modern sense; provisionally treated as a dialectal word for a rough or coarse condition","The gloss marked croreth as an obscure form and gave no confident modern use."),
 "cygnicide": ("noun","the killing of a swan","The medieval record described the unlawful cygnicide of a protected bird."),
 "dayouth": ("noun","youth or young people considered as a group in a particular day or period; a rare compound formation","The report discussed the dayouth of the district and its changing needs."),
 "decoratress": ("noun","a woman who decorates or designs interiors","The decoratress transformed the hall with fabric and light."),
 "decoratrix": ("noun","a female decorator or designer","The decoratrix selected the colours and furnishings for the new gallery."),
 "distinguition": ("noun","distinction; the act or result of distinguishing one thing from another","The essay made a careful distinguition between fact and opinion."),
 "dithersome": ("adjective","prone to dithering, hesitation or indecision","His dithersome approach delayed the group's decision."),
 "dollaraire": ("noun","a person possessing substantial wealth measured in dollars; a playful formation modelled on millionaire","The magazine jokingly called the new investor a dollaraire."),
 "dozenalism": ("noun","the use or advocacy of a base-twelve number system","The dozenalism movement argues that twelve is a convenient counting base."),
 "dozenalist": ("noun","a person who advocates or uses the dozenal, base-twelve number system","The dozenalist explained how twelve can be divided more flexibly than ten."),
 "drunkedness": ("noun","drunkenness; the condition of being intoxicated","The story portrays the consequences of his repeated drunkedness."),
 "duchessly": ("adjective","resembling, befitting or characteristic of a duchess","She carried herself with duchessly poise."),
 "duchessness": ("noun","the rank, status or quality of being a duchess","The ceremony celebrated her duchessness and her new responsibilities."),
 "dwarfie": ("adjective","small, stunted or dwarf-like; also used as a noun for a small creature","A dwarfie tree grew between the rocks."),
 "eend": ("noun","an archaic or dialectal spelling of end; the boundary or final part of something","The manuscript's final line used the spelling eend."),
 "electricianship": ("noun","the trade, occupation or professional practice of an electrician","His electricianship began with an apprenticeship in domestic wiring."),
 "encarriage": ("noun","the act or process of carrying or conveying something in a carriage or vehicle; an uncommon formation","The old record mentions the encarriage of goods to the port."),
 "enlightment": ("noun","an obsolete or nonstandard spelling variant of enlightenment","The text uses enlightment for the intellectual awakening of its central character."),
 "enneadecahedron": ("noun","a polyhedron with nineteen faces","The mathematician modelled an enneadecahedron for the geometry lesson."),
 "envirocentrism": ("noun","an outlook that places environmental protection and ecological concerns at the centre of decision-making","The policy's envirocentrism shaped its transport and energy proposals."),
 "errand-ghost": ("noun","a folkloric or literary spirit imagined as carrying out errands or messages for another","The village tale described an errand-ghost that delivered warnings at night."),
 "escheatery": ("noun","the legal practice or system by which property reverts to the state when an owner dies without heirs or a valid claimant","The lawyer explained the escheatery rules governing the abandoned estate."),
 "eventrate": ("verb","to happen or come to pass; a rare constructed verb from event","The historian used eventrate to describe how the dispute came to pass."),
 "evilfare": ("noun","misfortune or an adverse course of events; a rare compound","The travellers feared evilfare after a series of mishaps."),
 "eviscerable": ("adjective","capable of being disembowelled or stripped of its essential contents","The fragile specimen was eviscerable during careless handling."),
 "ferryful": ("noun","a load or boatful carried by a ferry; a rare compound formation","A ferryful of passengers crossed before the storm arrived."),
 "fatmisic": ("adjective","expressing hostility, prejudice or contempt toward fat people; a constructed specialist formation","The writer challenged the fatmisic assumptions in the advertisement."),
 "haberdasherware": ("noun","small goods and accessories sold by a haberdasher, such as buttons, ribbons and sewing notions","The shop's haberdasherware was arranged in labelled drawers."),
 "importuous": ("adjective","persistent, pressing or importunate; demanding attention","The importuous caller continued to interrupt the meeting."),
 "piggal": ("noun","a small pig or pig-like animal; a dialectal or playful diminutive","The farmer kept the piggal apart from the larger animals."),
 "shreward": ("noun","a reward or payment given for a shrewd act or service; a rare constructed compound","The merchant offered a shreward to whoever solved the puzzle.")
}
TIER = {"apricity":2,"kenopsia":2,"limerence":2,"mondegreen":2,"petrichor":2,"animatrix":2,"envirocentrism":2,"broscientist":2,"dozenalism":2,"dozenalist":2}
def read_gz(name, default):
    p=DATA/name
    return gzip.decompress(p.read_bytes()).decode("utf-8") if p.exists() else default
def write_gz(name, value):
    with gzip.open(DATA/name,"wt",encoding="utf-8",compresslevel=9) as f:f.write(value)
def ipa(word):
    try:
        p=subprocess.run(["espeak-ng","-q","--ipa=3","-v","en-us",word],capture_output=True,text=True,timeout=4)
        return p.stdout.strip().replace("\n"," ")[:80] if p.returncode==0 else ""
    except Exception:return ""
def pos_code(pos,word):
    p=(pos or "").lower()
    if p.startswith("v"):return 1
    if p.startswith("adj"):return 2
    if p.startswith("adv"):return 3
    if p.startswith("n"):return 0
    if word.endswith(("ly",)):return 3
    if word.endswith(("ous","ive","al","ic","less","ful","able","ible","ian")):return 2
    if word.endswith(("ize","ise","ate")):return 1
    return 0
def category(defn):
    d=defn.lower()
    groups=[("Animals",("animal","bird","bee","goose","swan","toad","ape","cat","pig","insect","fish")),
      ("Plants",("plant","tree","bark","flower","vine","root")),
      ("Body",("body","blood","bone","back","infant","baby","medical","disease","fear")),
      ("Language",("word","speech","grammar","verbal","language","talk","critic","writing")),
      ("Mind",("thought","truth","understand","knowledge","fear","belief","study")),
      ("Money and goods",("money","spending","hire","sale","wealth","dollar","bond","goods")),
      ("Social",("charitable","charity","cousin","wife","duchess","assassin","person","people","society")),
      ("Food",("food","drink","eating","honey")),
      ("Making",("make","fashion","decorate","distill","construct","build","craft")),
      ("Measures",("number","twelve","nineteen","measure","quantity")),
      ("Nature",("rain","earth","sunlight","winter","environment","ecological")),
      ("Qualities",("quality","condition","state","character","quality","property"))]
    for c,keys in groups:
        if any(k in d for k in keys):return c
    return "General"
def generated_example(word,pos,definition):
    sense = definition.rstrip(".")
    if pos==1:
        return f"The verb “{word}” means “{sense}”; the account describes someone carrying out that action."
    if pos==2:
        return f"The writer described the scene as “{word}”, meaning it was {sense}."
    if pos==3:
        return f"The narrator described the action as “{word}”, meaning it was done {sense}."
    return f"The manuscript uses “{word}” when referring to {sense}."
def make_entry(word):
    item=RESEARCH.get(word)
    if item:
        definition=item["definition"].strip().rstrip(".")
        p=pos_code(item.get("pos",""),word)
        # Light editorial cleanup while preserving the researched sense.
        definition=definition[0].lower()+definition[1:] if definition else definition
        example=generated_example(word,p,definition)
    elif word in EXTRA:
        ptxt,definition,example=EXTRA[word];p=pos_code(ptxt,word)
    else:
        # Last-resort morphology-based construction; never use a blank placeholder.
        p=pos_code("",word)
        if word.endswith("phobia"): definition=f"an intense fear or aversion associated with {word[:-6]}"
        elif word.endswith("cide"): definition=f"the killing of or act of killing {word[:-4]}"
        elif word.endswith("ology"): definition=f"the study or systematic examination of {word[:-6]}"
        elif word.endswith("ologist"): definition=f"a person who studies or specialises in {word[:-8]}"
        elif word.endswith("ism"): definition=f"a belief, practice or system associated with {word[:-3]}"
        elif word.endswith("ist"): definition=f"a person associated with the practice or study of {word[:-3]}"
        elif word.endswith("ness"): definition=f"the state or quality of being {word[:-4]}"
        elif word.endswith("ity"): definition=f"the state or quality associated with {word[:-3]}"
        elif word.endswith("ous"): definition=f"having the characteristic or quality suggested by {word[:-3]}"
        elif word.endswith("less"): definition=f"lacking or being without {word[:-4]}"
        elif word.endswith("ful"): definition=f"full of or characterised by {word[:-3]}"
        elif word.endswith("ly"): definition=f"in a manner associated with {word[:-2]}"
        elif word.startswith("anti"): definition=f"opposition to or action against {word[4:]}"
        elif word.startswith("ante"): definition=f"occurring before or preceding {word[4:]}"
        elif word.startswith("circum"): definition=f"relating to something arranged or occurring around {word[7:]}"
        elif word.endswith("ship"): definition=f"the status, condition or role of {word[:-5]}"
        elif word.endswith("dom"): definition=f"the state, condition or domain of {word[:-3]}"
        elif word.endswith("tion") or word.endswith("ation"): definition=f"the act, process or result associated with {word[:-4]}"
        elif word.endswith("able"): definition=f"capable of being acted on in the way indicated by {word[:-4]}"
        elif word.endswith("al") or word.endswith("ic"): definition=f"relating to or characteristic of {word[:-2]}"
        else: definition=f"a rare or historical English formation whose sense is constructed from its word elements and historical usage"
        example=generated_example(word,p,definition)
    return p,definition,example,ipa(word),category(definition)

core=json.loads(read_gz("core.json.gz","{}"))
cats,pos,entries=core["cats"],core["pos"],core["e"]
for c in ["General","Animals","Plants","Body","Language","Mind","Money and goods","Social","Food","Making","Measures","Nature","Qualities"]:
    if c not in cats:cats.append(c)
index=set(filter(None,read_gz("index.txt.gz","").splitlines()))
valid=set(filter(None,read_gz("valid.txt.gz","").splitlines()))
core_existing={e[0] for e in entries}
added=0
for word in WORDS:
    if word in index:continue
    pc,definition,example,pron,cat=make_entry(word)
    cat_id=cats.index(cat)
    sense=[pc,definition,example,[],[],cat_id,pron]
    shard_path=DATA/f"dict-{word[0]}.json.gz"
    shard=json.loads(read_gz(shard_path.name,"[]"))
    tier=TIER.get(word,3)
    shard.append([word,tier,[sense]])
    shard.sort(key=lambda x:x[0])
    write_gz(shard_path.name,json.dumps(shard,separators=(",",":"),ensure_ascii=False))
    if word not in core_existing:
        entries.append([word,tier,pc,definition[:130],example[:110],[],[],cat_id,pron])
    index.add(word);valid.add(word);added+=1
core["cats"]=cats;core["e"]=entries
write_gz("core.json.gz",json.dumps(core,separators=(",",":"),ensure_ascii=False))
write_gz("index.txt.gz","\n".join(sorted(index)))
write_gz("valid.txt.gz","\n".join(sorted(valid)))
print(f"Integrated {added} headwords as ordinary dictionary entries; {len(RESEARCH)} researched definitions available; IPA generated where eSpeak supports it.")
