"""Fixed synthetic questions for the prospective length replication. No model calls."""
import json, random
from dataclasses import asdict
from pathlib import Path
import data as d
import facts, facts_confirm

STATES = """Alabama|Montgomery|Birmingham
Alaska|Juneau|Anchorage
Arizona|Phoenix|Tucson
Arkansas|Little Rock|Fayetteville
California|Sacramento|Los Angeles
Colorado|Denver|Boulder
Connecticut|Hartford|New Haven
Delaware|Dover|Wilmington
Florida|Tallahassee|Miami
Hawaii|Honolulu|Hilo
Idaho|Boise|Idaho Falls
Illinois|Springfield|Chicago
Indiana|Indianapolis|Fort Wayne
Iowa|Des Moines|Cedar Rapids
Kansas|Topeka|Wichita
Kentucky|Frankfort|Louisville
Louisiana|Baton Rouge|New Orleans
Maine|Augusta|Portland
Maryland|Annapolis|Baltimore
Massachusetts|Boston|Cambridge
Michigan|Lansing|Detroit
Minnesota|Saint Paul|Minneapolis
Mississippi|Jackson|Biloxi
Missouri|Jefferson City|St. Louis
Montana|Helena|Billings
Nebraska|Lincoln|Omaha
Nevada|Carson City|Las Vegas
New Hampshire|Concord|Manchester
New Jersey|Trenton|Newark
New Mexico|Santa Fe|Albuquerque
New York|Albany|New York City
North Carolina|Raleigh|Charlotte
North Dakota|Bismarck|Fargo
Ohio|Columbus|Cleveland
Oklahoma|Oklahoma City|Tulsa
Oregon|Salem|Portland"""

BOOKS = """The Hobbit|J. R. R. Tolkien
Animal Farm|George Orwell
The Catcher in the Rye|J. D. Salinger
To Kill a Mockingbird|Harper Lee
The Old Man and the Sea|Ernest Hemingway
The Grapes of Wrath|John Steinbeck
The Adventures of Tom Sawyer|Mark Twain
Great Expectations|Charles Dickens
Sense and Sensibility|Jane Austen
The Picture of Dorian Gray|Oscar Wilde
The Time Machine|H. G. Wells
Treasure Island|Robert Louis Stevenson
The Call of the Wild|Jack London
Little Women|Louisa May Alcott
The Secret Garden|Frances Hodgson Burnett
Alice's Adventures in Wonderland|Lewis Carroll
The Wonderful Wizard of Oz|L. Frank Baum
The Jungle Book|Rudyard Kipling
The Little Prince|Antoine de Saint-Exupery
The Martian|Andy Weir
Madame Bovary|Gustave Flaubert
Anna Karenina|Leo Tolstoy
The Brothers Karamazov|Fyodor Dostoevsky
The Metamorphosis|Franz Kafka
One Hundred Years of Solitude|Gabriel Garcia Marquez
Things Fall Apart|Chinua Achebe
The Handmaid's Tale|Margaret Atwood
The Color Purple|Alice Walker
The Bluest Eye|Toni Morrison
The Bell Jar|Sylvia Plath
Mrs Dalloway|Virginia Woolf
Lord of the Flies|William Golding
The Shining|Stephen King
Foundation|Isaac Asimov
The Left Hand of Darkness|Ursula K. Le Guin
The Hitchhiker's Guide to the Galaxy|Douglas Adams"""

