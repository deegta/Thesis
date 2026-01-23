twitter_path = "/mount/resources3/corpora/Twitter_German/German-Twitter-raw"


if __name__ == "__main__":
    f = open(f"{twitter_path}/textonly-byyear/2023.txt", "r")
    print(f.readline(10000))
    print(f.readline(10000))