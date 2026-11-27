"""Run with python -m streamlit run app.py --server.address 127.0.0.1."""
import streamlit as st
import plotly.express as px
import pandas as pd
from data_source import load_sql, load_snapshot, SNAPSHOTS
from dashboard_analytics import (enrich, numeric_metrics, filter_players, sorted_rows, position_scores,
    team_stats, display_values, metric_label, WEIGHTS, label)

st.set_page_config(page_title='Football Analytics', page_icon='⚽', layout='wide')
st.title('⚽ Football Analytics')
st.caption('Explore player performance, position rankings and club shooting statistics.')

@st.cache_data(ttl=300, show_spinner='Loading SQL player data…')
def sql_data(server, database, driver):
    return enrich(load_sql(server, database, driver))

@st.cache_data
def snapshot_data(name):
    return load_snapshot(name)

def options(df, column, all_label):
    return [all_label] + sorted(df[column].dropna().astype(str).unique().tolist()) if column in df else [all_label]

def preferred(metrics, choices):
    return next((metrics.index(c) for c in choices if c in metrics), 0)

def chart_and_table(rows, metric, identity, key):
    if rows.empty:
        st.info('No matching rows with this statistic. Try changing the filters.'); return
    view = display_values(rows)
    names = view[identity].astype(str)
    if identity == 'Name' and 'Club' in view:
        names = names + ' · ' + view['Club'].astype(str)
    # Unique chart category per row, including duplicate names/clubs.
    view['_chart_label'] = [f'{i+1}. {n}' for i,n in enumerate(names)]
    chart = px.bar(view, x=metric, y='_chart_label', orientation='h',
                   labels={metric:metric_label(metric),'_chart_label':''},
                   color_discrete_sequence=['#2e9d75'], hover_data=[c for c in ['Name','Club','Position','Appearances'] if c in view])
    chart.update_yaxes(categoryorder='array', categoryarray=view['_chart_label'].tolist(), autorange='reversed')
    chart.update_layout(height=max(360, min(1400, 36*len(view)+100)), margin=dict(l=10,r=15,t=10,b=10),showlegend=False)
    st.plotly_chart(chart, use_container_width=True, key=key+'_chart')
    table = view.drop(columns=['_chart_label'])
    base = [c for c in [identity,'Club','Position','Appearances',metric] if c in table]
    columns = list(dict.fromkeys(base + [c for c in table if c not in base]))
    table = table[columns].rename(columns={c:metric_label(c) for c in columns})
    st.dataframe(table, hide_index=True, use_container_width=True)
    st.download_button('Download displayed results (CSV)', table.to_csv(index=False).encode('utf-8-sig'), file_name=key+'.csv', mime='text/csv',key=key+'_download')

def controls(df, key, defaults, player=True, min_default=0):
    metrics = numeric_metrics(df)
    if not metrics:
        st.warning('No numeric statistics are available for this view.'); return
    if player:
        a,b,c = st.columns(3)
        pos = a.selectbox('Position',options(df,'Position','All positions'),key=key+'pos')
        club = b.selectbox('Club',options(df,'Club','All clubs'),key=key+'club')
        search = c.text_input('Search player name',key=key+'search')
        minimum = st.number_input('Minimum appearances',0,10000,min_default,key=key+'min') if 'Appearances' in df else 0
        df = filter_players(df,pos,club,search,minimum)
    a,b,c = st.columns(3)
    metric = a.selectbox('Sort and chart by',metrics,index=preferred(metrics,defaults),format_func=metric_label,key=key+'metric')
    direction = b.selectbox('Order',['Highest first','Lowest first'],key=key+'dir')
    limit = c.slider('Number of results',1,100,10,key=key+'limit')
    if metric in ('Shooting_accuracy','Shooting_Accuracy') and 'Shots' in df and player:
        shots=st.number_input('Minimum shots',0,100000,20,key=key+'shots'); df=df[df['Shots'].ge(shots)]
    chart_and_table(sorted_rows(df,metric,limit,direction=='Lowest first'),metric,'Name' if player else 'Club',key)

with st.sidebar:
    st.header('Data source')
    source = st.radio('Choose source',['SQL Server','Sprint 1 CSV preview'])
    if source=='SQL Server':
        server=st.text_input('SQL Server',r'SPENCER\SQLSERVER')
        database=st.text_input('Database','FootballAnalytics')
        driver=st.selectbox('ODBC driver',['ODBC Driver 17 for SQL Server','ODBC Driver 18 for SQL Server'])
        if st.button('Refresh database'): sql_data.clear()
    st.caption('Read-only analytics- Localhost')

