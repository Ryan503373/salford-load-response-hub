import io
import pandas as pd
import streamlit as st
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape,A4
from reportlab.lib.styles import ParagraphStyle
from xml.sax.saxutils import escape
st.set_page_config(page_title='Salford City FC | Load Response',layout='wide')
from report_assets import image, portrait, badge_key, files
from mens_results import download, resolve

def club_badge():
    return image('club_badges','salfordcity')

st.markdown("""<style>
    .stApp {background:#0d1117;color:#f4f5f7;}
    [data-testid="stSidebar"] {background:#151c25;border-right:1px solid #293343;}
    /* Page controls first, navigation next, shared settings last. */
    [data-testid="stSidebarContent"] {display:flex;flex-direction:column;}
    [data-testid="stSidebarHeader"] {order:0;}
    [data-testid="stSidebarUserContent"] {order:1;}
    [data-testid="stLayoutWrapper"]:has(> .st-key-report_navigation),
    .st-key-report_navigation {order:90;}
    .st-key-report_navigation [data-testid="stPageLink"] {
        background:transparent;border:0;padding:0;
    }
    .st-key-report_navigation h3 {font-size:16px;color:#ff9a50 !important;}

    [data-testid="stSidebarUserContent"] > [data-testid="stVerticalBlock"] {
        display:flex;flex-direction:column;
    }
    [data-testid="stLayoutWrapper"]:has(> .st-key-shared_workbook_admin),
    .st-key-shared_workbook_admin {order:100;}
    [data-testid="stLayoutWrapper"]:has(> .st-key-shared_workbook_status),
    .st-key-shared_workbook_status {order:101;}
    [data-testid="stLayoutWrapper"]:has(> .st-key-shared_squad_controls),
    .st-key-shared_squad_controls {order:102;}
    /* Spacious navigation cards, scoped to navigation so admin controls stay compact. */
    .st-key-report_navigation {padding:1rem .65rem .8rem;}
    .st-key-report_navigation ul {padding-left:0;padding-right:0;}
    .st-key-report_navigation li {margin:5px 0;}
    .st-key-report_navigation a {
        display:flex;align-items:center;gap:12px;min-height:52px;
        width:100%;box-sizing:border-box;padding:12px 14px;
        border:1px solid #2c3b4d;border-radius:11px;background:#1b2633;
        color:#e6edf5;text-decoration:none;transition:background .15s,border-color .15s;
    }
    .st-key-report_navigation a span {font-size:15px;font-weight:600;line-height:1.35;}
    .st-key-report_navigation a span:not([data-testid="stIconMaterial"]) {
        white-space:normal;overflow:visible;text-overflow:clip;
    }
    .st-key-report_navigation a [data-testid="stIconMaterial"],
    .st-key-report_navigation a [data-testid="stIconEmoji"] {
        font-size:28px !important;min-width:30px;width:30px;height:30px;
        line-height:30px;flex-shrink:0;color:#ff9a50;
    }
    .st-key-report_navigation a:hover {background:#27364a;border-color:#ff9a50;}
    .st-key-report_navigation a[aria-current="page"],
    .st-key-report_navigation a[aria-disabled="true"] {
        background:#433021;border-color:#ff913d;box-shadow:inset 4px 0 0 #ff913d;color:#fff;
    }
    .st-key-report_navigation a:focus-visible {outline:2px solid #ffb77f;outline-offset:3px;}
    [data-testid="stSidebarNavSectionHeader"] {
        color:#ff9a50;font-size:12px;font-weight:800;letter-spacing:.06em;
        text-transform:uppercase;margin-top:20px;padding:10px 8px 5px;
    }
    [data-testid="stSidebarNavItems"] {max-height:none;overflow:visible;}
    @media (prefers-reduced-motion: reduce) {
        .st-key-report_navigation a {transition:none;}
    }
    [data-testid="stHeader"] {background:rgba(13,17,23,.94);}
    .block-container {padding-top:2.5rem;padding-bottom:3rem;max-width:1600px;}
    h1,h2,h3 {color:#f4f5f7 !important;letter-spacing:-.025em;}
    h1 {font-size:2.4rem !important;}
    [data-testid="stCaptionContainer"] {color:#aab6c6;}
    [data-testid="stVerticalBlockBorderWrapper"] {border-radius:16px;}
    [data-testid="stMetric"] {background:#151e29;border:1px solid #293748;border-radius:12px;padding:16px;}
    [data-testid="stMetricLabel"] {color:#aab6c6;}
    [data-testid="stMetricValue"] {color:#f4f5f7;font-size:1.7rem;}
    [data-testid="stPageLink"] {background:#202d3c;border:1px solid #3d5169;border-radius:9px;padding:4px 10px;}
    [data-testid="stPageLink"]:hover {background:#334153;border-color:#ff831e;}
    button[kind="primary"] {background:#ed7822;color:#10151b;border:0;}
    .welcome-eyebrow {color:#ff9a50;font-size:12px;font-weight:700;letter-spacing:.16em;margin:8px 0 12px;}
    .welcome-intro {color:#b8c4d4;font-size:17px;max-width:780px;line-height:1.6;margin-bottom:24px;}
    .report-description {color:#b8c4d4;line-height:1.6;min-height:54px;}
    .report-tag {color:#ff9a50;font-size:11px;font-weight:700;letter-spacing:.1em;margin-bottom:10px;}
    .card{background:#151c25;border:1px solid #39434c;border-radius:12px;padding:18px;text-align:center;min-height:160px;}
    .muted{color:#adb5bf;font-size:13px;}
    
.st-key-report_navigation button {min-height:46px;width:100%;justify-content:flex-start;background:#1b2633;border:1px solid #2c3b4d;color:#e6edf5;}
.st-key-report_navigation button[kind="primary"] {background:#433021;border-color:#ff913d;box-shadow:inset 4px 0 #ff913d;color:white;}
.st-key-report_navigation button [data-testid="stIconMaterial"] {color:#ff913d;font-size:24px;}
.st-key-home_page_grid button {min-height:112px;background:linear-gradient(115deg,#202e40,#151e29)!important;border:1px solid #39495e!important;border-radius:14px!important;gap:18px!important;}
.st-key-home_page_grid button:hover {border-color:#ff913d!important;background:#263549!important;}
.st-key-home_page_grid button [data-testid="stIconMaterial"] {color:#ff913d!important;font-size:30px!important;width:34px!important;height:34px!important;line-height:34px!important;flex-shrink:0;margin-right:10px;}
.st-key-home_page_grid button p {font-size:18px;font-weight:650;color:#f4f5f7;}
</style>""",unsafe_allow_html=True)
logo=club_badge()
a,b=st.columns([1,10])
with a:
    if logo: st.image(logo,width=88)
with b:
    st.markdown('<div class="welcome-eyebrow">SALFORD CITY FC / PERFORMANCE DEPARTMENT</div>',unsafe_allow_html=True)
    st.title('Load Response Hub')
st.divider()
import hashlib
import hmac
import time

pages={'Player Overview':'insights','Post-Match Response':'monitor_heart'}
def go(p):
    st.session_state.load_page=p

def logout():
    st.session_state.clear()

def configured_password(setting='ADMIN_PASSWORD'):
    try:
        value=st.secrets.get(setting,'')
    except FileNotFoundError:
        return ''
    return value if isinstance(value,str) and value.strip() else ''

