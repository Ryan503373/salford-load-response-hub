import pandas as pd
from mens_results import completed,resolve,badge_key

def test_results():
    day=pd.Timestamp('2026-12-07')
    raw=pd.DataFrame({'Date':[day,day],'Game':['Tranmere (A)','Baseline']})
    def event(date,status='FullTime',team='mens-team'):
        return {'attributes':dict(slugTeamName=team,matchStatus=status,kickOffUTC=date,
            teamData=[dict(teamID='other',teamName='Tranmere Rovers'),dict(teamID='t3448')])}
    rows=list(completed({'data':[event('2026-12-05'),event('2026-12-06','Postponed'),
        event('2026-12-07',team='women'),event('2026-12-08','AfterPenalties')]}))
    assert len(rows)==2
    for source in [rows,[]]:
        name,date,_=resolve(raw,day,source)
        assert date==pd.Timestamp('2026-12-05') and name=='Tranmere Rovers'
        assert badge_key(name)=='tranmererovers'
    raw.Date=day+pd.Timedelta(days=12)
    assert resolve(raw,raw.Date.iloc[0],[])[0]=='Tranmere Rovers'
    assert resolve(raw,day+pd.Timedelta(days=13),[])[0]==''
