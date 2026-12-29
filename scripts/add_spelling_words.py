#!/usr/bin/env python3
"""Add the 12 supplied spelling-bee words to every offline dictionary index."""
from pathlib import Path
import gzip, json, subprocess

ROOT = Path(".")
DATA = ROOT / "www/data"
WORDS = {
    "bromocriptine": (0, "A prescription medicine used to treat conditions involving excessive prolactin and certain movement disorders.", "Bromocriptine is prescribed under medical supervision.", [], [], "Body"),
    "feldenkrais": (0, "A method of learning to improve movement and body awareness through gentle movement and attention.", "The Feldenkrais method uses awareness to improve movement.", [], [], "Body"),
    "scherenschnitte": (0, "The art of cutting intricate decorative designs from paper, traditionally associated with German-speaking regions.", "She displayed a delicate scherenschnitte in the window.", [], [], "Making"),
    "guetapens": (0, "An ambush or trap in which someone is lured into danger.", "The travellers feared a guetapens along the narrow road.", ["ambush", "trap"], [], "Action"),
    "fibranne": (0, "A textile fabric made from regenerated cellulose fibres, commonly known as rayon staple fibre.", "The lining was made from soft fibranne.", ["rayon"], [], "Materials"),
    "maculature": (0, "Waste or spoiled printed paper, especially sheets rejected during printing.", "The printer recycled the maculature.", ["wastepaper"], [], "Objects"),
    "amaxophobia": (0, "An intense or irrational fear of riding in or travelling by a vehicle.", "His amaxophobia made bus journeys difficult.", [], [], "Feelings"),
    "zanni": (0, "A comic servant or trickster character in the traditional Italian theatre form commedia dell’arte.", "The masked zanni brought comic confusion to the scene.", ["servant"], [], "People"),
    "olestra": (0, "A synthetic fat substitute used in some foods to provide a fat-like texture without being absorbed like ordinary dietary fat.", "The snack was once made with olestra.", ["fat substitute"], [], "Food"),
    "zubrowka": (0, "A name associated with a Polish vodka traditionally flavoured with bison grass.", "The label identified the product as zubrowka.", [], [], "Food"),
    "psocoptera": (0, "An order of small insects commonly called barklice or booklice.", "Psocoptera are often found in damp places.", ["booklice", "barklice"], [], "Animals"),
    "becquerel": (0, "The SI unit of radioactive activity, equal to one nuclear decay per second.", "The activity was measured in becquerels.", [], [], "Measures"),
}
def ipa(word):
    try:
        p = subprocess.run(["espeak-ng", "-q", "--ipa=3", "-v", "en-us", word], capture_output=True, text=True, timeout=4)
        return p.stdout.strip().replace("\\n", " ")[:80] if p.returncode == 0 else ""
    except Exception:
        return ""

def read_gz(name, default):
    p = DATA / name
    return gzip.decompress(p.read_bytes()).decode("utf-8") if p.exists() else default
def write_gz(name, value):
    with gzip.open(DATA / name, "wt", encoding="utf-8", compresslevel=9) as f:
        f.write(value)

core = json.loads(read_gz("core.json.gz", "{}"))
cats, pos, entries = core["cats"], core["pos"], core["e"]
existing_core = {e[0] for e in entries}
index = set(filter(None, read_gz("index.txt.gz", "").splitlines()))
valid = set(filter(None, read_gz("valid.txt.gz", "").splitlines()))
added = []
ADVANCED = {"bromocriptine", "feldenkrais", "olestra", "psocoptera", "becquerel"}
for word, (pos_id, definition, example, synonyms, antonyms, category) in WORDS.items():
    if word in index:
        continue
    if category not in cats:
        cats.append(category)
    cat_id = cats.index(category)
    pron = ipa(word)\n    tier = 2 if word in ADVANCED else 3
    sense = [pos_id, definition, example, synonyms, antonyms, cat_id, pron]
    index.add(word)
    valid.add(word)
    shard_path = DATA / f"dict-{word[0]}.json.gz"
    shard = json.loads(read_gz(shard_path.name, "[]"))
    shard.append([word, tier, [sense]])
    shard.sort(key=lambda x: x[0])
    write_gz(shard_path.name, json.dumps(shard, separators=(",", ":"), ensure_ascii=False))
    if word not in existing_core:
        entries.append([word, tier, pos_id, definition[:130], example[:110], synonyms[:3], antonyms[:2], cat_id, pron])
    added.append(word)
core["cats"] = cats
core["e"] = entries
write_gz("core.json.gz", json.dumps(core, separators=(",", ":"), ensure_ascii=False))
write_gz("index.txt.gz", "\n".join(sorted(index)))
write_gz("valid.txt.gz", "\n".join(sorted(valid)))
print("Additional vocabulary entries added:", ", ".join(added) if added else "none (already present)")
