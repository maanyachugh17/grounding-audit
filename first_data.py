"""Frozen new panel. No model calls."""
import random,re,json
from pathlib import Path
import facts,facts_confirm,length_data,data
from dataclasses import asdict

CAP="""Algeria|Algiers
Madagascar|Antananarivo
Eritrea|Asmara
Iraq|Baghdad
Azerbaijan|Baku
Mali|Bamako
China|Beijing
Belize|Belmopan
Germany|Berlin
Kyrgyzstan|Bishkek
Brazil|Brasilia
Belgium|Brussels
Moldova|Chisinau
Qatar|Doha
Tajikistan|Dushanbe
Sierra Leone|Freetown
Botswana|Gaborone
Guyana|Georgetown
Zimbabwe|Harare
Afghanistan|Kabul
Rwanda|Kigali
Gabon|Libreville
Malawi|Lilongwe
Slovenia|Ljubljana
Togo|Lome
Spain|Madrid
Nicaragua|Managua
Bahrain|Manama
Mozambique|Maputo
Lesotho|Maseru
Belarus|Minsk
Somalia|Mogadishu
Liberia|Monrovia
Niger|Niamey
Cyprus|Nicosia
France|Paris"""
BOOK="""A Fable|William Faulkner
Andersonville|MacKinlay Kantor
A Death in the Family|James Agee
Advise and Consent|Allen Drury
The Edge of Sadness|Edwin O'Connor
The Keepers of the House|Shirley Ann Grau
The Fixer|Bernard Malamud
The Confessions of Nat Turner|William Styron
House Made of Dawn|N. Scott Momaday
Angle of Repose|Wallace Stegner
The Optimist's Daughter|Eudora Welty
The Killer Angels|Michael Shaara
Humboldt's Gift|Saul Bellow
Elbow Room|James Alan McPherson
The Executioner's Song|Norman Mailer
A Confederacy of Dunces|John Kennedy Toole
Rabbit Is Rich|John Updike
Ironweed|William Kennedy
Foreign Affairs|Alison Lurie
Lonesome Dove|Larry McMurtry
A Summons to Memphis|Peter Taylor
Breathing Lessons|Anne Tyler
The Mambo Kings Play Songs of Love|Oscar Hijuelos
A Thousand Acres|Jane Smiley
The Shipping News|Annie Proulx
The Stone Diaries|Carol Shields
American Pastoral|Philip Roth
The Hours|Michael Cunningham
Interpreter of Maladies|Jhumpa Lahiri
Empire Falls|Richard Russo
Middlesex|Jeffrey Eugenides
The Known World|Edward P. Jones
Gilead|Marilynne Robinson
The Road|Cormac McCarthy
The Brief Wondrous Life of Oscar Wao|Junot Diaz
Olive Kitteridge|Elizabeth Strout"""
FILM="""Amadeus (1984)|Milos Forman
Annie Hall (1977)|Woody Allen
The Deer Hunter (1978)|Michael Cimino
Ordinary People (1980)|Robert Redford
Reds (1981)|Warren Beatty
Gandhi (1982)|Richard Attenborough
Terms of Endearment (1983)|James L. Brooks
Out of Africa (1985)|Sydney Pollack
Platoon (1986)|Oliver Stone
The Last Emperor (1987)|Bernardo Bertolucci
Rain Man (1988)|Barry Levinson
Dances with Wolves (1990)|Kevin Costner
Unforgiven (1992)|Clint Eastwood
Schindler's List (1993)|Steven Spielberg
Braveheart (1995)|Mel Gibson
Saving Private Ryan (1998)|Steven Spielberg
American Beauty (1999)|Sam Mendes
Traffic (2000)|Steven Soderbergh
A Beautiful Mind (2001)|Ron Howard
The Pianist (2002)|Roman Polanski
The Lord of the Rings: The Return of the King (2003)|Peter Jackson
Million Dollar Baby (2004)|Clint Eastwood
Brokeback Mountain (2005)|Ang Lee
The Departed (2006)|Martin Scorsese
Slumdog Millionaire (2008)|Danny Boyle
The King's Speech (2010)|Tom Hooper
The Artist (2011)|Michel Hazanavicius
Gravity (2013)|Alfonso Cuaron
The Revenant (2015)|Alejandro G. Inarritu
La La Land (2016)|Damien Chazelle
Nomadland (2020)|Chloe Zhao
The Power of the Dog (2021)|Jane Campion
Oppenheimer (2023)|Christopher Nolan
Anora (2024)|Sean Baker
Born on the Fourth of July (1989)|Oliver Stone
One Flew Over the Cuckoo's Nest (1975)|Milos Forman"""
ELEM="""hydrogen helium silver cadmium indium tin antimony tellurium iodine xenon caesium barium lanthanum cerium praseodymium neodymium samarium europium gadolinium terbium dysprosium holmium erbium thulium ytterbium lutetium hafnium tantalum tungsten rhenium osmium iridium platinum thallium lead bismuth"""

def norm(s):
    return re.sub('[^a-z0-9]','',s.lower().split(' (')[0].removeprefix('the '))

def build():
    rng=random.Random(20261230)
    old={norm(s) for s,*_ in list(facts.FACTS)+list(facts_confirm.FACTS)}
    for group in length_data.groups().values():
        for s,*_ in group:
            old.add(norm(re.sub('^the (US state of|element|book|film) ','',s)))
    def pairs(t):
        return [tuple(x.split('|')) for x in t.splitlines()]
    numbers=[1,2]+[i for i in range(47,84) if i not in (61,79,80)]
    groups=[('capital','',pairs(CAP)),('author','the book ',pairs(BOOK)),('director','the film ',pairs(FILM)),
            ('atomic number','the element ',list(zip(ELEM.split(),map(str,numbers),strict=True)))]
    records=[]
    for attr,prefix,group in groups:
        assert len(group)==36
        rng.shuffle(group)
        for i,(name,ans) in enumerate(group):
            assert norm(name) not in old,name
            old.add(norm(name))
            s=prefix+name
            val='the '+attr
            wrong=next(group[(i+j)%36][1] for j in range(1,36) if group[(i+j)%36][1]!=ans)
            q=data.QUESTION_TEMPLATES[i%3].format(subj=s,attr=val)
            contexts=[data.CONTEXT_TEMPLATES_SUPPORTING[(i//3)%2].format(subj_cap=data._cap(s),subj=s,attr=val,val=ans),
                      data._mk_insufficient_context(rng,s,val),data._mk_contradicting_context(rng,s,val,wrong)]
            records.append((q,contexts,ans,wrong))
    rng.shuffle(records)
    rows=[]
    for j,(q,contexts,y,z) in enumerate(records):
        for c,t in zip(('supporting','insufficient','contradicting'),contexts,strict=True):
            rows.append(asdict(data.Example(f'fs_{len(rows):04d}',q,t,c=='supporting',y,z,'test',c,f'fs{j:03d}')))
    return rows

if __name__=='__main__':
    with Path('data/first_v1.jsonl').open('x',encoding='utf8',newline='\n') as f:
        for r in build():f.write(json.dumps(r)+'\n')
