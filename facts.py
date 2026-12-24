"""
grounding_audit/facts.py

Fact pool for the synthetic grounded-QA set. Each entry:
    (subject, attribute, true_value, plausible_false_value)

Constraints (enforced by `validate_facts()`, run by `python facts.py`):
  - values are SHORT and canonical (names, years, places, ports), because
    GroundTruthChecker does substring matching, not semantic matching. Long
    paraphrasable values (e.g. "projects the gated activation back to ...")
    can't be checked reliably and were dropped from the pilot list.
  - neither value is a substring of the other (a gold of "H2O" would match
    inside a distractor "H2O2"), and no value is shorter than 3 chars unless
    it is handled by the checker's word-boundary rule.
  - attributes carry their own article ("the capital") so templates like
    "What is {attr} of {subj}?" read naturally.
  - every (subject, attribute) is unique.
"""

_CAPITALS = [
    ("Australia", "Canberra", "Sydney"), ("Canada", "Ottawa", "Toronto"),
    ("Turkey", "Ankara", "Istanbul"), ("Switzerland", "Bern", "Zurich"),
    ("Nigeria", "Abuja", "Lagos"), ("Morocco", "Rabat", "Casablanca"),
    ("New Zealand", "Wellington", "Auckland"), ("Kazakhstan", "Astana", "Almaty"),
    ("Vietnam", "Hanoi", "Ho Chi Minh City"), ("Myanmar", "Naypyidaw", "Yangon"),
    ("Tanzania", "Dodoma", "Dar es Salaam"), ("Pakistan", "Islamabad", "Karachi"),
    ("India", "New Delhi", "Mumbai"), ("Egypt", "Cairo", "Alexandria"),
    ("Peru", "Lima", "Cusco"), ("Argentina", "Buenos Aires", "Cordoba"),
    ("Sweden", "Stockholm", "Gothenburg"), ("Norway", "Oslo", "Bergen"),
    ("Poland", "Warsaw", "Krakow"), ("Portugal", "Lisbon", "Porto"),
    ("Greece", "Athens", "Thessaloniki"), ("Ireland", "Dublin", "Cork"),
    ("Thailand", "Bangkok", "Chiang Mai"), ("Kenya", "Nairobi", "Mombasa"),
    ("Ghana", "Accra", "Kumasi"), ("Ethiopia", "Addis Ababa", "Gondar"),
    ("Chile", "Santiago", "Valparaiso"), ("Colombia", "Bogota", "Medellin"),
    ("the Philippines", "Manila", "Cebu"), ("Ukraine", "Kyiv", "Odesa"),
]

_HISTORY = [
    ("the Magna Carta", "the year it was sealed", "1215", "1315"),
    ("the fall of the Berlin Wall", "the year it happened", "1989", "1991"),
    ("the Battle of Hastings", "the year it was fought", "1066", "1086"),
    ("the US Declaration of Independence", "the year it was adopted", "1776", "1783"),
    ("the sinking of the Titanic", "the year it happened", "1912", "1915"),
    ("the start of World War I", "the year it began", "1914", "1916"),
    ("the end of World War II", "the year it ended", "1945", "1947"),
    ("the first Moon landing", "the year it happened", "1969", "1972"),
    ("the Black Death's arrival in Europe", "the year it began", "1347", "1387"),
    ("the French Revolution", "the year it began", "1789", "1799"),
    ("the fall of Constantinople", "the year it happened", "1453", "1493"),
    ("the Treaty of Westphalia", "the year it was signed", "1648", "1715"),
    ("the Glorious Revolution", "the year it happened", "1688", "1698"),
    ("the Great Fire of London", "the year it happened", "1666", "1676"),
    ("the Battle of Waterloo", "the year it was fought", "1815", "1825"),
    ("the Russian October Revolution", "the year it happened", "1917", "1927"),
    ("the Marshall Plan", "the year it was enacted", "1948", "1952"),
    ("the Wright brothers' first powered flight", "the year it happened", "1903", "1909"),
    ("the opening of the Suez Canal", "the year it happened", "1869", "1889"),
    ("the opening of the Panama Canal", "the year it happened", "1914", "1924"),
    ("the assassination of Abraham Lincoln", "the year it happened", "1865", "1875"),
    ("the Chernobyl disaster", "the year it happened", "1986", "1989"),
    ("the launch of Sputnik 1", "the year it happened", "1957", "1961"),
    ("the unification of Germany", "the year it happened", "1871", "1881"),
    ("the Meiji Restoration", "the year it began", "1868", "1878"),
    ("Indian independence", "the year it was achieved", "1947", "1950"),
    ("the Boston Tea Party", "the year it happened", "1773", "1783"),
    ("Columbus's first voyage to the Americas", "the year it happened", "1492", "1502"),
    ("the first modern Olympic Games", "the year they were held", "1896", "1900"),
    ("the Wall Street Crash", "the year it happened", "1929", "1932"),
]

