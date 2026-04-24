# Thesis
Repository for my ongoing Master's Thesis on Modelling Temporal Evaluative Properties of German Personal Name Compounds in Twitter data. See my proposal for further details.

## Repo overview
#### Data
Files containing targets (GPNCs and names). <br>
**names.txt:** final <br>
**compounds.txt:** under construction, data augmentation TBD

#### Results
Folder containing intermediate and final data augmentation results. Model results TBD.

#### Src
Folder for source code. <br>
**data_exploration.py:** Find occurrences of targets in Twitter data using pyahocorasick.

##### Data_augmentation
Folder containing scripts for data augmentation. <br>
**llm_call.py:** Use pre-trained model for target filtering. <br>
**names.py:** Join all name lists and split into first and last name. <br>
**regex_filter.py:** Searches for split names in Twitter data, following GPNC pattern. <br>
**targets.py:** Collect and join all existing GPNCs.

##### Hate
Folder for hate speech detection code.

##### Sentiment
Folder for sentiment analysis code.




## Venv
 
- source /mount/projekte50/projekte/semrel/Models/Name-Compounds/Thesis/.thesisenv/bin/activate
- Python3.12 (spacy not compatible with 3.14)

