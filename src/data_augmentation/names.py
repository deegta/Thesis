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

with open(f"{data_path}/politicians_wikipedia.txt", 'r', encoding="utf-8") as file:
    for line in file:
        if line.lower().strip() not in targets:
            targets.append(line.lower().strip())

# sort alphabetically
targets.sort()

# save all names into list in repo
with open(f"{data_path}/names_spellingfiltertbd.txt", 'w+', encoding="utf-8") as f:
    for target in targets:
        f.write('%s\n' %target)
    print("List saved successfully.")



# split into first and last names and save to extra list, no duplicates
names_split = []

"""
# if list from above reused
for name in targets:
    names_split.append(name.split()[0])
    names_split.append(name.split()[-1])
"""

# after manually filtering names file for spelling errors etc
names = []
with open(f"{data_path}/names.txt", 'r', encoding="utf-8") as file:
    for line in file:
        names.append(line.lower().strip())

for name in names:
    if name.split()[0] not in names_split:
        names_split.append(name.split()[0])
    if name.split()[-1] not in names_split:
        names_split.append(name.split()[-1])

# save all names into list in repo
with open(f"{data_path}/names_split.txt", 'w+', encoding="utf-8") as f:
    for target in names_split:
        f.write('%s\n' %target)
    print("List saved successfully.")


