import io, hmac
import pandas as pd
import streamlit as st
import altair as alt
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape,A4
from reportlab.lib.styles import ParagraphStyle
from xml.sax.saxutils import escape
st.set_page_config(page_title='Salford City FC | Load Response',layout='wide')
st.title('SALFORD CITY FC | Load Response Hub')
password=st.secrets.get('STAFF_PASSWORD','')
if not password:
    st.error('Configure STAFF_PASSWORD in Streamlit secrets before use.'); st.stop()
if not hmac.compare_digest(st.text_input('Staff password',type='password'),str(password)): st.stop()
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
page=st.sidebar.radio('Navigation',['Post-Match Response','Player Analysis','Longitudinal Trends','Left v Right','Squad Monitoring'])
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
def pdf(frame):
    out=io.BytesIO(); doc=SimpleDocTemplate(out,pagesize=landscape(A4)); sty=ParagraphStyle('body',fontSize=8,leading=10,textColor=colors.white); head=ParagraphStyle('head',fontSize=20,leading=25,textColor=colors.HexColor('#ff913d'))
    data=[list(frame.columns)]+frame.round(2).fillna('—').astype(str).values.tolist(); t=Table([[Paragraph(escape(str(v)),sty) for v in row] for row in data],repeatRows=1); t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#26313b')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#181e24'),colors.HexColor('#222a32')]),('LINEBELOW',(0,0),(-1,0),1,colors.HexColor('#ff913d'))]))
    def bg(c,doc):
        w,h=doc.pagesize;c.setFillColor(colors.HexColor('#0d1115'));c.rect(0,0,w,h,fill=1,stroke=0);c.setFillColor(colors.white);c.setFont('Helvetica',8);c.drawString(36,20,'CONFIDENTIAL | SALFORD CITY FC PERFORMANCE DEPARTMENT');c.drawRightString(w-36,20,str(doc.page))
    doc.build([Paragraph('LOAD RESPONSE | '+str(pd.Timestamp(day).date()),head),Spacer(1,12),t],onFirstPage=bg,onLaterPages=bg);return out.getvalue()
def show(frame):
    st.dataframe(frame,hide_index=True,use_container_width=True);st.download_button('Download PDF',pdf(frame),'load_response.pdf','application/pdf')
if page in ['Post-Match Response','Squad Monitoring']:
    st.subheader(page); st.caption('Historical baseline uses earlier testing dates only. |Z| ≥ 1.5 is an unusual response, not an injury prediction.')
    frame=review if page=='Post-Match Response' else review[review.Z.abs()>=1.5]
    show(frame); st.subheader('Slump findings');st.dataframe(d.loc[d.Date==day,['Name','Game','Slump - Right','Slump - Left']],hide_index=True)
elif page=='Player Analysis':
    st.subheader(player);show(review[review.Player==player]);st.dataframe(d.loc[d.Name==player,['Date','Game','Slump - Right','Slump - Left']],hide_index=True)
else:
    st.subheader(player); q=daily[daily.Name==player]
    if page=='Left v Right':
        pairs=[c for c in metrics if c.lower().endswith('right')]; right=st.selectbox('Bilateral test',pairs); left=next(c for c in metrics if c.lower()==right.lower().replace('right','left')); cols=[right,left]
    else: cols=[metric]
    long=q.melt(id_vars='Date',value_vars=cols,var_name='Test',value_name='Result').dropna(); chart=alt.Chart(long).mark_line(point=True).encode(x='Date:T',y=alt.Y('Result:Q',scale=alt.Scale(zero=False)),color=alt.Color('Test:N',scale=alt.Scale(range=['#ff913d','#aab6c6'])),tooltip=['Date:T','Test','Result']);st.altair_chart(chart,use_container_width=True)
    show(q[['Date']+cols])
