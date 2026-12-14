import io
import pandas as pd
import streamlit as st
import altair as alt
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape,A4
from reportlab.lib.styles import ParagraphStyle
from xml.sax.saxutils import escape
st.set_page_config(page_title='Salford City FC | Load Response',layout='wide')
from urllib.request import urlopen
@st.cache_data(show_spinner=False)
def club_badge():
    try:
        with urlopen('https://raw.githubusercontent.com/Ryan503373/salford-performance-hub/main/assets/salford_logo_transparent.png',timeout=4) as response:
            return response.read(1000000)
    except Exception:
        return None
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
    
    .st-key-home_page_grid [data-testid="stPageLink"] {
        background:transparent;border:0;border-radius:0;box-shadow:none;
        padding:0;overflow:hidden;
    }
    .st-key-home_page_grid [data-testid="stPageLink"] a {
        display:grid;grid-template-rows:112px auto;justify-items:center;align-content:center;
        row-gap:20px;min-height:240px;width:100%;padding:24px 18px;
        box-sizing:border-box;text-align:center;text-decoration:none;
        background:transparent !important;border:0;box-shadow:none;
    }
    .st-key-home_page_grid [data-testid="stPageLink"] a > :first-child {
        width:112px !important;height:112px !important;min-height:112px;
        display:flex;align-items:center;justify-content:center;
    }
    .st-key-home_page_grid [data-testid="stIconMaterial"] {
        font-size:96px !important;line-height:112px !important;
        width:112px !important;height:112px !important;flex-shrink:0;
        display:flex;align-items:center;justify-content:center;color:#ff913d;
    }
    .st-key-home_page_grid [data-testid="stPageLink"] p {
        font-size:19px;font-weight:650;line-height:1.4;color:#f4f5f7;
        white-space:normal;text-align:center;margin:0;
    }
    .st-key-home_page_grid [data-testid="stPageLink"]:hover,
    .st-key-home_page_grid [data-testid="stPageLink"] a:hover {
        background:transparent !important;border:0;box-shadow:none;
    }
    .st-key-home_page_grid [data-testid="stPageLink"] a:hover p,
    .st-key-home_page_grid [data-testid="stPageLink"] a:focus-visible p {color:#ff913d;}
    .st-key-home_page_grid [data-testid="stPageLink"] a:hover [data-testid="stIconMaterial"],
    .st-key-home_page_grid [data-testid="stPageLink"] a:focus-visible [data-testid="stIconMaterial"] {color:#ffffff !important;}
    .st-key-home_page_grid [data-testid="stPageLink"] a:focus-visible {
        outline:3px solid #ffb77f;outline-offset:-4px;border-radius:18px;
    }
    @media (max-width:640px) {
        .st-key-home_page_grid [data-testid="stPageLink"] a {min-height:220px;}
    }
    
.st-key-report_navigation button {min-height:46px;width:100%;justify-content:flex-start;background:#1b2633;border:1px solid #2c3b4d;color:#e6edf5;}
.st-key-report_navigation button[kind="primary"] {background:#433021;border-color:#ff913d;box-shadow:inset 4px 0 #ff913d;color:white;}
.st-key-report_navigation button [data-testid="stIconMaterial"] {color:#ff913d;font-size:24px;}
.st-key-home_page_grid button {background:transparent!important;border:0!important;box-shadow:none!important;}
.st-key-home_page_grid button:hover {color:#ff913d!important;}
.st-key-home_page_grid [class*="st-key-launch_icon_"] button {min-height:105px;}
.st-key-home_page_grid [class*="st-key-launch_icon_"] [data-testid="stIconMaterial"] {font-size:85px!important;color:#ff913d!important;line-height:1.2;}
.st-key-home_page_grid button p {font-size:17px;font-weight:650;}
</style>""",unsafe_allow_html=True)
logo=club_badge()
a,b=st.columns([1,10])
with a:
    if logo: st.image(logo,width=88)
with b:
    st.markdown('<div class="welcome-eyebrow">SALFORD CITY FC / PERFORMANCE DEPARTMENT</div>',unsafe_allow_html=True)
    st.title('Load Response Hub')
st.divider()
pages={'Welcome':'home','Overview':'dashboard','Post-Match Response':'monitor_heart','Squad Monitoring':'groups','Player Analysis':'person_search','Longitudinal Trends':'timeline','Left v Right':'compare_arrows'}
if 'load_page' not in st.session_state: st.session_state.load_page='Welcome'
def go(p): st.session_state.load_page=p
with st.sidebar.container(key='report_navigation'):
    for section, names in [('',['Welcome']),('Monitoring',['Overview','Post-Match Response','Squad Monitoring']),('Player Analysis',['Player Analysis','Longitudinal Trends','Left v Right'])]:
        if section: st.subheader(section)
        for p in names:
            st.button(p,icon=':material/'+pages[p]+':',key='nav_'+p,use_container_width=True,type='primary' if st.session_state.load_page==p else 'secondary',on_click=go,args=(p,))
page=st.session_state.load_page
@st.cache_data
def load(data):
    d=pd.read_excel(io.BytesIO(data),sheet_name='Raw Data',header=1)
    d.columns=d.columns.str.strip()
    d=d.dropna(subset=['Name','Date']).copy(); d['Name']=d.Name.str.strip(); d['Date']=pd.to_datetime(d.Date,errors='coerce').dt.normalize(); d=d.dropna(subset=['Date'])
    metrics=[c for c in d.columns[4:] if not c.startswith('Slump')]
    for c in metrics: d[c]=pd.to_numeric(d[c],errors='coerce')
    return d,metrics
st.sidebar.divider()
f=st.sidebar.file_uploader('Load response workbook',type=['xlsx'])
if page=='Welcome':
    with st.container(key='home_page_grid'):
        for section,names in [('Monitoring',['Overview','Post-Match Response','Squad Monitoring']),('Player Analysis',['Player Analysis','Longitudinal Trends','Left v Right'])]:
            st.subheader(section)
            for col,p in zip(st.columns(3),names):
                with col:
                    st.button(' ',icon=':material/'+pages[p]+':',key='launch_icon_'+p,use_container_width=True,on_click=go,args=(p,))
                    st.button(p,key='launch_label_'+p,use_container_width=True,on_click=go,args=(p,))
    if f is None: st.info('Upload your load response workbook in the sidebar to begin.')
    st.stop()
if f is None: st.info('Upload your SCFC Load Response workbook to begin.'); st.stop()
try: d,metrics=load(f.getvalue())
except Exception as e: st.error('Unable to read workbook: '+str(e)); st.stop()
if d.empty: st.warning('No valid records'); st.stop()
day=st.sidebar.selectbox('Review date',sorted(d.Date.unique(),reverse=True),format_func=lambda x:pd.Timestamp(x).strftime('%d %b %Y'))
player=st.sidebar.selectbox('Player',sorted(d.Name.unique()))
metric=st.sidebar.selectbox('Test',metrics)
# Aggregate repeated same-day measurements without counting them as independent baseline dates.
daily=d.groupby(['Name','Date'],as_index=False)[metrics].mean()
prior=daily[daily.Date<day]; current=daily[daily.Date==day]
rows=[]
for _,r in current.iterrows():
    hist=prior[prior.Name==r.Name]
    for m in metrics:
        v=r[m]; h=hist[m].dropna(); avg=h.mean(); sd=h.std(); z=(v-avg)/sd if len(h)>=3 and sd>0 else float('nan')
        if pd.notna(v): rows.append({'Player':r.Name,'Test':m,'Current':v,'Average':avg,'Change':v-avg,'Z':z,'Baseline dates':len(h)})
review=pd.DataFrame(rows,columns=['Player','Test','Current','Average','Change','Z','Baseline dates'])
review['Status']=review.Z.map(lambda z: 'Insufficient baseline' if pd.isna(z) else ('Review' if abs(z)>=1.5 else 'Within threshold'))
fixtures=d.loc[d.Date==day,'Game'].dropna().astype(str).unique() if 'Game' in d else []
st.header(page)
st.markdown("**"+pd.Timestamp(day).strftime('%d %B %Y')+"**"+(" · "+ " / ".join(fixtures) if len(fixtures) else ""))
@st.cache_data(show_spinner=False)
def full_squad_pdf(daily, raw, metrics, day, logo):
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
    names=sorted(daily.Name.unique())
    def txt(x,y,v,size=9,color=white,bold=False):
        c.setFillColor(colors.HexColor(color));c.setFont('Helvetica-Bold' if bold else 'Helvetica',size);c.drawString(x,y,str(v))
    def header(title,sub):
        c.setFillColor(colors.HexColor('#0d1117'));c.rect(0,0,W,H,fill=1,stroke=0)
        if logo:
            try: c.drawImage(ImageReader(io.BytesIO(logo)),28,H-67,40,40,mask='auto',preserveAspectRatio=True)
            except Exception: pass
        txt(80,H-30,'SALFORD CITY FC / PERFORMANCE DEPARTMENT',10,orange,True)
        txt(80,H-51,title,19,white,True);txt(80,H-65,sub,9,grey)
        c.setStrokeColor(colors.HexColor('#39434c'));c.rect(18,32,W-36,H-48,fill=0,stroke=1)
        c.setStrokeColor(colors.HexColor(orange));c.line(28,H-78,W-28,H-78)
        txt(28,20,'CONFIDENTIAL | LOAD RESPONSE',8,grey);txt(W-55,20,str(c.getPageNumber()),8,orange)
    def val(v): return '—' if pd.isna(v) else f'{v:.1f}'
    def latest(q,m):
        a=q[m].dropna()
        return a.iloc[-1] if len(a) else float('nan')
    # Overview includes every athlete and metric, with latest available value as of cutoff.
    for start in range(0,len(metrics),6):
        ms=metrics[start:start+6]
        for offset in range(0,len(names),25):
            header('SQUAD OVERVIEW','Latest available result through '+pd.Timestamp(day).strftime('%d %b %Y')+' | — = missing')
            cw=(W-56-125)/max(1,len(ms)); y=H-112
            c.setFillColor(colors.HexColor('#a64d19'));c.rect(28,y-34,W-56,48,fill=1,stroke=0)
            txt(32,y,'PLAYER',9,white,True)
            for j,m in enumerate(ms):
                words=str(m).split(); lines=['']
                for word in words:
                    if len(lines[-1]+' '+word)>max(8,int(cw/4.5)) and lines[-1]: lines.append(word)
                    else: lines[-1]=(lines[-1]+' '+word).strip()
                for k,line in enumerate(lines[:4]): txt(155+j*cw,y-k*10,line,7,white,True)
            y-=48
            for i,n in enumerate(names[offset:offset+25]):
                q=data[data.Name==n]
                c.setFillColor(colors.HexColor('#151c25' if i%2==0 else '#1b2633'));c.rect(28,y-6,W-56,22,fill=1,stroke=0)
                txt(32,y,n,8)
                for j,m in enumerate(ms):
                    a=q[m].dropna()
                    v=latest(q,m)
                    baseline=a.iloc[:-1]
                    z=(v-baseline.mean())/baseline.std() if len(baseline)>=3 and baseline.std()>0 else float('nan')
                    flagged=pd.notna(z) and abs(z)>=1.5
                    if flagged:
                        c.setFillColor(colors.HexColor('#75401e'));c.roundRect(153+j*cw,y-4,cw-4,15,3,fill=1,stroke=0)
                    txt(155+j*cw,y,val(v),9,orange if flagged else white,flagged)
                y-=24
            txt(30,48,'Orange cells: |Z| >= 1.5 versus earlier results (minimum 3 dates). Not an injury prediction.',8,orange)
            c.showPage()
    groups={}
    for m in metrics:
        key=str(m).rsplit('-',1)[0].strip() if str(m).lower().endswith(('right','left')) else str(m)
        groups.setdefault(key.casefold(),[]).append(m)
    def plot(q,ms,x,y,w,h):
        c.setFillColor(colors.HexColor('#151c25'));c.rect(x,y,w,h,fill=1,stroke=0)
        title=str(ms[0]).rsplit('-',1)[0].strip() if len(ms)>1 else str(ms[0])
        c.setFillColor(colors.HexColor('#263343'));c.rect(x,y+h-23,w,23,fill=1,stroke=0)
        txt(x+8,y+h-15,title[:55],10,orange,True)
        allv=q[ms].stack()
        if allv.empty: txt(x+8,y+h/2,'No recorded results',9,grey);return
        lo=float(allv.min());hi=float(allv.max());pad=max((hi-lo)*.12,.5);lo-=pad;hi+=pad
        l=x+35;b=y+29;pw=w-45;ph=h-55
        for k in range(4):
            yy=b+ph*k/3;c.setStrokeColor(colors.HexColor('#39434c'));c.line(l,yy,l+pw,yy);txt(x+3,yy-2,f'{lo+(hi-lo)*k/3:.1f}',6,grey)
        dates=list(q.Date); span=max(1,(dates[-1]-dates[0]).days)
        for j,m in enumerate(ms):
            col=white if str(m).lower().endswith('left') else orange
            c.setStrokeColor(colors.HexColor(col));c.setFillColor(colors.HexColor(col));c.setLineWidth(2)
            prev=None
            for _,row in q.iterrows():
                v=row[m]
                if pd.isna(v): prev=None;continue
                xx=l+pw*(row.Date-dates[0]).days/span;yy=b+ph*(float(v)-lo)/(hi-lo)
                if prev: c.line(*prev,xx,yy)
                c.circle(xx,yy,2.5,fill=1,stroke=0);prev=(xx,yy)
            txt(x+8+j*w/max(1,len(ms)),y+5,str(m).split('-')[-1].strip()[:22]+' '+val(latest(q,m)),7,col)
        txt(l,b-11,dates[0].strftime('%d %b'),7,grey);txt(l+pw-30,b-11,dates[-1].strftime('%d %b'),7,grey)
    gs=list(groups.values())
    for n in names:
        q=data[data.Name==n]
        for start in range(0,max(1,len(gs)),5):
            header(n.upper(),'LONGITUDINAL ANALYSIS | '+str(len(q))+' testing dates | through '+pd.Timestamp(day).strftime('%d %b %Y'))
            batch=gs[start:start+5]
            for j,ms in enumerate(batch):
                x=28+(j%2)*273;y=H-250-(j//2)*163
                plot(q,ms,x,y,539 if j==4 else 266,150)
            y=H-595
            c.setFillColor(colors.HexColor('#a64d19'));c.rect(28,y-5,W-56,19,fill=1,stroke=0)
            txt(36,y,'PERFORMANCE TREND SUMMARY',10,white,True);y-=22
            for ms in batch:
                parts=[]
                for m in ms:
                    a=q[m].dropna(); change=val(a.iloc[-1]-a.iloc[0]) if len(a)>1 else '—'
                    parts.append(str(m).split('-')[-1].strip()+': '+val(latest(q,m))+' (change '+change+')')
                label=str(ms[0]).rsplit('-',1)[0].strip()
                c.setFillColor(colors.HexColor('#1b2633'));c.rect(28,y-4,W-56,13,fill=1,stroke=0)
                txt(34,y,(label+' | '+' / '.join(parts))[:115],8);y-=14
            for side in ['Right','Left']:
                col='Slump - '+side
                if col in raw:
                    counts=raw.loc[raw.Name==n,col].dropna().astype(str).value_counts()
                    txt(28,y,('Slump '+side+' | '+(', '.join(f'{k}: {v}' for k,v in counts.items()) if len(counts) else 'No records'))[:115],8,grey);y-=14
            txt(28,39,'Change = latest minus first available result; no clinical interpretation implied.',7,grey)
            c.showPage()
    c.save();return out.getvalue()
from msk import player_history, review_grid, side_difference

def summary(frame):
    a,b,c,e=st.columns(4)
    a.metric('Players tested',frame.Player.nunique())
    b.metric('Test results',len(frame))
    c.metric('Flagged results',int((frame.Z.abs()>=1.5).sum()))
    e.metric('Baseline unavailable',int(frame.Z.isna().sum()))
def zchart(frame):
    q=frame.dropna(subset=['Z']).copy()
    if q.empty:
        st.info('No results with sufficient historical baseline.')
        return
    q['Flag']=q.Z.abs()>=1.5
    bars=alt.Chart(q).mark_bar(cornerRadiusEnd=3).encode(y=alt.Y('Test:N',sort=None,title=None),x=alt.X('Z:Q',title='Z-score relative to historical baseline'),color=alt.Color('Flag:N',scale=alt.Scale(domain=[False,True],range=['#929da8','#ff913d']),legend=None),tooltip=['Test','Current','Average',alt.Tooltip('Z:Q',format='.2f')])
    rules=alt.Chart(pd.DataFrame({'threshold':[-1.5,0,1.5]})).mark_rule(color='#b6bec7',strokeDash=[4,4]).encode(x='threshold:Q')
    st.altair_chart((bars+rules).properties(height=max(260,len(q)*30)),use_container_width=True)
def pdf(frame):
    out=io.BytesIO(); doc=SimpleDocTemplate(out,pagesize=landscape(A4)); sty=ParagraphStyle('body',fontSize=8,leading=10,textColor=colors.white); head=ParagraphStyle('head',fontSize=20,leading=25,textColor=colors.HexColor('#ff913d'))
    data=[list(frame.columns)]+frame.round(2).fillna('—').astype(str).values.tolist(); t=Table([[Paragraph(escape(str(v)),sty) for v in row] for row in data],repeatRows=1); t.setStyle(TableStyle([('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#26313b')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#151c25'),colors.HexColor('#222a32')]),('LINEBELOW',(0,0),(-1,0),1,colors.HexColor('#ff913d'))]))
    if 'Z' in frame:
        for i,z in enumerate(frame.Z,1):
            if pd.notna(z) and abs(z)>=1.5:
                t.setStyle(TableStyle([('BACKGROUND',(0,i),(-1,i),colors.HexColor('#75401e'))]))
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
    if 'Z' in display:
        styled=styled.apply(lambda row:['background-color:#75401e;color:white' if pd.notna(row.Z) and abs(row.Z)>=1.5 else '' for _ in row],axis=1)
    st.dataframe(styled,hide_index=True,use_container_width=True,height=min(620,38+35*len(display)))
    st.download_button('Download PDF report',pdf(display),'load_response_'+page.lower().replace(' ','_')+'.pdf','application/pdf')
if page in ['Overview','Longitudinal Trends','Squad Monitoring','Player Analysis']:
    with st.expander('Full Squad Longitudinal Report',expanded=True):
        st.caption('Squad overview followed by individual test trends and slump findings for every player, through the selected review date.')
        import hashlib
        report_key=(hashlib.sha256(f.getvalue()).hexdigest(),str(day))
        if st.button('Generate full squad PDF',key='generate_full_squad'):
            try:
                with st.spinner('Building squad report...'):
                    st.session_state['full_squad_pdf']=full_squad_pdf(daily,d,metrics,day,logo)
                    st.session_state['full_squad_key']=report_key
            except Exception as exc:
                st.error('Report generation failed: '+str(exc))
        if st.session_state.get('full_squad_key')==report_key:
            st.download_button('Download Full Squad Longitudinal Report',st.session_state['full_squad_pdf'],'SCFC_Full_Squad_Longitudinal.pdf','application/pdf')
if page=='Overview':
    st.subheader('Daily monitoring overview')
    summary(review)
    st.markdown('#### MSK markers by player')
    grid = review_grid(review, current.Name, metrics)
    colours = {'High': '#ff913d', 'Low': '#ff913d', 'Short history': '#c6def5',
               'No variation': '#c6def5', 'Missing': '#e4e7eb', 'Within range': '#ffffff'}
    def colour_status(column):
        return column.map(lambda value: f'background-color:{colours[value]};color:#182332')
    st.caption('Players recorded on this date, sorted by number of flags. High and Low refer to each player’s own baseline. Blue means a Z-score cannot be calculated.')
    st.dataframe(grid.style.apply(colour_status), use_container_width=True)
    st.markdown('#### Results requiring review')
    show(review[review.Z.abs()>=1.5].sort_values('Z',key=lambda x:x.abs(),ascending=False))
    st.caption('Orange highlights unusual responses (absolute Z-score ≥ 1.5), not injury risk. Baselines require at least three earlier testing dates and non-zero variability.')
    st.markdown('#### Explore the hub')
    st.markdown('**Post-Match Response** · Review all results for the selected date.  \\n**Player Analysis** · Individual response and historical comparison.  \\n**Longitudinal Trends** · Track changes over time.  \\n**Left v Right** · Compare bilateral measures.  \\n**Squad Monitoring** · Identify unusual responses across the squad.')
elif page in ['Post-Match Response','Squad Monitoring']:
    st.caption('Historical baseline uses earlier testing dates only. |Z| ≥ 1.5 is an unusual response, not an injury prediction.')
    summary(review)
    frame=review if page=='Post-Match Response' else review[review.Z.abs()>=1.5]
    show(frame); st.subheader('Slump findings');st.dataframe(d.loc[d.Date==day,['Name','Game','Slump - Right','Slump - Left']],hide_index=True)
elif page=='Player Analysis':
    st.subheader(player)
    individual=review[review.Player==player].drop(columns='Player')
    a,b,c=st.columns(3)
    a.metric('Tests completed',len(individual))
    b.metric('Flagged results',int((individual.Z.abs()>=1.5).sum()))
    c.metric('Historical testing dates',prior.loc[prior.Name==player,'Date'].nunique())
    st.markdown('#### Individual response profile')
    zchart(individual)
    st.caption('Dashed lines show ±1.5 and zero. Positive and negative changes are not inherently good or bad.')
    st.markdown('#### Test results')
    show(individual)
    st.markdown('#### Slump test history')
    history=d.loc[(d.Name==player)&(d.Date<=day),['Date','Game','Slump - Right','Slump - Left']].sort_values('Date',ascending=False).copy()
    history['Date']=history.Date.dt.strftime('%d %b %Y')
    st.dataframe(history,hide_index=True,use_container_width=True)
else:
    st.subheader(player); q=player_history(daily, player, day)
    if page=='Left v Right':
        pairs=[c for c in metrics if c.lower().endswith('right') and c.lower()[:-5]+'left' in [m.lower() for m in metrics]]
        if not pairs:
            st.info('No matched bilateral tests found.'); st.stop()
        right=st.selectbox('Bilateral test',pairs); left=next(c for c in metrics if c.lower()==right.lower()[:-5]+'left'); cols=[right,left]
    else: cols=[metric]
    long=q.melt(id_vars='Date',value_vars=cols,var_name='Test',value_name='Result').dropna(); chart=alt.Chart(long).mark_line(point=True).encode(x='Date:T',y=alt.Y('Result:Q',scale=alt.Scale(zero=False)),color=alt.Color('Test:N',scale=alt.Scale(range=['#ff913d','#aab6c6'])),tooltip=['Date:T','Test','Result']);st.altair_chart(chart.properties(height=420),use_container_width=True)
    if page == 'Left v Right':
        st.caption('Right minus left uses the original test units. A positive difference means the right value was higher. Both sides are required.')
        show(side_difference(q, right, left))
    else:
        show(q[['Date']+cols])