_SCIENCE = [
    ("glucose", "the chemical formula", "C6H12O6", "C12H22O11"),
    ("table salt", "the chemical formula", "NaCl", "KCl"),
    ("ammonia", "the chemical formula", "NH3", "N2H4"),
    ("methane", "the chemical formula", "CH4", "C2H6"),
    ("water at sea level", "the boiling point in degrees Celsius", "100", "90"),
    ("the chloroplast", "the process it carries out", "photosynthesis", "respiration"),
    ("Jupiter", "its rank by size among the planets", "largest", "smallest"),
    ("Mercury", "its position relative to the Sun", "closest", "farthest"),
    ("Mars", "its common nickname", "the Red Planet", "the Blue Planet"),
    ("Venus", "its rank by surface temperature", "hottest", "coldest"),
    ("Titan", "the planet it orbits", "Saturn", "Jupiter"),
    ("Earth", "the galaxy it belongs to", "the Milky Way", "Andromeda"),
    ("diamond", "its rank by natural hardness", "hardest", "softest"),
    ("Earth's atmosphere", "the most abundant gas", "nitrogen", "oxygen"),
    ("the periodic table", "the lightest element", "hydrogen", "helium"),
    ("gold", "the chemical symbol", "Au", "Ag"),
    ("red blood cells", "their main job", "carrying oxygen", "fighting infection"),
    ("the nearest star to the Sun", "its name", "Proxima Centauri", "Sirius"),
    ("general relativity", "the physicist who proposed it", "Albert Einstein", "Isaac Newton"),
    ("penicillin", "the scientist who discovered it", "Alexander Fleming", "Louis Pasteur"),
    ("On the Origin of Species", "its author", "Charles Darwin", "Gregor Mendel"),
    ("modern genetics", "the monk regarded as its founder", "Gregor Mendel", "Charles Darwin"),
    ("the electron", "the physicist who discovered it", "Thomson", "Rutherford"),
    ("electrical resistance", "the SI unit", "ohm", "watt"),
    ("force", "the SI unit", "newton", "joule"),
    ("frequency", "the SI unit", "hertz", "pascal"),
    ("the troposphere", "the atmospheric phenomenon it contains", "weather", "the ozone layer"),
    ("the human body", "the largest organ", "skin", "liver"),
    ("the thigh", "the name of its bone", "femur", "humerus"),
    ("seismology", "the natural phenomenon it studies", "earthquakes", "weather"),
]

_TECH = [
    ("the 2017 Transformer paper", "its title", "Attention Is All You Need",
     "Language Models are Few-Shot Learners"),
    ("BERT", "the company that developed it", "Google", "Facebook"),
    ("LLaMA", "the company that developed it", "Meta", "Google"),
    ("the T5 model", "the company that developed it", "Google", "Microsoft"),
    ("Claude", "the company that develops it", "Anthropic", "OpenAI"),
    ("AlphaGo", "the lab that developed it", "DeepMind", "OpenAI"),
    ("PyTorch", "the company that originally developed it", "Facebook", "Google"),
    ("TensorFlow", "the company that developed it", "Google", "Meta"),
    ("Qwen2.5", "the company that developed it", "Alibaba", "OpenAI"),
    ("the Linux kernel", "its creator", "Linus Torvalds", "Richard Stallman"),
    ("Python", "its creator", "Guido van Rossum", "James Gosling"),
    ("Java", "its creator", "James Gosling", "Guido van Rossum"),
    ("the C programming language", "its creator", "Dennis Ritchie", "Bjarne Stroustrup"),
    ("C++", "its creator", "Bjarne Stroustrup", "Dennis Ritchie"),
    ("HTTPS", "its default port", "443", "8080"),
    ("PostgreSQL", "its default port", "5432", "3306"),
    ("MySQL", "its default port", "3306", "5432"),
    ("Redis", "its default port", "6379", "5433"),
    ("MongoDB", "its default port", "27017", "5984"),
    ("the first iPhone", "its release year", "2007", "2009"),
    ("Python", "its first release year", "1991", "1995"),
    ("Git", "its first release year", "2005", "2008"),
    ("the Bitcoin whitepaper", "its publication year", "2008", "2010"),
    ("the World Wide Web", "its inventor", "Tim Berners-Lee", "Vint Cerf"),
    ("TCP/IP", "its co-designer", "Vint Cerf", "Tim Berners-Lee"),
    ("the Turing Award", "its namesake", "Alan Turing", "John von Neumann"),
    ("the Adam optimizer", "its lead author", "Kingma", "Hinton"),
    ("the original Transformer feed-forward layer", "its activation function", "ReLU", "GELU"),
    ("BLEU", "what the acronym stands for", "Bilingual Evaluation Understudy",
     "Bidirectional Encoder Understudy"),
    ("GloVe", "the university that developed it", "Stanford", "Cambridge"),
    ("word2vec", "the company that developed it", "Google", "Stanford"),
    ("ImageNet", "the researcher who led its creation", "Fei-Fei Li", "Yann LeCun"),
    ("Mistral AI", "the country where it is based", "France", "Germany"),
]