def authenticated(secret):
    return bool(secret and hmac.compare_digest(st.session_state.get('_admin_tag',b''),
        hashlib.sha256(secret.encode()).digest()))

secret=configured_password()
admin=authenticated(secret)
if not admin and '_admin_tag' in st.session_state:
    logout()
if st.session_state.get('load_page') not in (*pages,'Admin'):
    go('Home')
page=st.session_state.load_page
with st.sidebar.container(key='report_navigation'):
    for p,icon in {'Home':'home',**pages,'Admin':'admin_panel_settings'}.items():
        st.button(p,icon=':material/'+icon+':',key='nav_'+p,use_container_width=True,
                  type='primary' if page==p else 'secondary',on_click=go,args=(p,))
if page=='Home':
    with st.container(key='home_page_grid'):
        for col,(p,icon) in zip(st.columns(2),pages.items()):
            col.button(p,icon=':material/'+icon+':',key='launch_'+p,use_container_width=True,on_click=go,args=(p,))
if admin:
    st.sidebar.button('Sign out',on_click=logout,icon=':material/logout:',use_container_width=True)
if page=='Home': st.stop()
if page=='Admin' and not admin:
    st.subheader(page)
    if not secret:
        st.info('Admin access is awaiting configuration.')
        st.stop()
    with st.form('admin_login',clear_on_submit=True):
        attempt=st.text_input('Admin password',type='password')
        submit=st.form_submit_button('Sign in',type='primary')
    if submit:
        now=time.monotonic()
        if now<st.session_state.get('_retry_after',0):
            st.warning('Please wait before trying again.')
        elif hmac.compare_digest(attempt.encode(),secret.encode()):
            st.session_state['_admin_tag']=hashlib.sha256(attempt.encode()).digest()
            st.session_state.pop('_failures',None)
            st.rerun()
        else:
            failures=st.session_state.get('_failures',0)+1
            st.session_state['_failures']=failures
            st.session_state['_retry_after']=now+min(60,2**min(6,failures-1))
            st.error('Incorrect password.')
    st.stop()
import base64
import json
import uuid
from urllib.request import Request,urlopen
from msk import MARKERS, RULES, marker_name, response_status

from urllib.error import HTTPError, URLError

class StorageConfigError(Exception):
    pass

def storage(payload=None,metadata=False):
    url='https://vnrmutaalrleemvbgwhy.supabase.co'
    key=str(st.secrets.get('SUPABASE_SECRET_KEY','')).strip()
    if not key:
        raise StorageConfigError('Missing SUPABASE_SECRET_KEY. Add it at the top of this app’s Streamlit Secrets, above any section headings.')
    if not key.startswith('sb_secret_'):
        raise StorageConfigError('SUPABASE_SECRET_KEY must be a server secret starting with sb_secret_ from the Salford Performance Hub project.')
    headers={'apikey':key,'Accept':'application/json','Content-Type':'application/json','Cache-Control':'no-cache'}
    if payload is not None:
        if not authenticated(configured_password()):
            raise PermissionError
        headers['Prefer']='resolution=merge-duplicates,return=minimal'
        query='on_conflict=singleton'
    else:
        query='singleton=eq.1&public_reports=is.true&select=revision,filename,published_at'+('' if metadata else ',content_base64')
    req=Request(url+'/rest/v1/msk_workbook?'+query,headers=headers,
                data=json.dumps(payload).encode() if payload is not None else None)
    with urlopen(req,timeout=30) as response:
        body=response.read()
    return (json.loads(body) or [None])[0] if body else None

@st.cache_data(max_entries=4,ttl=600,show_spinner=False)
def load(data):
    if not data or len(data)>20*1024*1024:
        raise ValueError
    for header in (0,1):
        try:
            if data.startswith(b'PK') or b'\x00' in data: raise ValueError
            d=pd.read_csv(io.BytesIO(data),header=header,encoding='utf-8-sig')
        except pd.errors.ParserError:
            continue
        d.columns=d.columns.str.strip()
        if {'Name','Date'}<=set(d.columns):
            break
    else:
        raise ValueError
    if not d.columns.is_unique: raise ValueError
    d=d.dropna(subset=['Name','Date'],how='all').copy()
    d['Name']=d.Name.fillna('').astype(str).str.strip()
    dates=d.Date.astype(str).str.strip()
    iso=dates.str.match(r'^\d{4}-\d{2}-\d{2}')
    d['Date']=pd.to_datetime(dates.where(iso),errors='coerce').fillna(
        pd.to_datetime(dates.where(~iso),dayfirst=True,errors='coerce')).dt.normalize()
    metrics=[c for c in d.columns if marker_name(c)]
    for c in metrics: d[c]=pd.to_numeric(d[c],errors='coerce').replace([float('inf'),-float('inf')],float('nan'))
    if not metrics or not d[metrics].notna().any().any() or d.Date.isna().any() or d.Name.eq('').any():
        raise ValueError
    for c in ['Game','Slump - Right','Slump - Left']:
        if c not in d: d[c]=''
    return d,metrics

def prepare_upload(data,filename):
    if not data or len(data)>20*1024*1024:
        raise ValueError
    if filename.lower().endswith('.xlsx'):
        frame=pd.read_excel(io.BytesIO(data),sheet_name='Raw Data',header=1)
        data=frame.to_csv(index=False,date_format='%Y-%m-%d').encode('utf-8-sig')
    elif not filename.lower().endswith('.csv'):
        raise ValueError
    frame,tests=load(data)
    keep=['Name','Date','Game','Slump - Right','Slump - Left']+tests
    clean=frame[keep].to_csv(index=False,date_format='%Y-%m-%d').encode('utf-8-sig')
    preview,tests=load(clean)
    return clean,preview,tests

if page=='Admin':
    st.header('Admin')
    st.caption('Manage the shared file for Player Overview and Post-Match Response.')
    if st.session_state.pop('published_ok',False):
        st.success('Saved. Both reports now use the updated data.')
    try:
        current=storage(metadata=True)
    except StorageConfigError as exc:
        st.error(str(exc))
        st.stop()
    except HTTPError as exc:
        reason={401:'Supabase rejected the key. Check it belongs to Salford Performance Hub and is still active.',
                403:'Supabase denied access to the MSK table. Check server permissions.',
                404:'The MSK table is unavailable through the Supabase Data API.'}.get(exc.code,'Supabase could not complete the request. Retry shortly.')
        st.error(f'{reason} (HTTP {exc.code})')
        st.button('Retry connection')
        st.stop()
    except (URLError,TimeoutError,OSError):
        st.error('Could not reach Supabase. Check the connection and retry.')
        st.button('Retry connection')
        st.stop()
    except Exception:
        st.error('Unexpected storage response. Check the Streamlit app logs.')
        st.button('Retry connection')
        st.stop()
    with st.container(border=True):
        st.subheader('Current file')
        if current:
            st.text(current['filename'])
            st.caption(pd.Timestamp(current['published_at']).tz_convert('Europe/London').strftime('Published %d %b %Y at %H:%M %Z'))
        else:
            st.info('No file published yet.')
    upload=st.file_uploader('Upload Markers file',type=['csv','xlsx'],key='upload_'+str(st.session_state.get('upload_id',0)))
    st.caption('Choose your Load Response workbook (.xlsx) or a Markers CSV. Include the full history. Only marker data from Raw Data is saved.')
    if upload:
        data=upload.getvalue()
        try:
            data,preview,tests=prepare_upload(data,upload.name)
        except Exception:
            st.error('Could not validate this file. Check the headings, names, dates, numeric marker results and 20 MB size limit. The saved file is unchanged.')
            st.stop()
        a,b,c=st.columns(3)
        a.metric('Players',preview.Name.nunique())
        b.metric('Test dates',preview.Date.nunique())
        c.metric('Latest test',preview.Date.max().strftime('%d %b %Y'))
        st.dataframe(preview[['Name','Date']+tests].sort_values('Date',ascending=False).head(5),hide_index=True)
        if current: st.warning('Publishing replaces the entire shared file, including earlier test dates.')
        st.warning('Anyone who opens this public hub can view player names, MSK results and slump findings and download PDFs. Only publish data approved for public release.')
        if st.button('Update reports for everyone',type='primary',key='publish_'+hashlib.sha256(data).hexdigest()):
            revision=str(uuid.uuid4())
            try:
                storage({'singleton':1,'public_reports':True,'revision':revision,'filename':upload.name,
                         'published_at':pd.Timestamp.now(tz='UTC').isoformat(),
                         'content_base64':base64.b64encode(data).decode()})
                if storage(metadata=True)['revision']!=revision: raise ValueError
            except Exception:
                st.error('Publication could not be confirmed. Reload Admin and check the current file before retrying.')
                st.stop()
            st.session_state.upload_id=st.session_state.get('upload_id',0)+1
            st.session_state.published_ok=True
            st.rerun()
    st.stop()

