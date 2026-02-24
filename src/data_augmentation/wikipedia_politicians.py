import requests
from bs4 import BeautifulSoup

repo_path = "/mount/projekte50/projekte/semrel/Models/Name-Compounds/Thesis/Thesis"
API_URL = "https://de.wikipedia.org/w/api.php"
PAGE_TITLE = "Liste_der_deutschen_Regierungsmitglieder_seit_1949"

headers = {
    "User-Agent": "Thesis (bla@bla.com)"
}

params = {
    "action": "parse",
    "page": PAGE_TITLE,
    "format": "json",
    "prop": "text"
}

response = requests.get(API_URL, headers=headers, params=params)
response.raise_for_status()

data = response.json()

# Extract HTML content from API response
html_content = data["parse"]["text"]["*"]

soup = BeautifulSoup(html_content, "html.parser")
# Find the content area with the list
content = soup.find("div", {"class": "mw-parser-output"})

# print content
print("SOOOOOOOOOUUUUUUUUUUUUPPPPPPPPPPPPPPPPPPPPPPPPPPP")
print(content)

politicians = []

for li in content.find_all("li"):

    # Get only direct children (not nested links later in text)
    for child in li.children:
        if child.name == "a" and child.get("href", "").startswith("/wiki/"):
            name = child.get_text(strip=True)
            politicians.append(name)
            break  # stop after first valid link

# Deduplicate and sort
politicians = sorted(set(politicians))

# Write to a text file
with open(f"{repo_path}/data/politicians_wikipedia.txt", "w", encoding="utf-8") as f:
    for p in politicians:
        f.write(p + "\n")

print(f"Extracted {len(politicians)} names to politicians.txt")