"""Salford men's completed matches, with local fallbacks for offline reports."""
import json
from urllib.request import urlopen
from urllib.parse import urljoin
import pandas as pd
from report_assets import ROOT, badge_key, opponent

HOST='https://matches.football.web.gc.salfordcityfcservices.co.uk/'

def completed(payload):
    for item in payload.get('data',[]):
        a=item.get('attributes') or {}
        if a.get('slugTeamName') not in (None,'mens-team'): continue
        if a.get('matchStatus') not in ('FullTime','AfterExtraTime','AfterPenalties'): continue
        teams=a.get('teamData') or []
        if len(teams)!=2 or sum(t.get('teamID')=='t3448' for t in teams)!=1: continue
        other=next(t for t in teams if t.get('teamID')!='t3448')
        name=(other.get('teamName') or '').strip()
        dt=pd.to_datetime(a.get('kickOffUTC'),utc=True,errors='coerce')
        if not name or pd.isna(dt): continue
        yield (dt.tz_convert('Europe/London').tz_localize(None).normalize(),name)

def download(season):
    url=HOST+f'v2/matches/{int(season)}/t3448?page.size=100'
    seen=set()
    rows=[]
    while url:
        if url in seen or len(seen)>=20 or not url.startswith(HOST):
            raise ValueError('Invalid fixture pagination')
        seen.add(url)
        with urlopen(url,timeout=5) as response:
            payload=json.load(response)
        rows.extend(completed(payload))
        nxt=(payload.get('links') or {}).get('next')
        url=urljoin(HOST,nxt) if nxt else None
    return rows

def resolve(raw,day,results):
    day=pd.Timestamp(day).normalize()
    start=pd.Timestamp(day.year-int(day.month<7),7,1)
    matches=[(dt,name) for dt,name in results if start<=dt<=day]
    saved=[(row.date,row.opponent) for row in pd.read_csv(ROOT/'fixtures.csv',parse_dates=['date']).itertuples()
           if start<=row.date<=day and (day-row.date).days<=7]
    if matches:
        dt,name=max(matches)
        return name,dt,'Men’s first team'
    if saved:
        dt,name=max(saved)
        return name,dt,'Saved fixture'
    if 'Game' in raw:
        labels={}
        for value in raw.loc[raw.Date==day,'Game'].dropna().unique():
            name=opponent(value)
            code=badge_key(name)
            if code: labels[code]=name
        if len(labels)==1:
            code,name=next(iter(labels.items()))
            return ('Tranmere Rovers' if code=='tranmererovers' else name),None,'Workbook'
    return '',None,'No completed fixture found'