try:
    current=storage(metadata=True)
    if not current:
        st.info('No Markers file has been published yet.')
        st.stop()
    if st.session_state.get('revision')!=current['revision']:
        snapshot=storage()
        content=base64.b64decode(snapshot['content_base64'],validate=True)
        load(content)
        st.session_state.update(revision=snapshot['revision'],content=content)
        for k in ('full_squad_key','full_squad_pdf'): st.session_state.pop(k,None)
    f=io.BytesIO(st.session_state.content)
    d,metrics=load(f.getvalue())
except Exception:
    st.error('Unable to load the shared file. Ask the admin to check shared storage.')
    st.stop()
@st.fragment(run_every='30s')
def watch_published_file(rendered_revision):
    try:
        latest=storage(metadata=True)
    except Exception:
        st.caption('Unable to check for updates. Retrying in 30 seconds.')
        return
    if not latest or latest['revision']!=rendered_revision:
        st.rerun()

watch_published_file(st.session_state.revision)
st.sidebar.button('Refresh reports',icon=':material/refresh:',use_container_width=True)
daily=d.groupby(['Name','Date'],as_index=False)[metrics].mean()

@st.cache_data(ttl=1800,show_spinner=False)
def mens_results(season):
    return download(season)

def match_labels(dates,start,end):
    from report_assets import ROOT
    saved=pd.read_csv(ROOT/'fixtures.csv',parse_dates=['date'])
    games=dict(zip(saved.date,saved.opponent))
    offset=pd.Timedelta(days=2)
    start,end=pd.Timestamp(start),pd.Timestamp(end)
    targets=[start-offset,end]
    # Completed fixtures missing from the original offline schedule.
    for date,name in [
        ('2026-08-08','Shrewsbury Town'),('2026-10-17','Crawley Town'),
        ('2026-10-20','Bristol Rovers'),('2026-10-26','Walsall'),
        ('2026-10-31','Exeter City'),('2026-11-07','Carlisle United'),
        ('2026-11-14','Northampton Town'),('2026-11-21','Accrington Stanley'),
        ('2026-11-24','Sunderland U21'),('2026-11-28','Gillingham'),
        ('2026-12-12','Colchester United')]:
        games.setdefault(pd.Timestamp(date),name)
    for season in sorted({t.year-int(t.month<7) for t in targets}):
        try:
            games.update(mens_results(season))
        except (OSError,ValueError,TypeError,KeyError,AttributeError):
            pass
    tests=set(dates)
    axis={t:'' for t in tests}
    for dt,name in games.items():
        if start<=dt<=end or dt+offset in tests:
            axis[dt+offset]=name
    return dict(sorted(axis.items()))

def fixture_rows(q,axis):
    return q.set_index('Date').reindex(list(axis)).rename_axis('Date').reset_index()

def marker_card(q,title,cols,games):
    import re
    def side(m):
        match=re.search(r'[\s_–-]+(left|right|l|r)$',m.strip(),re.I)
        return ('Left' if match[1][0].lower()=='l' else 'Right') if match else 'Result'
    def fmt(v):
        return '—' if pd.isna(v) else f'{v:.1f}'
    actual=q
    if games:
        q=fixture_rows(q,games)
        games=list(games.values())
    dates=list(q.Date)
    width=max(1120,90+len(q)*(21 if games else 12))
    bottom=365 if games else 230
    low=q[cols].min().min()
    high=q[cols].max().max()
    if pd.isna(low):
        low=high=0.0
    pad=max(.5,(high-low)*.12)
    low-=pad
    high+=pad
    def y(v): return 195-172*(v-low)/(high-low)
    def x(i):
        if games: return 57+(width-85)*(i+.5)/len(q)
        return width/2 if len(q)==1 else 57+(width-85)*(dates[i]-dates[0]).days/(dates[-1]-dates[0]).days
    svg=[f'<svg width="100%" viewBox="0 0 {width} {bottom}">']
    for k in range(4):
        v=low+(high-low)*k/3
        svg.append(f'<path d="M48 {y(v)} H{width-18}" stroke="#354354"/><text x="4" y="{y(v)+4}">{fmt(v)}</text>')
    for i,t in enumerate(dates):
        if games:
            label=escape(str(games[i])) or t.strftime('%d %b')
            svg.append(f'<text transform="translate({x(i)+4} 207) rotate(-78)" text-anchor="end" fill="#f4f5f7">{label}</text>')
        elif i in (0,len(q)-1):
            svg.append(f'<text x="{x(i)}" y="218" text-anchor="middle">{t:%d %b}</text>')
    severity=0
    details=[]
    for m in sorted(cols,key=side):
        limb=side(m)
        colour='#ff913d' if limb=='Right' else '#f4f5f7'
        avg=actual[m].iloc[:-1].mean()
        now=actual[m].iloc[-1]
        level={'Amber':1,'Red':2}.get(response_status(m,now,avg,None),0)
        severity=max(level,severity)
        change='' if pd.isna(now-avg) else f' · {now-avg:+.2f}'+(' cm' if title=='KTW' else '°')
        ink=['#aab6c6','#ffc15b','#ff586b'][level]
        details.append(f'<div style="color:{colour}">{limb} &nbsp; {fmt(now)}<small style="color:{ink}">Avg {fmt(avg)}{change}</small></div>')
        if pd.notna(avg):
            svg.append(f'<path d="M48 {y(avg)} H{width-18}" stroke="{colour}" stroke-dasharray="6 6" stroke-dashoffset="{6 if limb=="Right" else 0}"/>')
        prev=None
        for i,v in enumerate(q[m]):
            if pd.isna(v):
                if not games or dates[i] in set(actual.Date): prev=None
                continue
            pos=f'{x(i)} {y(v)}'
            if prev:
                svg.append(f'<path d="M{prev} L{pos}" stroke="{colour}" stroke-width="{3 if limb=="Right" else 4}"/>')
            game=escape(str(games[i])) if games else ''
            tip=f'{dates[i]:%d %b %Y} · {limb} {fmt(v)}'+(f' · {game} ({dates[i]-pd.Timedelta(days=2):%d %b})' if game else '')
            svg.append(f'<circle cx="{x(i)}" cy="{y(v)}" r="{5 if limb=="Right" else 6}" fill="{colour}"><title>{tip}</title></circle>')
            prev=pos
    accent=['#344456','#ffc15b','#ff586b'][severity]
    flag=['','AMBER','RED'][severity]
    return (f'<section style="border-color:{accent}"><div class="bar"><b>{title}</b>{"".join(details)}'
            f'<span style="background:{accent}">{flag}</span></div>'
            f'<article><div style="min-width:{max(850,width-140)}px">{"".join(svg)}</svg></div></article></section>')

