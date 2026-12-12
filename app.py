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
st.markdown("""<style>
.block-container {padding-top: 2.5rem; max-width: 1500px;}
[data-testid="stSidebar"] {background:#181e24;}
[data-testid="stMetric"] {border-left:3px solid #ff913d;padding:10px 16px;background:#181e24;border-radius:5px;}
h1,h2,h3 {letter-spacing:-0.025em;}
[data-testid="stDownloadButton"] button {border-color:#ff913d;}
</style>""",unsafe_allow_html=True)
st.sidebar.markdown("### SALFORD CITY FC")
st.sidebar.caption("PERFORMANCE DEPARTMENT")
st.markdown("**:orange[PERFORMANCE DEPARTMENT] · PHYSICAL MONITORING**")
st.title('Load Response Hub')
st.caption('Individual response • Historical baselines • Squad monitoring')
@st.cache_data
def load(data):
    d=pd.read_excel(io.BytesIO(data),sheet_name='Raw Data',header=1)
    d.columns=d.columns.str.strip()
    d=d.dropna(subset=['Name','Date']).copy(); d['Name']=d.Name.str.strip(); d['Date']=pd.to_datetime(d.Date,errors='coerce').dt.normalize(); d=d.dropna(subset=['Date'])
    metrics=[c for c in d.columns[4:] if not c.startswith('Slump')]
    for c in metrics: d[c]=pd.to_numeric(d[c],errors='coerce')
    return d,metrics
f=st.sidebar.file_uploader('Load response workbook',type=['xlsx'])
if f is None: st.info('Upload your SCFC Load Response workbook to begin.'); st.stop()
try: d,metrics=load(f.getvalue())
except Exception as e: st.error('Unable to read workbook: '+str(e)); st.stop()
if d.empty: st.warning('No valid records'); st.stop()
page=st.sidebar.radio('Navigation',['Overview','Post-Match Response','Player Analysis','Longitudinal Trends','Left v Right','Squad Monitoring'],format_func=lambda p: {'Overview':'⌂  Overview','Post-Match Response':'◷  Post-Match Response','Player Analysis':'◎  Player Analysis','Longitudinal Trends':'↗  Longitudinal Trends','Left v Right':'↔  Left v Right','Squad Monitoring':'▦  Squad Monitoring'}[p])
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
st.markdown("**"+pd.Timestamp(day).strftime('%d %B %Y')+"**"+(" · "+ " / ".join(fixtures) if len(fixtures) else ""))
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
    data=[list(frame.columns)]+frame.round(2).fillna('—').astype(str).values.tolist(); t=Table([[Paragraph(escape(str(v)),sty) for v in row] for row in data],repeatRows=1); t.setStyle(TableStyle([('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#26313b')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#181e24'),colors.HexColor('#222a32')]),('LINEBELOW',(0,0),(-1,0),1,colors.HexColor('#ff913d'))]))
    if 'Z' in frame:
        for i,z in enumerate(frame.Z,1):
            if pd.notna(z) and abs(z)>=1.5:
                t.setStyle(TableStyle([('BACKGROUND',(0,i),(-1,i),colors.HexColor('#75401e'))]))
    def bg(c,doc):
        w,h=doc.pagesize;c.setFillColor(colors.HexColor('#0d1115'));c.rect(0,0,w,h,fill=1,stroke=0);c.setFillColor(colors.white);c.setFont('Helvetica',8);c.drawString(36,20,'CONFIDENTIAL | SALFORD CITY FC PERFORMANCE DEPARTMENT');c.drawRightString(w-36,20,str(doc.page))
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
if page=='Overview':
    st.subheader('Daily monitoring overview')
    summary(review)
    st.markdown('#### Results requiring review')
    show(review[review.Z.abs()>=1.5].sort_values('Z',key=lambda x:x.abs(),ascending=False))
    st.caption('Orange highlights unusual responses (absolute Z-score ≥ 1.5), not injury risk. Baselines require at least three earlier testing dates and non-zero variability.')
    st.markdown('#### Explore the hub')
    st.markdown('**Post-Match Response** · Review all results for the selected date.  \\n**Player Analysis** · Individual response and historical comparison.  \\n**Longitudinal Trends** · Track changes over time.  \\n**Left v Right** · Compare bilateral measures.  \\n**Squad Monitoring** · Identify unusual responses across the squad.')
elif page in ['Post-Match Response','Squad Monitoring']:
    st.subheader(page); st.caption('Historical baseline uses earlier testing dates only. |Z| ≥ 1.5 is an unusual response, not an injury prediction.')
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
    st.subheader(player); q=daily[daily.Name==player]
    if page=='Left v Right':
        pairs=[c for c in metrics if c.lower().endswith('right') and c.lower()[:-5]+'left' in [m.lower() for m in metrics]]
        if not pairs:
            st.info('No matched bilateral tests found.'); st.stop()
        right=st.selectbox('Bilateral test',pairs); left=next(c for c in metrics if c.lower()==right.lower()[:-5]+'left'); cols=[right,left]
    else: cols=[metric]
    long=q.melt(id_vars='Date',value_vars=cols,var_name='Test',value_name='Result').dropna(); chart=alt.Chart(long).mark_line(point=True).encode(x='Date:T',y=alt.Y('Result:Q',scale=alt.Scale(zero=False)),color=alt.Color('Test:N',scale=alt.Scale(range=['#ff913d','#aab6c6'])),tooltip=['Date:T','Test','Result']);st.altair_chart(chart.properties(height=420),use_container_width=True)
    show(q[['Date']+cols])
