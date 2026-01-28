import ahocorasick


twitter_path = "/mount/resources3/corpora/Twitter_German/German-Twitter-raw"
repo_path = "/mount/projekte50/projekte/semrel/Models/Name-Compounds/Thesis/Thesis"



def create_target_list(filename:str):
    # reads file with one target per line, puts into list of strings
    f = open(f"/{repo_path}/data/{filename}", "r")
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


def target_search(data: str, output_file: str,targets: str):
    # input datafile and targetlist, return tsv (target \t sentence)
    # ignores casing

    automaton = build_automaton(targets)

    with open(data, encoding="utf-8") as fin, \
         open(output_file, "w", encoding="utf-8") as fout:

        for line in fin:
            sentence = line.rstrip("\n")
            if not sentence:
                continue

            for _, matched_word in automaton.iter(sentence.casefold()):
                fout.write(f"{matched_word}\t{sentence}\n")




if __name__ == "__main__":
    compound_list = create_target_list("Eventive-PN-Compounds-List_2022_03_15.txt")
    name_list = create_target_list("List-of-personal-names_2022_03_15.txt")
    target_search(f"{twitter_path}/textonly-byyear/2023.txt", f"{repo_path}/results/testres_pnc.tsv", compound_list)
    target_search(f"{twitter_path}/textonly-byyear/2023.txt", f"{repo_path}/results/testres_names.tsv", name_list)