def player_picture(name):
    from PIL import Image
    import base64
    face=portrait(name)
    if face:
        try:
            with Image.open(io.BytesIO(face)) as photo:
                photo.load()
                mime=Image.MIME[photo.format]
            encoded=base64.b64encode(face).decode('ascii')
            return face,f'<img alt="" src="data:{mime};base64,{encoded}" style="width:100%;height:100%;object-fit:cover;object-position:center top;border-radius:50%;display:block">'
        except (OSError,ValueError,KeyError):
            pass
    return b'',escape(''.join(w[0] for w in name.split())[:2].upper())

def individual_markers():
    import streamlit.components.v1 as components
    heading,export=st.columns([3,1])
    heading.header('Player Overview')
    a,b,c=st.columns([2,1,1])
    name=a.selectbox('Player',sorted(d.Name.unique()),key='marker_player')
    cols=[m for m in metrics if marker_name(m)]
    q=daily.loc[daily.Name==name].dropna(subset=cols,how='all').sort_values('Date')
    if q.empty:
        st.info('No marker results for this player.')
        return
    start=b.date_input('Start date',q.Date.min().date(),format='DD/MM/YYYY')
    end=c.date_input('End date',q.Date.max().date(),format='DD/MM/YYYY')
    labels=st.toggle('Show every game on the axis',value=True)
    if start>end:
        st.warning('Start date must be on or before end date.')
        return
    q=q[q.Date.between(pd.Timestamp(start),pd.Timestamp(end))]
    if q.empty:
        st.info('No tests in this date range.')
        return
    games=match_labels(q.Date,start,end) if labels else {}
    face,picture=player_picture(name)
    count=len(q)
    header=f"""<header>
      <div class="portrait">{picture}</div>
      <div class="identity"><strong>Salford City FC <em>/</em> Performance Department</strong>
      <h2>{escape(name.upper())}</h2>
      <div class="meta">Latest test <b>{q.Date.iloc[-1]:%d %b %Y}</b><em>·</em>{count} testing {'date' if count==1 else 'dates'}</div></div>
      <div class="legend"><span>Left</span><span>Right</span><span>Prior average</span></div>
    </header>"""
    groups=[(title,[m for m in cols if marker_name(m)==title]) for title in MARKERS]
    groups=[g for g in groups if g[1]]
    slump=[]
    raw=d[(d.Name==name)&d.Date.between(pd.Timestamp(start),pd.Timestamp(end))]
    period=f'{start:%d %b %Y} - {end:%d %b %Y}'
    report=full_squad_pdf(q,raw,cols,q.Date.iloc[-1],None,period=period,labels=tuple(games.items()),player_face=face)
    export.download_button('Download PDF',report,f'SCFC_Player_Overview_{"_".join(name.split())}_{start}_{end}.pdf',
                           'application/pdf',icon=':material/download:',type='primary',use_container_width=True)
    for side in ['Left','Right']:
        col='Slump - '+side
        if col in raw:
            counts=raw[col].dropna().astype(str).value_counts()
            slump.append(f'<p>Slump {side} history &nbsp; | &nbsp; '+(', '.join(f'{escape(k)} {v}' for k,v in counts.items()) or 'No records')+'</p>')
    css="""<style>
    body{background:#0d1117;color:#aab6c6;font:13px Arial;margin:12px}
    section{background:#151e29;border:2px solid #344456}
    .bar{display:grid;grid-template-columns:1fr 1.45fr 1.45fr 80px;align-items:center;background:#233143;
         padding:10px 14px;color:white;font:bold 16px Arial;gap:8px;min-height:26px}
    small{font:14px Arial;margin-left:16px}
    span{text-align:center;color:#111821;border-radius:5px;font-size:12px;padding:4px 8px}span:empty{visibility:hidden}
    article{overflow-x:auto;scrollbar-color:#52647a #151e29}
    svg{display:block;width:100%}text{fill:#b9c5d4;font-size:13px}
    circle:hover{stroke:#ffb573;stroke-width:3px;cursor:crosshair}
    body{margin:0}header{margin:0}
    @media(max-width:940px){small{display:block;margin:4px 0 0;font-size:12px}}
    @media(max-width:600px){.bar{grid-template-columns:1fr 1fr;font-size:14px}.bar b{grid-column:1}.bar span{grid-column:2;grid-row:1;justify-self:end}}
    </style>"""
    profile_css="""<style>
    *{box-sizing:border-box}
    body{margin:0;font:14px Arial,sans-serif;color:#b9c5d4}
    header{display:flex;align-items:center;gap:18px;padding:16px 20px;background:linear-gradient(105deg,#1c293a,#111923);
      border:1px solid #334357;border-left:4px solid #ff913d;border-radius:12px}
    .portrait{flex:0 0 76px;width:76px;height:76px;overflow:hidden;border-radius:50%;
      border:2px solid #ff913d;background:#29394b;color:#ff913d;text-align:center;font:bold 23px/72px Arial}
    .portrait img{display:block;width:100%;height:100%;object-fit:cover;object-position:center top}
    .identity{min-width:0}
    strong{display:block;color:#ff9b52;text-transform:uppercase;letter-spacing:1.25px;font-size:11px}
    h2{margin:6px 0;color:#f7f9fc;font-size:24px;line-height:1.1;overflow-wrap:anywhere}
    em{font-style:normal;padding:0 6px}
    .meta b{color:#f7f9fc;font-weight:500;margin-left:4px}
    .legend{display:flex;gap:18px;margin-left:auto;font-size:13px;white-space:nowrap}
    .legend span:before{content:"";display:inline-block;width:18px;margin:0 7px 4px 0;border-top:3px solid #f4f5f7}
    .legend span:nth-child(2):before{border-color:#ff913d}
    .legend span:last-child:before{border-top:2px dashed #aab6c6}
    @media(max-width:810px){.legend{display:none}}
    @media(max-width:520px){header{padding:12px 9px;gap:10px}.portrait{flex-basis:56px;width:56px;height:56px;line-height:52px}
      strong{font-size:9px;letter-spacing:.5px}h2{font-size:18px}.meta{font-size:12px}em{padding:0 2px}}
    </style>"""
    components.html(profile_css+header,height=124,scrolling=True)
    with st.expander('How to read the charts'):
        st.caption('White shows the left limb and orange shows the right. Dashed lines show each limb’s average across earlier tests in the selected range. Flags compare the latest result with that average.')
        if labels:
            st.caption('Dots above opponents show tests taken two days after the game. A date on its own marks an unmatched test. Scroll sideways to see more fixtures.')
    for heading,tests in [('Mobility & Flexibility',MARKERS[:3]),('Hamstring & Hip',MARKERS[3:])]:
        selected=[(t,ms) for t,ms in groups if t in tests]
        if selected:
            st.subheader(heading)
        for t,ms in selected:
            card=marker_card(q,t,ms,games)
            components.html(css+card+"""
            <script>
            const chart=document.querySelector('svg');
            const base=chart.viewBox.baseVal.width;
            function fitChart(){
                const scale=chart.clientWidth/base; if(!scale) return;
                chart.style.height=chart.viewBox.baseVal.height+'px';
                chart.setAttribute('preserveAspectRatio','none');
                for(const el of chart.querySelectorAll('text,circle')){
                    const original=el.dataset.original ?? el.getAttribute('transform') ?? '';
                    el.dataset.original=original;
                    const x=Number(el.getAttribute('x') || el.getAttribute('cx') || 0);
                    const adjust='translate('+x+' 0) scale('+(1/scale)+' 1) translate('+(-x)+' 0)';
                    if(original){
                        const rotate=original.indexOf('rotate');
                        el.setAttribute('transform',original.slice(0,rotate)+' '+adjust+' '+original.slice(rotate));
                    }else el.setAttribute('transform',adjust);
                }
            }
            new ResizeObserver(fitChart).observe(chart);
            fitChart();
            </script>""",height=490 if labels else 355,scrolling=True)
    if slump:
        st.markdown('#### Slump history')
        for line in slump:
            st.markdown(line,unsafe_allow_html=True)