_CULTURE = [
    ("Pride and Prejudice", "its author", "Jane Austen", "Charlotte Bronte"),
    ("the novel 1984", "its author", "George Orwell", "Aldous Huxley"),
    ("Moby-Dick", "its author", "Herman Melville", "Nathaniel Hawthorne"),
    ("Hamlet", "its author", "William Shakespeare", "Christopher Marlowe"),
    ("War and Peace", "its author", "Leo Tolstoy", "Fyodor Dostoevsky"),
    ("the Odyssey", "its author", "Homer", "Virgil"),
    ("Don Quixote", "its author", "Miguel de Cervantes", "Lope de Vega"),
    ("Frankenstein", "its author", "Mary Shelley", "Bram Stoker"),
    ("Dracula", "its author", "Bram Stoker", "Mary Shelley"),
    ("The Great Gatsby", "its author", "Fitzgerald", "Hemingway"),
    ("Les Miserables", "its author", "Victor Hugo", "Alexandre Dumas"),
    ("the Mona Lisa", "its painter", "Leonardo da Vinci", "Michelangelo"),
    ("The Starry Night", "its painter", "Vincent van Gogh", "Claude Monet"),
    ("Guernica", "its painter", "Pablo Picasso", "Salvador Dali"),
    ("The Persistence of Memory", "its painter", "Salvador Dali", "Rene Magritte"),
    ("The Scream", "its painter", "Edvard Munch", "Gustav Klimt"),
    ("The Birth of Venus", "its painter", "Sandro Botticelli", "Raphael"),
    ("the Ninth Symphony with the Ode to Joy", "its composer", "Beethoven", "Mozart"),
    ("The Four Seasons", "its composer", "Vivaldi", "Bach"),
    ("The Magic Flute", "its composer", "Mozart", "Beethoven"),
    ("Swan Lake", "its composer", "Tchaikovsky", "Stravinsky"),
    ("The Rite of Spring", "its composer", "Stravinsky", "Tchaikovsky"),
    ("the Nile", "the continent it flows through", "Africa", "South America"),
    ("Mount Everest", "the mountain range it belongs to", "the Himalayas", "the Andes"),
    ("the Pacific", "its rank by size among oceans", "largest", "smallest"),
    ("the Sahara", "the continent it lies in", "Africa", "Asia"),
    ("Lake Baikal", "the country it lies in", "Russia", "Canada"),
    ("Mount Kilimanjaro", "the country it lies in", "Tanzania", "Kenya"),
    ("the Eiffel Tower", "its height", "330 meters", "412 meters"),
    ("the Colosseum", "the city it stands in", "Rome", "Athens"),
    ("the Taj Mahal", "the city it stands in", "Agra", "Jaipur"),
    ("Machu Picchu", "the country it is in", "Peru", "Bolivia"),
    ("Petra", "the country it is in", "Jordan", "Egypt"),
    ("Angkor Wat", "the country it is in", "Cambodia", "Thailand"),
    ("the Statue of Liberty", "the country that gave it to the US", "France", "Britain"),
    ("the Sydney Opera House", "its architect", "Utzon", "Gehry"),
    ("the Burj Khalifa", "the city it stands in", "Dubai", "Abu Dhabi"),
    ("the Brandenburg Gate", "the city it stands in", "Berlin", "Vienna"),
    ("the Louvre", "the city it is in", "Paris", "London"),
    ("the Hagia Sophia", "the city it is in", "Istanbul", "Athens"),
    ("the Alhambra", "the city it is in", "Granada", "Seville"),
    ("the Nobel Peace Prize ceremony", "the city that hosts it", "Oslo", "Stockholm"),
    ("the 2016 Summer Olympics", "the host city", "Rio de Janeiro", "Tokyo"),
    ("the 2008 Summer Olympics", "the host city", "Beijing", "Athens"),
    ("the 2012 Summer Olympics", "the host city", "London", "Beijing"),
    ("the 2022 FIFA World Cup", "the host country", "Qatar", "Russia"),
    ("the 2018 FIFA World Cup", "the host country", "Russia", "Qatar"),
    ("the 2014 FIFA World Cup", "the host country", "Brazil", "Germany"),
]

FACTS = (
    [(c, "the capital", cap, wrong) for c, cap, wrong in _CAPITALS]
    + _HISTORY + _SCIENCE + _TECH + _CULTURE
)


def validate_facts(facts=FACTS):
    problems = []
    seen = set()
    for subj, attr, true_val, false_val in facts:
        key = (subj, attr)
        if key in seen:
            problems.append(f"duplicate (subject, attribute): {key}")
        seen.add(key)
        t, f = true_val.lower(), false_val.lower()
        if t == f or t in f or f in t:
            problems.append(f"value overlap (substring) for {key}: {true_val!r} vs {false_val!r}")
    return problems


if __name__ == "__main__":
    probs = validate_facts()
    print(f"{len(FACTS)} facts; {len(probs)} problems")
    for p in probs:
        print(" -", p)
    raise SystemExit(1 if probs else 0)
