# script to join all name lists and split into first & last name

data_path = "/mount/projekte50/projekte/semrel/Models/Name-Compounds/Thesis/Thesis/data"

targets = []

with open(f"{data_path}/names_manual.txt", 'r', encoding="utf-8") as file:
    for line in file:
        if line.lower().strip() not in targets:
            targets.append(line.lower().strip())

with open(f"{data_path}/names thesis filtered for political actors.txt", 'r', encoding="utf-8") as file:
    for line in file:
        if line.lower().strip() not in targets:
            targets.append(line.lower().strip())

with open(f"{data_path}/names milena filtered for political actors.txt", 'r', encoding="utf-8") as file:
    for line in file:
        if line.lower().strip() not in targets:
            targets.append(line.lower().strip())

# sort alphabetically
targets.sort()

# save all names into list in repo
with open(f"{data_path}/names.txt", 'w+', encoding="utf-8") as f:
    for target in targets:
        f.write('%s\n' %target)
    print("List saved successfully.")



# split into first and last names and save to extra list
names_split = []

for name in targets:
    names_split.append(name.split()[0])
    names_split.append(name.split()[-1])

# save all names into list in repo
with open(f"{data_path}/names_split.txt", 'w+', encoding="utf-8") as f:
    for target in names_split:
        f.write('%s\n' %target)
    print("List saved successfully.")


