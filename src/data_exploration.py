import ahocorasick
import chardet
import json


twitter_path = "/mount/resources3/corpora/Twitter_German/German-Twitter-raw/textonly-byyear"
repo_path = "/mount/projekte50/projekte/semrel/Models/Name-Compounds/Thesis/Thesis"



def create_target_list(filename:str):
    # reads file with one target per line, puts into list of strings
    f = open(f"/{repo_path}/data/{filename}", "r", encoding="utf-8")
    targetlist = []
    for line in f:
        targetlist.append(line.strip())

    return targetlist


def build_automaton(words):
    # helper function for target_search

    A = ahocorasick.Automaton()
    for w in words:
        A.add_word(w.lower(), w)
    A.make_automaton()
    return A


def target_search(data: str, output_file: str, targets: str):
    # input datafile and targetlist, return tsv (target \t sentence)
    # ignores casing
    # TODO duplicates & retweets??

    automaton = build_automaton(targets)
    seen_pairs = set()

    with open(data, encoding="utf-8") as fin, \
         open(output_file, "w", encoding="utf-8") as fout:

        for line in fin:
            sentence = line.rstrip("\n")
            if not sentence:
                continue

            for _, matched_word in automaton.iter(sentence.casefold()):
                pair = (matched_word, sentence)
                if pair in seen_pairs:
                    continue
                seen_pairs.add(pair)
                fout.write(f"{matched_word}\t{sentence}\n")


def get_stats(file:str):
    # returns dict with target counts based on target tab sentence file
    f = open(f"/{repo_path}/results/{file}", "r", encoding="utf-8")
    stats = {}
    for line in f:
        target = line.split("\t")[0]
        if target not in stats:
            stats[target] = 1
        else:
            stats[target] += 1

    stats_sorted = dict(sorted(stats.items(), key=lambda x:x[1], reverse=True))

    # use filename and write stats to json file    
    with open(f"/{repo_path}/results/stats_{file[:-4]}.json", 'w', encoding="utf-8") as f:
        f.write(json.dumps(stats_sorted, indent=4, ensure_ascii=False))
    
    return stats_sorted





if __name__ == "__main__":
    compound_list = create_target_list("names_split.txt")
    target_search(f"{twitter_path}/2014.txt", f"{repo_path}/results/dataExploration_namesSplit_14.tsv", compound_list)
    print(get_stats("dataExploration_namesSplit_14.tsv"))
   