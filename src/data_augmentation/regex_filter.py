import re
import json

results_path = "/mount/projekte50/projekte/semrel/Models/Name-Compounds/Thesis/Thesis/results"

def regex_filter(input_file, output_file):

    with open(input_file, "r", encoding="utf-8") as f_in, \
        open(output_file, "w", encoding="utf-8") as f_out:
        
        for line in f_in:
            line = line.strip()
            if not line:
                continue
            try:
                target, sentence = line.split("\t", maxsplit=1)
            except ValueError:
                continue  # skip lines without tab

            # Build regex: min 3-char prefix + optional dash + target, end at word boundary
            pattern = re.compile(r"\b\w{3,}-?" + re.escape(target) + r"\b")

            match = pattern.search(sentence)
            if match:
                matched_text = match.group(0)
                f_out.write(matched_text + "\t" + sentence + "\n")


def get_possible_targets(file:str):
    f = open(f"/{results_path}/{file}", "r", encoding="utf-8")
    targets = []
    for line in f:
        target = line.split("\t")[0]
        if target not in targets:
            targets.append(target)

    with open(f"{results_path}/{file}_targets.txt", 'w+', encoding="utf-8") as f:
        for target in targets:
            f.write('%s\n' %target)


def get_stats(file:str):
    # returns dict with target counts based on target tab sentence file
    f = open(f"/{results_path}/{file}", "r", encoding="utf-8")
    stats = {}
    for line in f:
        target = line.split("\t")[0]
        if target not in stats:
            stats[target] = 1
        else:
            stats[target] += 1

    stats_sorted = dict(sorted(stats.items(), key=lambda x:x[1], reverse=True))

    # use filename and write stats to json file    
    with open(f"/{results_path}/stats_{file[:-4]}.json", 'w', encoding="utf-8") as f:
        f.write(json.dumps(stats_sorted, indent=4, ensure_ascii=False))
    
    return stats_sorted



if __name__=="__main__":

    #input_file = f"{results_path}/testres_namessplit_textonly_23.tsv"
    #output_file = f"{results_path}/testres_namessplit_textonly_23_filtered.tsv"
    #regex_filter(input_file, output_file)
    get_possible_targets("testres_namessplit_textonly_23_filtered.tsv")
    #get_stats("testres_namessplit_textonly_23_filtered.tsv")
    #with open(output_file, "r", encoding="utf-8") as f_in:
     #   a=0
      #  for line in f_in:
       #     print(line)
        #    a+=1
         #   if a==100:
          #      break
