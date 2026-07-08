import streamlit as st
import pandas as pd
import plotly.express as px
import preprocess,medal_helper
from medal_helper import medal_tally
import seaborn as sns
import matplotlib.pyplot as plt
import plotly.figure_factory as ff

st.sidebar.image('images.png')

menu = st.sidebar.radio(
    'Analysis Page',
    ('Medal Tally','Overall Olympics Analysis','Country-wise Olympics Analysis','Athlete-wise Olympics Analysis')
)

df = preprocess.preprocessor()
st.sidebar.title('SUMMER OLYMPICS ANALYSIS')

if menu == 'Medal Tally':
    st.sidebar.header('MEDAL TALLY PAGE')
    years,country = medal_helper.country_year(df)
    selected_year = st.sidebar.selectbox("Select Year",years)
    selected_country = st.sidebar.selectbox("Select Country", country)
    medal_tally = medal_helper.fetch_medal_tally(df,selected_year,selected_country)
    st.table(medal_tally)

if menu == 'Overall Olympics Analysis':
    edition = df['Year'].unique().shape[0]
    cities = df['City'].unique().shape[0]
    sports = df['Sport'].unique().shape[0]
    event = df['Event'].unique().shape[0]
    athlete = df['Name'].unique().shape[0]
    nations = df['region'].unique().shape[0]

    col1, col2, col3 = st.columns(3)
    with col1:
        st.header('Number of Editions')
        st.title(edition)
    with col2:
        st.header('Number of Cities Held')
        st.title(cities)
    with col3:
        st.header('Number of Sports Played')
        st.title(sports)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.header('Number of Events Held')
        st.title(event)
    with col2:
        st.header('Number of Athletes Participated')
        st.title(athlete)
    with col3:
        st.header('Number of Nations Participated')
        st.title(nations)

    nation_time_data = medal_helper.nations_year(df)
    fig = px.line(nation_time_data, x='Year', y='No_of_Nations')
    st.title('Nations over Time Chart')
    st.plotly_chart(fig)

    event_time_data = medal_helper.event_year(df)
    fig2 = px.line(event_time_data, x='Year', y='No_of_Events')
    st.title('Events over Time Chart')
    st.plotly_chart(fig2)

    athlete_time_data = medal_helper.athlete_year(df)
    fig3 = px.line(athlete_time_data, x='Year', y='No_of_Athletes')
    st.title('Athletes over Time Chart')
    st.plotly_chart(fig3)

    st.title('Events over Time(Sport-wise)')
    fig,axis = plt.subplots(figsize=(25,25))
    x = df.drop_duplicates(['Year', 'Sport', 'Event'])
    axis = sns.heatmap(x.pivot_table(
        index='Sport',
        columns='Year',
        values='Event',
        aggfunc='count'
    ).fillna(0).astype('int'), annot=True)
    st.pyplot(fig)

if menu == 'Country-wise Olympics Analysis':
    country_list = df['region'].dropna().unique().tolist()
    country_list.sort()
    country = st.sidebar.selectbox('Select a Country',country_list)
    country_medal_df = medal_helper.yearwise_medal(df, country)
    fig4 = px.line(country_medal_df, x='Year', y='Medal')
    st.title('Year-wise Medal Chart')
    st.plotly_chart(fig4)

    st.title('Medals over Time(Country-wise)')
    pt = medal_helper.country_event_heatmap(df,country)
    fig, axis = plt.subplots(figsize=(25, 25))
    axis = sns.heatmap(pt,annot=True)
    st.pyplot(fig)

    st.title('Top 10 Athletes')
    country_top = medal_helper.most_successful_countrywise(df,country)
    st.table(country_top)

if menu == 'Athlete-wise Olympics Analysis':
    st.title('Distribution of Age wrt Medals')
    athlete_df = df.drop_duplicates(subset=['Name', 'region'])
    age_data = athlete_df['Age'].dropna()
    gold_ath = athlete_df[athlete_df['Medal'] == 'Gold']['Age'].dropna()
    silver_ath = athlete_df[athlete_df['Medal'] == 'Silver']['Age'].dropna()
    bronze_ath = athlete_df[athlete_df['Medal'] == 'Bronze']['Age'].dropna()
    fig = ff.create_distplot([age_data, gold_ath, silver_ath, bronze_ath],
                             ['Overall Age', 'Gold Medalist Age', 'Silver Medalist Age', 'Bronze Medalist Age'],
                             show_hist=False, show_rug=False)
    st.plotly_chart(fig)

    sport_list = df['Sport'].unique().tolist()
    sport_list.sort()
    sport_list.insert(0,'Overall')

    st.title('Gender-Wise and Sport Wise Height v/s Weight Plot')
    selected_sport = st.selectbox('Select a Sport',sport_list)
    temp_df = medal_helper.weight_v_height(df,selected_sport)
    fig,ax = plt.subplots()
    ax = sns.scatterplot(x=athlete_df['Weight'],y=athlete_df['Height'],hue=athlete_df['Medal'],style=temp_df['Sex'],s=40)
    st.pyplot(fig)

    st.title('Participation of Men vs Women')
    final = medal_helper.male_female(athlete_df)
    fig = px.line(final, x='Year', y=['Male', 'Female'])
    st.plotly_chart(fig)