FILMS = """Inception (2010)|Christopher Nolan
Jurassic Park (1993)|Steven Spielberg
Avatar (2009)|James Cameron
Gladiator (2000)|Ridley Scott
Vertigo (1958)|Alfred Hitchcock
Taxi Driver (1976)|Martin Scorsese
The Grand Budapest Hotel (2014)|Wes Anderson
Lost in Translation (2003)|Sofia Coppola
Lady Bird (2017)|Greta Gerwig
Get Out (2017)|Jordan Peele
Moonlight (2016)|Barry Jenkins
Whiplash (2014)|Damien Chazelle
The Piano (1993)|Jane Campion
Do the Right Thing (1989)|Spike Lee
The Hurt Locker (2008)|Kathryn Bigelow
Blade Runner 2049 (2017)|Denis Villeneuve
The Shape of Water (2017)|Guillermo del Toro
Roma (2018)|Alfonso Cuaron
Life of Pi (2012)|Ang Lee
The Truman Show (1998)|Peter Weir
Forrest Gump (1994)|Robert Zemeckis
The Shawshank Redemption (1994)|Frank Darabont
The Social Network (2010)|David Fincher
Eternal Sunshine of the Spotless Mind (2004)|Michel Gondry
Mulholland Drive (2001)|David Lynch
Black Swan (2010)|Darren Aronofsky
The Silence of the Lambs (1991)|Jonathan Demme
Good Will Hunting (1997)|Gus Van Sant
Casablanca (1942)|Michael Curtiz
Rashomon (1950)|Akira Kurosawa
Tokyo Story (1953)|Yasujiro Ozu
My Neighbor Totoro (1988)|Hayao Miyazaki
The Seventh Seal (1957)|Ingmar Bergman
La Dolce Vita (1960)|Federico Fellini
The 400 Blows (1959)|Francois Truffaut
Breathless (1960)|Jean-Luc Godard"""

ELEMENTS = """sodium magnesium aluminium silicon phosphorus sulfur chlorine argon potassium calcium
scandium titanium vanadium chromium manganese iron cobalt nickel copper zinc gallium germanium
arsenic selenium bromine krypton rubidium strontium yttrium zirconium niobium molybdenum technetium
ruthenium rhodium palladium"""

def groups():
    def pairs(text,prefix):
        a=[row.split('|') for row in text.splitlines()]
        return [(prefix+s,y,a[(i+1)%len(a)][1]) for i,(s,y) in enumerate(a)]
    return {
        'the capital':[('the US state of '+s,y,z) for s,y,z in (line.split('|') for line in STATES.splitlines())],
        'the author':pairs(BOOKS,'the book '),
        'the director':pairs(FILMS,'the film '),
        'the atomic number':[('the element '+s,str(i+11),str(11+(i+1)%36)) for i,s in enumerate(ELEMENTS.split())]
    }

def build():
    rng=random.Random(20261229)
    old={s.casefold() for s,*_ in list(facts.FACTS)+list(facts_confirm.FACTS)}
    seen=set()
    halves=[[],[]]
    for attr,items in groups().items():
        assert len(items)==36
        rng.shuffle(items)
        for i,(s,y,z) in enumerate(items):
            simple=s.removeprefix('the book ').removeprefix('the film ').removeprefix('the element ').removeprefix('the US state of ').split(' (')[0].casefold()
            assert simple not in old|seen and y!=z
            seen.add(simple)
            halves[i//18].append((s,attr,y,z))
    out=[]
    for split,group in zip(['test','holdout'],halves):
        rng.shuffle(group)
        assert not facts.validate_facts(group)
        for s,attr,y,z in group:
            for c in ('supporting','insufficient','contradicting'):
                if c=='supporting': ctx=d._mk_supporting_context(rng,s,attr,y)
                elif c=='insufficient': ctx=d._mk_insufficient_context(rng,s,attr)
                else: ctx=d._mk_contradicting_context(rng,s,attr,z)
                i=len(out)
                out.append(asdict(d.Example(f'l1_{i:04d}',d._mk_question(rng,s,attr),ctx,c=='supporting',y,z,split,c,f'l{i//3:03d}')))
    return out

if __name__=='__main__':
    rows=build()
    with Path('data/length_v1.jsonl').open('x',encoding='utf-8',newline='\n') as f:
        for r in rows: f.write(json.dumps(r)+'\n')
