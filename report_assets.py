import re
from pathlib import Path
from zipfile import ZipFile
from functools import lru_cache
import pandas as pd

ROOT=Path(__file__).resolve().parent
def club_key(name):
    key = re.sub(r'[^a-z0-9]', '', str(name).casefold())
    if key.endswith('afc'): key = key[:-3]
    elif key.endswith('fc'): key = key[:-2]
    aliases = {'sheffwed':'sheffieldwednesday','fleetwood':'fleetwoodtown','cheltenham':'cheltenhamtown',
               'swindon':'swindontown','rotherham':'rotherhamunited','newport':'newportcounty',
               'accrington':'accringtonstanley','shrewsbury':'shrewsburytown','oldham':'oldhamathletic',
               'salford':'salfordcity','mkdons':'miltonkeynesdons','cambridge':'cambridgeunited',
               'colchester':'colchesterunited','crewe':'crewealexandra','crawley':'crawleytown',
               'grimsby':'grimsbytown','harrogate':'harrogatetown','tranmere':'tranmererovers',
               'sunderlandu21':'sunderland','sunderlandu21s':'sunderland',
               'sunderlandunder21':'sunderland','sunderlandunder21s':'sunderland',
               'sunderlandafcu21':'sunderland','sunderlandfcu21':'sunderland'}
    return aliases.get(key,key)



def key(value):
    return re.sub('[^a-z0-9]','',str(value).casefold())

@lru_cache(maxsize=1)
def files():
    index={}
    for archive in sorted((ROOT/'assets').glob('*.zip')):
        with ZipFile(archive) as z:
            for item in z.namelist():
                p=Path(item)
                if p.suffix.lower() in ('.png','.jpg','.webp'):
                    index[p.parent.name,key(p.stem)]=(archive,item)
    return index

@lru_cache(maxsize=80)
def image(group,name):
    found=files().get((group,name))
    if found:
        with ZipFile(found[0]) as z:
            return z.read(found[1])

def portrait(name):
    k=key(name)
    return image('player_headshots',{'adebolaoluwo':'adeoluwo','danieludoh':'danudoh','zackawe':'zachawe'}.get(k,k))

def opponent(value):
    s=re.sub(r'(?i)\b(salford(?: city)?(?: fc)?|vs?\.?|home|away|h|a|at)\b|\d+\s*[-:]\s*\d+',' ',str(value))
    return s.strip(' ()-.@/')

def badge_key(name):
    s=opponent(name)
    choices=files()
    for k in [club_key(s),key(s),club_key(re.sub(r'(?i)utd\b','United',s))]:
        if ('club_badges',k) in choices:
            return k
    matches=[k for g,k in choices if g=='club_badges' and k.startswith(key(s)) and len(key(s))>=4]
    return matches[0] if len(matches)==1 else ''