@st.cache_data(show_spinner=False)
def full_squad_pdf(daily, raw, metrics, day, logo, fixture=None, badge=None, fixture_date='',period=None,labels=(),player_face=None):
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.utils import ImageReader
    import math
    out=io.BytesIO()
    c=canvas.Canvas(out,pagesize=A4)
    W,H=A4
    orange='#ff913d'; white='#f4f5f7'; grey='#aab6c6'
    data=daily[daily.Date<=day].sort_values('Date')
    raw=raw[raw.Date<=day]
    def txt(x,y,v,size=9,color=white,bold=False):
        c.setFillColor(colors.HexColor(color));c.setFont('Helvetica-Bold' if bold else 'Helvetica',size);c.drawString(x,y,str(v))
    def header(title,sub,player_name=None):
        c.setFillColor(colors.HexColor('#0d1117'));c.rect(0,0,W,H,fill=1,stroke=0)
        if player_name:
            avatar(player_name,51,H-46,23)
        elif logo:
            try: c.drawImage(ImageReader(io.BytesIO(logo)),28,H-67,40,40,mask='auto',preserveAspectRatio=True)
            except Exception: pass
        txt(80,H-30,'SALFORD CITY FC / PERFORMANCE DEPARTMENT',10,orange,True)
        txt(80,H-51,title,19,white,True);txt(80,H-65,sub,9,grey)
        c.setStrokeColor(colors.HexColor('#39434c'));c.rect(18,32,W-36,H-48,fill=0,stroke=1)
        c.setStrokeColor(colors.HexColor(orange));c.line(28,H-78,W-28,H-78)
        txt(28,20,'CONFIDENTIAL | LOAD RESPONSE',8,grey);txt(W-55,20,str(c.getPageNumber()),8,orange)
    def val(v): return '—' if pd.isna(v) else f'{v:.1f}'
    import re
    from reportlab.lib.utils import simpleSplit
    date=pd.Timestamp(day).strftime('%d %b %Y')
    groups={}
    sides={}
    titles={}
    for m in metrics:
        match=re.search(r'[\s_–-]+(left|right|l|r)$',m,re.I)
        label=marker_name(m)
        if label:
            sides[m]=match[1][0].upper() if match else ''
            groups.setdefault(label,[]).append(m)
            titles[m]=label
    gs=[sorted(groups[label],key=lambda m:sides[m]) for label in MARKERS if label in groups]
    metrics=[m for ms in gs for m in ms]
    tested=data.loc[(data.Date==day) & data[metrics].notna().any(axis=1),'Name']
    if tested.empty:
        raise ValueError('No numeric KTW, SLR, AKE, MHFAKE or hip internal rotation results on '+date+'.')
    eligible=data[data.Name.isin(tested) & data[metrics].notna().any(axis=1)]
    histories={n:q for n,q in eligible.groupby('Name')}
    scores={}
    notes={}
    ranks={}
    for n,q in histories.items():
        now=q[q.Date==day]
        before=q[q.Date<day]
        notes[n]=[]
        for m in metrics:
            v=now[m].iloc[0] if len(now) else float('nan')
            a=before[m].dropna()
            avg=a.mean()
            delta=v-avg
            result=response_status(m,v,avg,None)
            level={'Red':2,'Amber':1}.get(result,0)
            scores[n,m]=(v,delta,level)
            if level:
                side={'L':'left','R':'right','':''}[sides[m]]
                unit=' cm' if titles[m]=='KTW' else '°'
                note=f'{result} | {titles[m]} {side}'.strip()+f' fell by {-delta:.2f}{unit} (mean {val(avg)}, current {val(v)}).'
                notes[n].append((-level,note))
        notes[n].sort()
        levels=[max(scores[n,m][2] for m in ms) for ms in gs]
        ranks[n]=(levels.count(2),levels.count(1))
    names=sorted(histories,key=lambda n:(-ranks[n][0],-ranks[n][1],n.casefold()))
    flagged=[n for n in names if notes[n]]
    palette=['#263343','#ffc15b','#bb3040']
    def box(x,y,w,h,col):
        c.setFillColor(colors.HexColor(col));c.rect(x,y,w,h,fill=1,stroke=0)
    def fit(x,y,s,width,size=9,col=white,bold=False):
        length=c.stringWidth(s,'Helvetica-Bold' if bold else 'Helvetica',size)
        txt(x,y,s,size*min(1,width/max(1,length)),col,bold)
    def status(n):
        return 'RED' if ranks[n][0] else 'AMBER' if notes[n] else ''
    def centre(cx,y,label,size,col=white,max_width=500):
        size=min(size,size*max_width/max(1,c.stringWidth(label,'Helvetica-Bold',size)))
        txt(cx-c.stringWidth(label,'Helvetica-Bold',size)/2,y,label,size,col,True)

    def avatar(name,cx,cy,r):
        face=player_face if period and player_face is not None else portrait(name)
        c.saveState()
        c.setFillColor(colors.HexColor('#2b3b4e'))
        c.circle(cx,cy,r,fill=1,stroke=0)
        if face:
            reader=ImageReader(io.BytesIO(face))
            iw,ih=reader.getSize()
            scale=2*r/min(iw,ih)
            path=c.beginPath()
            path.circle(cx,cy,r)
            c.clipPath(path,stroke=0)
            c.drawImage(reader,cx-iw*scale/2,cy+r-ih*scale,iw*scale,ih*scale,mask='auto')
        else:
            centre(cx,cy-r*.3,''.join(w[0] for w in name.split()[:2]),r*.79,orange)
        c.restoreState()

    if period is None:
        opponent_name=fixture if fixture is not None else resolve(raw,day,[])[0]
        opposition=image('club_badges',badge if badge is not None else badge_key(opponent_name))
        W,H=landscape(A4)
        c.setPageSize((W,H))
        box(0,0,W,H,'#0d1116')
        box(0,H-4,W,4,orange)
        centre(W/2,H-82,'PERFORMANCE DEPARTMENT / MATCH DAY REPORT',14,orange)
        centre(W/2,H-145,'POST-MATCH LOAD RESPONSE',45,white,W-104)
        box(50,H-370,W-100,192,'#181d24')
        for cx,club,crest in [(W*.245,'SALFORD CITY FC',logo),(W*.755,(opponent_name or 'Opponent unavailable').upper(),opposition)]:
            if crest:
                c.drawImage(ImageReader(io.BytesIO(crest)),cx-58,H-308,116,116,preserveAspectRatio=True,mask='auto')
            else:
                centre(cx,H-259,''.join(w[0] for w in club.split()[:3]) if opponent_name else '—',25,grey)
            centre(cx,H-353,club,17,white,280)
        centre(W/2,H-263,'VS',30,orange)
        match_day=pd.to_datetime(fixture_date,format='%d %b %Y',errors='coerce')
        if pd.notna(match_day):
            c.setFillColor(colors.HexColor(grey))
            c.setFont('Helvetica',19)
            c.drawCentredString(W/2,H-411,match_day.strftime('%d %B %Y'))
        centre(W/2,H-439,'MSK REVIEW  /  '+pd.Timestamp(day).strftime('%d %B %Y').upper(),12,orange)
        c.showPage()
        W=max(landscape(A4)[0],200+len(gs)*91)
        H=max(landscape(A4)[1],246+len(names)*24)
        c.setPageSize((W,H))
        header('MSK RESPONSE  /  SQUAD',date+'   |   Results shown as left / right. The larger drop sets the cell colour.')
        reds=sum(bool(ranks[n][0]) for n in names)
        cards=[('PLAYERS TESTED',len(names),white),('TO REVIEW',len(flagged),orange),
               ('RED',reds,'#ff8190'),('AMBER ONLY',len(flagged)-reds,palette[1])]
        width=(W-56+6)/4
        for i,(label,count,col) in enumerate(cards):
            x=28+i*width
            box(x,H-131,width-6,42,'#192431')
            box(x,H-131,3,42,col)
            txt(x+12,H-117,count,20,col,True)
            txt(x+49,H-113,label,9,white,True)
        cw=(W-196)/len(gs)
        rh=min(33,(H-246)/len(names))
        def centred(x,y,label,size,col,bold=True):
            font='Helvetica-Bold' if bold else 'Helvetica'
            txt(x+(cw-c.stringWidth(label,font,size))/2,y,label,size,col,bold)
        box(28,H-172,W-56,31,'#293849')
        txt(39,H-160,'PLAYER',9,orange,True)
        for j,ms in enumerate(gs):
            centred(168+j*cw,H-160,titles[ms[0]],9,white)
        for i,n in enumerate(names):
            y=H-173-(i+1)*rh
            bg=['#151c25','#1b2633'][i%2]
            box(28,y,W-56,rh-1,bg)
            avatar(n,49,y+(rh-1)/2,min(12,(rh-5)/2))
            fit(67,y+rh/2-3.5,n,99,10,white,True)
            if notes[n]: box(28,y,3,rh-1,palette[2 if ranks[n][0] else 1])
            for j,ms in enumerate(gs):
                entries={sides[m]:val(v)+('*' if pd.notna(v) and pd.isna(z) else '') for m in ms for v,z,_ in [scores[n,m]]}
                value=entries.get('') or ' / '.join(entries.get(s,'—') for s in ('L','R'))
                level=max(scores[n,m][2] for m in ms)
                x=168+j*cw
                comparable=any(pd.notna(scores[n,m][1]) for m in ms)
                if comparable:
                    c.setFillColor(colors.HexColor(palette[level] if level else '#17463c'))
                    c.roundRect(x+4,y+2,cw-8,rh-5,4,fill=1,stroke=0)
                centred(x,y+rh/2-3.5,value,10,'#201600' if level==1 else white,bool(level))
        for x,col,label in [(30,'#32836c','GREEN   Within limits'),(175,palette[1],'AMBER   KTW >1 to 2 cm   /   Angles 5–10°'),(460,palette[2],'RED   KTW >2 cm   /   Angles >10°')]:
            box(x,58,10,10,col);txt(x+15,60,label,8,white,True)
        txt(30,42,'Drops vs each limb’s earlier season average.    —  No result on review date      *  No earlier result for this limb.    Colour reflects the largest drop with a baseline.',8,grey)
        c.showPage()
        W,H=A4
        comments=[(n,simpleSplit(' '.join(t for _,t in notes[n]),'Helvetica',9,W-129)) for n in flagged]
        H=max(H,177+sum(47+12*len(lines) for _,lines in comments))
        c.setPageSize((W,H))
        header('PLAYERS TO REVIEW',date+'   |   Automated comments based on each player’s earlier testing dates')
        y=H-95
        if not comments: txt(32,y-18,'No measured drops reached the review threshold.',11,white,True)
        for n,lines in comments:
            height=40+12*len(lines)
            box(28,y-height,W-56,height,'#192431')
            level=2 if ranks[n][0] else 1
            box(28,y-height,4,height,palette[level])
            avatar(n,60,y-height/2,19)
            fit(88,y-20,n,W-190,11,white,True)
            txt(W-89,y-20,status(n),9,'#ff8188' if level==2 else palette[1],True)
            for i,line in enumerate(lines): txt(88,y-36-12*i,line,9)
            y-=height+7
        unavailable=sum(all(pd.isna(scores[n,m][1]) for m in metrics) for n in names)
        txt(30,55,f'Players without comparable results: {unavailable}. Missing tests cannot trigger a flag.',8,grey)
        txt(30,41,'Flags describe changes in test results. They do not predict injury.',8,grey)
        c.showPage()
    def plot(q,ms,x,y,w,h):
        c.saveState()
        severity=max(scores[n,m][2] for m in ms)
        accent=['#344456','#ffc15b','#ff586b'][severity]
        box(x,y,w,h,'#151e29')
        box(x,y+h-25,w,25,'#233143')
        fit(x+10,y+h-17,titles[ms[0]],w-92,11,white,True)
        if severity:
            c.setFillColor(colors.HexColor(accent))
            c.roundRect(x+w-65,y+h-20,55,15,4,fill=1,stroke=0)
            txt(x+w-(46 if severity==2 else 52),y+h-15,'RED' if severity==2 else 'AMBER',8,'#111821',True)
        c.setStrokeColor(colors.HexColor(accent))
        c.setLineWidth(2.3 if severity else .6)
        c.rect(x,y,w,h,stroke=1,fill=0)
        observed=set(q.Date)
        if labels:
            q=fixture_rows(q,dict(labels))
        allv=q[ms].stack()
        if allv.empty and not labels:
            txt(x+10,y+h/2,'No recorded results',9,grey)
            c.restoreState()
            return
        lo,hi=(0.,0.) if allv.empty else (float(allv.min()),float(allv.max()))
        pad=max((hi-lo)*.12,.5)
        lo-=pad
        hi+=pad
        extra=49 if labels else 0
        l=x+36; b=y+53+extra; pw=w-49; ph=h-88-extra
        if period:
            b=y+(58 if labels else 20)
            ph=y+h-33-b
        def ordinate(v):
            return b+ph*(float(v)-lo)/(hi-lo)
        for k in range(4):
            yy=b+ph*k/3
            c.setStrokeColor(colors.HexColor('#354354'))
            c.setLineWidth(.55)
            c.line(l,yy,l+pw,yy)
            txt(x+7,yy-2,f'{lo+(hi-lo)*k/3:.1f}',7,grey)
        dates=list(q.Date)
        span=max(1,(dates[-1]-dates[0]).days)
        def point_x(i):
            if labels:
                return l+pw*(i+.5)/len(dates)
            return l+pw*(dates[i]-dates[0]).days/span if len(dates)>1 else l+pw/2
        if labels:
            for i,dt in enumerate(dates):
                label=labels[i][1] or dt.strftime('%d %b')
                c.saveState()
                c.translate(point_x(i)+2,b-5)
                if period:
                    label=label.replace('Sheffield Wednesday','Sheff Wed').replace('Sunderland Under 21','Sunderland U21').replace('Accrington Stanley','Accrington').replace('Northampton Town','Northampton').replace('Chesterfield FC','Chesterfield')
                    label=label.replace(' United',' Utd')
                c.rotate(78)
                c.setFillColor(colors.HexColor(grey))
                c.setFont('Helvetica',min(8,pw/len(dates)*.85,52/max(1,c.stringWidth(label,'Helvetica',1))))
                c.drawRightString(0,0,label)
                c.restoreState()
        else:
            txt(l,b-11,dates[0].strftime('%d %b'),7,grey)
            if len(dates)>1:
                txt(l+pw-25,b-11,dates[-1].strftime('%d %b'),7,grey)
            if len(dates)>4:
                txt(l+pw/2-12,b-11,(dates[0]+(dates[-1]-dates[0])/2).strftime('%d %b'),7,grey)
        averages=q.loc[q.Date<day,ms].mean()
        for j,m in enumerate(ms):
            col=white if sides[m]=='L' else orange
            avg=averages[m]
            if pd.notna(avg):
                c.setStrokeColor(colors.HexColor(col))
                c.setDash([4,6],5*j)
                c.setLineWidth(1)
                c.line(l,ordinate(avg),l+pw,ordinate(avg))
                c.setDash()
            v,z,level=scores[n,m]
            label={'L':'Left','R':'Right','':'Result'}[sides[m]]
            cx=x+10+j*w/len(ms)
            if not period: fit(cx,y+23,f'{label}   {val(v)}',w/len(ms)-17,9,col,True)
            detail='Avg  '+val(avg)
            if pd.notna(z): detail+=f'    {z:+.2f}'+(' cm' if titles[m]=='KTW' else '°')
            if period:
                cx=x+162+j*(w-244)/len(ms)
                fit(cx,y+h-17,f'{label}   {val(v)}',(w-244)/len(ms)*.32,10,col,True)
                fit(cx+82,y+h-17,detail,(w-244)/len(ms)-90,9,['#c9d2de','#ffc15b','#ff7987'][level],bool(level))
            else: fit(cx,y+9,detail,w/len(ms)-17,8,accent if level else grey,bool(level))
        for m in ms:
            left=sides[m]=='L'
            col=white if left else orange
            c.setStrokeColor(colors.HexColor(col))
            c.setFillColor(colors.HexColor(col))
            c.setLineWidth((2.5 if left else 1.5)+(.5 if period else 0))
            prev=None
            for i,(dt,v) in enumerate(zip(dates,q[m])):
                if pd.isna(v):
                    if dt in observed: prev=None
                    continue
                xx=point_x(i)
                yy=ordinate(v)
                if prev: c.line(*prev,xx,yy)
                c.circle(xx,yy,(3 if left else 2)+(dt==day)+(.8 if period else 0),fill=1,stroke=0)
                prev=(xx,yy)
        c.restoreState()
    if period:
        W,H=landscape(A4)
        c.setPageSize((W,H))
        n=names[0]
        q=histories[n]
        by_title={titles[g[0]]:g for g in gs}
        for number,(heading,tests) in enumerate([
                ('MOBILITY & FLEXIBILITY',MARKERS[:3]),
                ('HAMSTRING & HIP',MARKERS[3:])],1):
            header(n.upper(),f'{period}   |   {len(q)} testing dates   |   Latest test {date}   |   Dashed lines show prior averages',n)
            txt(W-245,H-34,f'PLAYER OVERVIEW    /    0{number} OF 02',10,orange,True)
            txt(W-245,H-53,heading,12,white,True)

            if labels:
                txt(225,18,'Opposition marks MD+2. Dates mark other tests. Fixtures without a dot have no recorded score.',8,grey)
            bottom=40 if number==1 else 144
            step=(H-80-bottom)/len(tests)
            for j,title in enumerate(tests):
                y=H-80-(j+1)*step
                if title in by_title:
                    plot(q,by_title[title],28,y,W-56,step-8)
                else:
                    box(28,y,W-56,step-8,'#151e29')
                    txt(40,y+step/2,title+'   /   No recorded results',10,grey)
            if number==2:
                box(28,40,W-56,96,'#151e29')
                txt(40,117,'SLUMP HISTORY',10,orange,True)
                for i,side in enumerate(['Left','Right']):
                    col='Slump - '+side
                    counts=raw[col].dropna().astype(str).value_counts() if col in raw else {}
                    txt(40,94-24*i,side,10,white if i==0 else orange,True)
                    fit(85,94-24*i,'   /   '.join(f'{k}  {v}' for k,v in counts.items()) or 'No records',225,9,grey)
                txt(340,117,'LATEST FLAGS   /   '+date.upper(),10,orange,True)
                flags=[(level,m,z) for m,(_,z,level) in ((m,scores[n,m]) for m in metrics) if level]
                if not flags:
                    txt(340,94,'No flagged drops' if any(pd.notna(scores[n,m][1]) for m in metrics) else 'No comparable results',10,white)
                for i,(level,m,z) in enumerate(sorted(flags,reverse=True)):
                    unit=' cm' if titles[m]=='KTW' else '°'
                    fit(340+230*(i//5),101-13*(i%5),f'{"RED" if level==2 else "AMBER"}    {m}    {z:+.2f}{unit}',222,9,'#ff7987' if level==2 else '#ffc15b',True)
            c.showPage()
        c.save()
        return out.getvalue()
    rows=max(1,math.ceil(len(gs)/2))
    grow=max(0,len(labels)*9-217)
    W+=2*grow
    H=max(A4[1],160+rows*127)
    c.setPageSize((W,H))
    step=min(226,(H-160)/rows)
    for n in names:
        q=histories[n]
        tag=status(n) or ('No flagged drops' if any(pd.notna(scores[n,m][1]) for m in metrics) else 'No comparable results')
        header(n.upper(),f'{date}   |   {tag}   |   {len(q)} testing dates   |   Dashed lines show each limb’s average before the review date',n)
        for j,ms in enumerate(gs):
            x=28+(j%2)*(273+grow)
            y=H-90-(j//2+1)*step
            w=539+2*grow if j==len(gs)-1 and j%2==0 else 266+grow
            plot(q,ms,x,y,w,step-9)
        for i,side in enumerate(['Left','Right']):
            col='Slump - '+side
            if col in raw:
                counts=raw.loc[raw.Name==n,col].dropna().astype(str).value_counts()
                fit(30,55-13*i,'Slump '+side+' history   |   '+(', '.join(f'{k}: {v}' for k,v in counts.items()) or 'No records'),W-60,8,grey)
        c.showPage()
    c.save();return out.getvalue()
if page=='Player Overview':
    individual_markers()
    st.stop()
st.header(page)
day=st.columns([1,2])[0].selectbox('Review date',sorted(d.Date.unique(),reverse=True),format_func=lambda x:pd.Timestamp(x).strftime('%d %b %Y'))
prior=daily[daily.Date<day]; current=daily[daily.Date==day]
rows=[]
for _,r in current.iterrows():
    hist=prior[prior.Name==r.Name]
    for m in metrics:
        v=r[m]; h=hist[m].dropna(); avg=h.mean(); sd=h.std(); z=(v-avg)/sd if len(h)>=3 and sd>0 else float('nan')
        if pd.notna(v): rows.append({'Player':r.Name,'Test':m,'Current':v,'Average':avg,'Change':v-avg,'Z':z,'Baseline dates':len(h)})
review=pd.DataFrame(rows,columns=['Player','Test','Current','Average','Change','Z','Baseline dates'])

review['Status']=[response_status(r.Test,r.Current,r.Average,r.Z) for r in review.itertuples()]
flag_colours={'Red':'#b72640','Amber':'#935800','Review':'#75401e'}
flagged_results=review[review.Status.isin(flag_colours)].copy()
if not flagged_results.empty:
    flagged_results=flagged_results.sort_values('Status',key=lambda col: col.map({'Red':0,'Amber':1,'Review':2}),kind='stable')
review_date=pd.Timestamp(day)
try:
    results=mens_results(review_date.year-int(review_date.month<7))
except (OSError,ValueError,TypeError,KeyError,AttributeError):
    results=[]
auto_name,match_date,source=resolve(d,day,results)
fixture_date=match_date.strftime('%d %b %Y') if match_date is not None else ''
fixtures=[auto_name] if auto_name else []
st.markdown('**'+review_date.strftime('%d %B %Y')+'**'+(' · '+auto_name if auto_name else ''))
from msk import player_history, review_grid, side_difference
def summary(frame):
    a,b,c,e=st.columns(4)
    a.metric('Players tested',frame.Player.nunique())
    b.metric('Test results',len(frame))
    c.metric('Flagged results',int((frame.Status.isin(flag_colours)).sum()))
    e.metric('Baseline unavailable',int(frame.Status.isin(['No history','Insufficient baseline']).sum()))
def pdf(frame):
    out=io.BytesIO(); doc=SimpleDocTemplate(out,pagesize=landscape(A4)); sty=ParagraphStyle('body',fontSize=8,leading=10,textColor=colors.white); head=ParagraphStyle('head',fontSize=20,leading=25,textColor=colors.HexColor('#ff913d'))
    data=[list(frame.columns)]+frame.round(2).fillna('—').astype(str).values.tolist(); t=Table([[Paragraph(escape(str(v)),sty) for v in row] for row in data],repeatRows=1); t.setStyle(TableStyle([('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#26313b')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#151c25'),colors.HexColor('#222a32')]),('LINEBELOW',(0,0),(-1,0),1,colors.HexColor('#ff913d'))]))
    if 'Status' in frame:
        for i,status in enumerate(frame.Status,1):
            if status in flag_colours:
                t.setStyle(TableStyle([('BACKGROUND',(0,i),(-1,i),colors.HexColor(flag_colours[status]))]))
    def bg(c,doc):
        w,h=doc.pagesize;c.setFillColor(colors.HexColor('#0d1117'));c.rect(0,0,w,h,fill=1,stroke=0);c.setFillColor(colors.white);c.setFont('Helvetica',8);c.drawString(36,20,'CONFIDENTIAL | SALFORD CITY FC PERFORMANCE DEPARTMENT');c.drawRightString(w-36,20,str(doc.page))
    doc.build([Paragraph('SALFORD CITY FC | '+escape(page.upper()),head),Paragraph(escape(pd.Timestamp(day).strftime('%d %B %Y')+' | '+(' / '.join(fixtures) if len(fixtures) else 'Load response')),sty),Spacer(1,12),t],onFirstPage=bg,onLaterPages=bg);return out.getvalue()
def show(frame):
    if frame.empty:
        st.info('No results for this selection.')
        return
    display=frame.copy()
    if 'Date' in display: display['Date']=pd.to_datetime(display.Date).dt.strftime('%d %b %Y')
    numeric=display.select_dtypes(include='number').columns
    formats={c:('%.0f' if c=='Baseline dates' else '%.2f' if c=='Z' else '%.1f') for c in numeric}
    styled=display.style.format(formats,na_rep='—')
    if 'Status' in display:
        styled=styled.apply(lambda row:[f'background-color:{flag_colours[row.Status]};color:white' if row.Status in flag_colours else '' for _ in row],axis=1)
    st.dataframe(styled,hide_index=True,use_container_width=True,height=min(620,38+35*len(display)))
    st.download_button('Download table only (PDF)',pdf(display),'load_response_'+page.lower().replace(' ','_')+'.pdf','application/pdf')
if page=='Post-Match Response':
    with st.expander('MSK Response Report',expanded=True):
        st.caption(RULES)
        import hashlib
        digest=hashlib.sha256(f.getvalue()).hexdigest()
        fixture=auto_name
        badge=badge_key(fixture)
        if st.checkbox('Override automatic fixture',key=f'override_{digest}_{day}'):
            fixture=st.text_input('Opposition',auto_name,key=f'opponent_{digest}_{day}').strip()
            choices=['']+sorted(k for group,k in files() if group=='club_badges')
            badge=st.selectbox('Opposition badge',choices,index=choices.index(badge_key(fixture)),format_func=lambda k:k or 'No badge',key=f'crest_{digest}_{day}_{fixture}')
            if fixture!=auto_name: fixture_date=''
            source='Manual selection'
        if fixture:
            crest_col,info_col=st.columns([1,9])
            if badge: crest_col.image(image('club_badges',badge),width=52)
            info_col.markdown('**Salford City vs '+fixture+'**')
            info_col.caption(' · '.join(v for v in [source,fixture_date] if v))
            if not badge: st.caption('Badge unavailable. Use the override to select one.')
        else:
            st.info('No confirmed match found. You can select an opponent using the override.')
        report_key=('msk-v9',digest,str(day),fixture,badge,fixture_date)
        if st.button('Generate MSK response PDF',key='generate_full_squad'):
            try:
                with st.spinner('Building squad report...'):
                    st.session_state['full_squad_pdf']=full_squad_pdf(daily,d,metrics,day,logo,fixture,badge,fixture_date)
                    st.session_state['full_squad_key']=report_key
            except Exception as exc:
                st.error('Report generation failed: '+str(exc))
        if st.session_state.get('full_squad_key')==report_key:
            st.download_button('Download MSK response PDF',st.session_state['full_squad_pdf'],f'SCFC_MSK_Response_{pd.Timestamp(day):%Y-%m-%d}.pdf','application/pdf')
    st.caption(RULES)
    summary(review)
    frame=review
    show(frame); st.subheader('Slump findings');st.dataframe(d.loc[d.Date==day,['Name','Game','Slump - Right','Slump - Left']],hide_index=True)




