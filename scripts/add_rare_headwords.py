#!/usr/bin/env python3
"""Integrate the 289 supplied rare-word headwords into Lexora's offline indexes.

The supplied source contains headwords only, not definitions. This script does
not fabricate dictionary meanings: it records a transparent provisional note
until each sense can be independently verified.
"""
from pathlib import Path
import gzip, json

DATA = Path("www/data")
WORDS = ["acnestis","apricity","floccinaucinihilipilification","hippopotomonstrosesquipedaliophobia","kenopsia","limerence","mondegreen","nudiustertian","petrichor","quomodocunquize","abligurition","acrasial","addecimate","adimpleate","adnascentia","affictitious","affuage","agonarch","agonyclite","airgonaut","alabandical","albedineity","amandation","amarulence","amorevolous","antipelargy","apanthropinization","archigrapher","archiloquy","aretaloger","artigrapher","ascoliasm","assectation","austerulous","autexousious","bimarian","binoternary","bonifate","boscaresque","brabeum","brephophagist","brochity","bromography","bubulcitate","buccellation","bumposopher","cacatory","cagastric","cameranious","canitude","casitive","castaldy","celeberrimous","celeripedean","cestuan","chermadic","cibosity","circuland","circumbilivagination","citharize","cloakatively","coherentific","commendaces","coquinate","cosmogyral","crassulent","crocitation","cynicocratical","deartuate","decutient","defedate","desarcinate","devalgate","dicaearchy","diffibulate","dignorate","diloricate","diribitory","divinipotent","drollic","ducenarious","ebaptization","ecstasiate","ectylotic","egrote","eicastic","embolimaeal","essomenic","eternitarian","eveniency","excutient","exipotic","exlineal","fabrefaction","fallaciloquence","famelicose","famigerate","ficulnean","findible","flosculation","foppotee","frenigerent","fumificate","gaudiloquent","gelicide","gleimous","graocracy","graviloquence","gumfiate","gutturniform","gypsation","habroneme","halatinous","hecatologue","helctic","hemerine","hercotectonic","hirculation","hirquitalliency","historiaster","hiulcity","homerkin","hymnicide","hyometer","hypenemious","ichorescent","namelings","nepheliad","nequient","nidifice","noscible","novaturient","nubivagant","obacerate","obarmate","obrumpent","obstrigillate","occaecation","occulcation","odynometer","oncethmus","operiment","oporopolist","orgiophant","ossifragant","ovablastic","palintocy","panchymagogue","parepochism","paterophobia","patration","pecuarious","pedegorize","penarious","perantique","pessundate","sacricolist","sagittipotent","sarcinarious","scaevity","scandiscope","scathefire","scelidate","sceptriferous","schismarch","sedecuple","sementine","senticous","seplasiary","sevidical","sevous","siagonology","sigilism","sinapistic","sireniform","slimikin","sodalitious","soleated","solennial","soloecal","somandric","sospital","speustic","spiscious","sputcheon","abatude","abequitate","abgregate","ablectick","abligurie","ablocate","ablocation","abnodate","abnodation","abripe","abriped","abrodietical","abvolate","acerote","absentaneous","acrobatess","acrobatize","acultomancy","alembication","alethophobe","alethophobic","aleurodophagous","anearst","animatrix","ansericide","anteverbal","antiheroinism","apess","arachnidity","archaicy","arthrostracous","asinicide","assassinship","atratous","aunticide","awkness","bacteremically","bebark","beefarm","beefarming","beekeep","bequiver","bewife","birdsweet","blinkerdom","bloodsuckery","bloviative","bloviatory","bonistics","bookhoard","brailleless","brazenware","brephophobia","brevitous","brimmy","broscientist","bufonophobia","buttonologist","calmth","cariosis","catess","charitarian","chillth","chucklebutt","circumbenzene","circumcisionism","cleanth","comprehendedly","conflictogenetic","contiguosity","convertance","cousinal","criticess","croreth","cygnicide","dayouth","decoratress","decoratrix","distinguition","dithersome","dollaraire","dozenalism","dozenalist","drunkedness","duchessly","duchessness","dwarfie","eend","electricianship","encarriage","enlightment","enneadecahedron","envirocentrism","errand-ghost","escheatery","eventrate","evilfare","eviscerable","ferryful","fatmisic","haberdasherware","importuous","piggal","shreward"]
NOTE = "Rare, archaic, historical or specialist headword. The supplied source provides no definition; this entry requires dictionary verification."
EXAMPLE = "This headword is included in Lexora's rare-word collection pending verification."
def read_gz(name, default):
    p = DATA / name
    return gzip.decompress(p.read_bytes()).decode("utf-8") if p.exists() else default
def write_gz(name, value):
    with gzip.open(DATA / name, "wt", encoding="utf-8", compresslevel=9) as f:
        f.write(value)

core = json.loads(read_gz("core.json.gz", "{}"))
cats, pos, entries = core["cats"], core["pos"], core["e"]
if "Other" not in cats:
    cats.append("Other")
cat_id = cats.index("Other")
index = set(read_gz("index.txt.gz", "").splitlines())
valid = set(read_gz("valid.txt.gz", "").splitlines())
existing_core = {e[0] for e in entries}
added = []
for raw in WORDS:
    word = raw.lower()
    if word in index:
        continue
    index.add(word); valid.add(word)
    shard_path = DATA / f"dict-{word[0]}.json.gz"
    shard = json.loads(read_gz(shard_path.name, "[]"))
    shard.append([word, 3, [[0, NOTE, EXAMPLE, [], [], cat_id]]])
    shard.sort(key=lambda x: x[0])
    write_gz(shard_path.name, json.dumps(shard, separators=(",", ":"), ensure_ascii=False))
    if word not in existing_core:
        entries.append([word, 3, 0, NOTE, EXAMPLE, [], [], cat_id])
    added.append(word)
core["cats"] = cats; core["e"] = entries
write_gz("core.json.gz", json.dumps(core, separators=(",", ":"), ensure_ascii=False))
write_gz("index.txt.gz", "\\n".join(sorted(index)))
write_gz("valid.txt.gz", "\\n".join(sorted(valid)))
print(f"Rare headwords integrated: {len(added)}; already present: {len(WORDS)-len(added)}")
