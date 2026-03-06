# script to collect and save all targets from all existing lists
# deletes whitespace at beginning and end, lowercases everything

repo_path = "/mount/projekte50/projekte/semrel/Models/Name-Compounds/Thesis/Thesis"
milena_path = "/mount/projekte50/projekte/semrel/Models/Name-Compounds/Listen"
bachelor_path = "/mount/projekte50/projekte/semrel/Models/Name-Compounds/Thesis (Bachelor)/data/compounds.txt"
ACL_path = "/mount/projekte50/projekte/semrel/Models/Name-Compounds/Thesis/Thesis/data/pnc_targets ACL.txt"
milena1 = f"{milena_path}/PNCompounds_Sabine_Sabine_Milena_2022_11_17_compounds.txt"
milena2 = f"{milena_path}/Eventive-PN-Compounds-List_2022_03_15.txt"

targets = []

with open(milena1, 'r') as file:
    for line in file:
        targets.append(line.lower().strip())


with open(milena2, 'r') as file:
    for line in file:
        if line.lower().strip() not in targets:
            targets.append(line.lower().strip())

with open(bachelor_path, 'r') as file:
    for line in file:
        if line.lower().strip() not in targets:
            targets.append(line.lower().strip())


print(len(targets))

# sort alphabetically
targets.sort()

# save all targets into list in repo
with open(f"{repo_path}/data/compounds.txt", 'w+') as f:
    for target in targets:
        f.write('%s\n' %target)
    print("List saved successfully.")