if source=='Sprint 1 CSV preview':
    st.warning('Preview only: these are the original exported top-10 lists and club totals, not the full player database. Rankings are not recalculated.')
    name=st.selectbox('Sprint 1 analysis',list(SNAPSHOTS))
    try: df=snapshot_data(name)
    except Exception as exc: st.error(f'Could not read the export: {exc}'); st.stop()
    defaults={'Top forwards':['Forward_Score'],'Top goalkeepers':['Goalie_Score'],'Goals per appearance':['Goals_Per_Appearance'],'Shooting accuracy':['Shooting_accuracy'],'Team shooting accuracy':['Team_Shooting_Accuracy']}
    controls(df,'preview_'+name,defaults[name],player='Name' in df)
    st.stop()

try: df=sql_data(server,database,driver)
except Exception as exc:
    st.error('Could not connect to SQL Server. Check the instance, ODBC driver, database permissions and SQL Server service. Choose Sprint 1 CSV preview in the sidebar to explore the supplied exports.')
    with st.expander('Connection details'): st.code(str(exc))
    st.stop()
if df.empty: st.warning('The Players table is empty.'); st.stop()
st.success('Connected to SQL Server · read-only player data')
a,b,c=st.columns(3)
a.metric('Player records',f'{len(df):,}'); b.metric('Clubs',df['Club'].nunique()); c.metric('Positions',df['Position'].nunique())
page=st.sidebar.radio('Analysis',['Player rankings','Player search & comparison','Position rankings','Goalkeepers','Team shooting accuracy'])

if page=='Player rankings':
    st.header('Player rankings')
    controls(df,'players',['Goals_Per_Appearance','Goals'],min_default=20)
elif page=='Player search & comparison':
    st.header('Player search & comparison')
    query=st.text_input('Find a player by name')
    pool=filter_players(df,search=query)
    if pool.empty: st.info('No players match that name.'); st.stop()
    ids=pool.index.tolist()
    def player_name(i):
        row=df.loc[i]; return f"{row['Name']} · {row['Club']} · {row['Position']} (record {i+1})"
    selected=st.multiselect('Select players to compare',ids,default=ids[:1] if query else [],format_func=player_name)
    if not selected: st.info('Search or select at least one player.'); st.stop()
    rows=df.loc[selected]
    metrics=numeric_metrics(rows)
    if not metrics: st.info('No numeric stats for these players.'); st.stop()
    metric=st.selectbox('Comparison chart statistic',metrics,index=preferred(metrics,['Goals','Saves','Appearances']),format_func=metric_label)
    chart_and_table(sorted_rows(rows,metric,len(rows)),metric,'Name','comparison')
    st.subheader('Complete player statistics')
    st.dataframe(display_values(rows).rename(columns={c:metric_label(c) for c in rows}),hide_index=True,use_container_width=True)
elif page=='Position rankings':
    st.header('Position-specific weighted rankings')
    pos=st.selectbox('Select position',list(WEIGHTS))
    if pos in ('Midfielder','Defender'): st.info('Proposed Sprint 2 weights; review with Sela and Spencer before treating them as final.')
    else: st.caption('Uses the Sprint 1 weighting formula with explicit position filtering.')
    st.write('Weights: '+ ' · '.join(f'{label(k)}: {v:+.0%}' for k,v in WEIGHTS[pos].items()))
    minimum=st.number_input('Minimum appearances for ranking',1,10000,20)
    scored,missing=position_scores(df,pos,minimum)
    if missing: st.warning('Cannot compute this score because these statistics are unavailable: '+', '.join(missing))
    elif scored.empty: st.warning('At least two eligible players with complete statistics are required.')
    else:
        st.caption(f'Scores are standardized within {len(scored)} eligible {pos.lower()} records before filtering. Scores across positions are not comparable.')
        controls(scored,'position_'+pos,['Position_Score'])
elif page=='Goalkeepers':
    st.header('Goalkeeper analysis')
    keepers=filter_players(df,position='Goalkeeper')
    if 'Shots_faced' not in keepers or not keepers['Shots_faced'].notna().any():
        st.info('Shots faced is not available in this data. Saves, clean sheets and goals conceded are shown where available; save percentage requires shots faced.')
    controls(keepers,'keepers',['Saves_Per_Appearance','Saves'],min_default=20)
elif page=='Team shooting accuracy':
    st.header('Team shooting accuracy')
    st.caption('Total shots on target divided by total shots for each club, matching Sprint 1 methodology.')
    teams=team_stats(df)
    if teams.empty: st.warning('Club, shots and shots on target are required.')
    else: controls(teams,'teams',['Team_Shooting_Accuracy'],player=False)
