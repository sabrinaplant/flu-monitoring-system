import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# page config
st.set_page_config(
    page_title="Flu Spread Prediction & Risk Monitoring System",
    layout="wide"
)

# loading in both datasets that the dashboard needs
@st.cache_data
def load_data():
    # caching this so it doesnt reload every time the user clicks something
    df = pd.read_csv('data/processed/merged_data.csv')
    df['week_start_date'] = pd.to_datetime(df['week_start_date'])
    return df

@st.cache_data
def load_risk_scores():
    # loading the risk scores that were calculated in analysis.py
    return pd.read_csv('outputs/tables/risk_scores.csv')

df = load_data()
risk_df = load_risk_scores()

# sidebar navigation
st.sidebar.title("Flu Risk Monitoring System")
st.sidebar.markdown("---")

# radio buttons to switch between pages
page = st.sidebar.radio(
    "Navigate",
    ["Overview", "Trend Analysis", "Correlation Analysis", "Risk Scoring", "Forecasting"]
)

st.sidebar.markdown("---")
st.sidebar.markdown("**Data Source:** WHO FluNet")
st.sidebar.markdown("**Weather Data:** Open-Meteo API")
st.sidebar.markdown("**Last Updated:** March 2026")
st.sidebar.markdown("---")


st.sidebar.warning("This system is for academic purposes only and is not intended to inform clinical or public health decisions.")

# overview page
if page == "Overview":
    st.title("Flu Spread Prediction & Risk Monitoring System")
    st.markdown("An interactive dashboard analysing global influenza trends, environmental correlations, and regional risk levels.")
    
    st.markdown("---")
    
    # four summary metric boxes at the top of the page
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        # counting total rows in the merged dataset
        st.metric("Total Records", f"{len(df):,}")
    with col2:
        # counting unique countries
        st.metric("Countries", df['country'].nunique())
    with col3:
        # showing the full date range of the data
        st.metric("Years of Data", f"{df['week_start_date'].dt.year.min()} - {df['week_start_date'].dt.year.max()}")
    with col4:
        # counting how many countries are currently flagged as high risk
        high_risk = len(risk_df[risk_df['risk_level'] == 'High'])
        st.metric("High Risk Countries *", high_risk)
    
    st.markdown("---")
    
    # global flu trend line chart
    st.subheader("Global Weekly Influenza Cases (2010-2026)")
    
    # grouping by date and summing all countries to get global weekly totals
    weekly = df.groupby('week_start_date')['confirmed_cases'].sum().reset_index()
    
    fig = px.line(
        weekly,
        x='week_start_date',
        y='confirmed_cases',
        title='',
        labels={'week_start_date': 'Date', 'confirmed_cases': 'Confirmed Cases'}
    )
    
    # annotation pointing to the covid dip around 2020-2021
    fig.add_annotation(
        x='2021-01-01',
        y=5000,
        text="COVID-19 reduced flu transmission",
        showarrow=True,
        arrowhead=1,
        ax=100,
        ay=-50,
        font=dict(size=11)
    )
    
    # annotation pointing to the record peak in february 2025
    fig.add_annotation(
        x='2025-02-10',
        y=85938,
        text="Peak: Feb 2025",
        showarrow=True,
        arrowhead=1,
        ax=-80,
        ay=-40,
        font=dict(size=11)
    )
    
    fig.update_traces(line_color='#0D9488')
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)

    # risk classification charts side by side
    st.subheader("Current Risk Classifications")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # bar chart showing risk score for each country
        colors = {'High': '#B91C1C', 'Medium': '#B45309', 'Low': '#22863A'}
        fig2 = px.bar(
            risk_df.sort_values('risk_score', ascending=False),
            x='country',
            y='risk_score',
            color='risk_level',
            color_discrete_map=colors,
            labels={'country': 'Country', 'risk_score': 'Risk Score', 'risk_level': 'Risk Level'},
            title='Regional Risk Scores'
        )
        fig2.update_layout(height=400, xaxis_tickangle=45)
        st.plotly_chart(fig2, use_container_width=True)
    
    with col2:
        # pie chart showing the split between low medium and high risk countries
        risk_counts = risk_df['risk_level'].value_counts().reset_index()
        risk_counts.columns = ['risk_level', 'count']
        fig3 = px.pie(
            risk_counts,
            values='count',
            names='risk_level',
            color='risk_level',
            color_discrete_map=colors,
            title='Risk Level Distribution'
        )
        fig3.update_layout(height=400)
        st.plotly_chart(fig3, use_container_width=True)

    st.markdown("---")
    # footnote explaining the asterisk on high risk countries
    st.caption("* High risk classification is based on recent confirmed cases, temperature conditions and ILI activity levels. Countries with lower scores may reflect underreporting rather than genuinely lower flu activity. This system is for academic purposes only.")

# trend analysis page
elif page == "Trend Analysis":
    st.title("Trend Analysis")
    st.markdown("Explore how influenza activity changes over time and across regions.")
    
    st.markdown("---")
    
    # country and year filters side by side
    col1, col2 = st.columns(2)
    with col1:
        # multiselect dropdown for choosing countries
        selected_countries = st.multiselect(
            "Select Countries",
            options=sorted(df['country'].unique()),
            default=['United States of America', 'United Kingdom, England', 'Australia', 'Brazil']
        )
    with col2:
        # slider for filtering by year range
        year_range = st.slider(
            "Select Year Range",
            min_value=int(df['week_start_date'].dt.year.min()),
            max_value=int(df['week_start_date'].dt.year.max()),
            value=(2015, 2026)
        )
    
    if selected_countries:
        # filtering the dataset based on what the user selected
        filtered = df[
            (df['country'].isin(selected_countries)) &
            (df['week_start_date'].dt.year >= year_range[0]) &
            (df['week_start_date'].dt.year <= year_range[1])
        ]
        
        # weekly flu cases over time for each selected country
        st.subheader("Weekly Flu Cases by Country")
        fig = px.line(
            filtered,
            x='week_start_date',
            y='confirmed_cases',
            color='country',
            labels={'week_start_date': 'Date', 'confirmed_cases': 'Confirmed Cases', 'country': 'Country'}
        )
        fig.update_layout(height=450)
        st.plotly_chart(fig, use_container_width=True)
        
        # seasonal patterns split by hemisphere
        # using separate charts so the scale difference doesnt hide the SH pattern
        st.subheader("Seasonal Patterns by Hemisphere")
        seasonal = filtered.groupby(['hemisphere', 'week'])['confirmed_cases'].mean().reset_index()
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Northern Hemisphere**")
            nh_data = seasonal[seasonal['hemisphere'] == 'NH']
            fig_nh = px.line(
                nh_data,
                x='week',
                y='confirmed_cases',
                labels={'week': 'Week of Year', 'confirmed_cases': 'Average Cases'},
                color_discrete_sequence=['#0D9488']
            )
            fig_nh.update_layout(height=350)
            st.plotly_chart(fig_nh, use_container_width=True)
        
        with col2:
            st.markdown("**Southern Hemisphere**")
            sh_data = seasonal[seasonal['hemisphere'] == 'SH']
            fig_sh = px.line(
                sh_data,
                x='week',
                y='confirmed_cases',
                labels={'week': 'Week of Year', 'confirmed_cases': 'Average Cases'},
                color_discrete_sequence=['#8B5CF6']
            )
            fig_sh.update_layout(height=350)
            st.plotly_chart(fig_sh, use_container_width=True)
        
        st.caption("Charts use separate y axis scales to show each hemisphere's seasonal pattern clearly. Northern hemisphere peaks in winter (weeks 1-10), southern hemisphere peaks in winter (weeks 20-30).")
        
        # yearly totals grouped by country as a bar chart
        st.subheader("Yearly Totals by Country")
        yearly = filtered.groupby(['year', 'country'])['confirmed_cases'].sum().reset_index()
        fig3 = px.bar(
            yearly,
            x='year',
            y='confirmed_cases',
            color='country',
            labels={'year': 'Year', 'confirmed_cases': 'Total Cases', 'country': 'Country'},
            barmode='group'
        )
        fig3.update_layout(height=400)
        st.plotly_chart(fig3, use_container_width=True)
    else:
        st.warning("Please select at least one country.")

# correlation analysis page
elif page == "Correlation Analysis":
    st.title("Correlation Analysis")
    st.markdown("Examining the relationship between environmental conditions and influenza activity.")
    
    st.markdown("---")
    
    # filtering out zero case rows before calculating correlation
    # so weeks with no reported cases dont skew the results
    df_corr = df[df['confirmed_cases'] > 0].copy()
    
    # pearson correlation between cases and each weather variable
    temp_corr = df_corr['confirmed_cases'].corr(df_corr['avg_temperature'])
    humid_corr = df_corr['confirmed_cases'].corr(df_corr['avg_humidity'])
    
    # showing both correlation values as metric boxes
    col1, col2 = st.columns(2)
    with col1:
        st.metric(
            "Temperature Correlation",
            f"{temp_corr:.3f}",
            delta="Negative — colder = more flu",
            delta_color="inverse"
        )
    with col2:
        st.metric(
            "Humidity Correlation",
            f"{humid_corr:.3f}",
            delta="Near zero — weak relationship"
        )
    
    st.markdown("---")
    
    # dropdown to select a specific country for the scatter plots
    selected_country = st.selectbox(
        "Select Country",
        options=sorted(df['country'].unique()),
        index=list(sorted(df['country'].unique())).index('United Kingdom, England')
    )
    
    # filtering to just the selected country
    country_data = df_corr[df_corr['country'] == selected_country]
    
    col1, col2 = st.columns(2)
    
    with col1:
        # scatter plot with OLS trend line for temperature vs cases
        st.subheader("Temperature vs Flu Cases")
        fig = px.scatter(
            country_data,
            x='avg_temperature',
            y='confirmed_cases',
            trendline='ols',
            trendline_color_override='red',
            labels={
                'avg_temperature': 'Average Weekly Temperature (°C)',
                'confirmed_cases': 'Confirmed Cases'
            },
            color_discrete_sequence=['#0D9488']
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # scatter plot with OLS trend line for humidity vs cases
        st.subheader("Humidity vs Flu Cases")
        fig2 = px.scatter(
            country_data,
            x='avg_humidity',
            y='confirmed_cases',
            trendline='ols',
            trendline_color_override='red',
            labels={
                'avg_humidity': 'Average Weekly Humidity (%)',
                'confirmed_cases': 'Confirmed Cases'
            },
            color_discrete_sequence=['#028090']
        )
        fig2.update_layout(height=400)
        st.plotly_chart(fig2, use_container_width=True)
    
    st.info("Trend lines are calculated using Ordinary Least Squares (OLS) regression.")

# risk scoring page
elif page == "Risk Scoring":
    st.title("Regional Risk Scoring")
    st.markdown("Countries classified into Low, Medium and High risk based on recent flu activity, temperature conditions and ILI activity levels.")
    
    st.markdown("---")
    
    # splitting countries into three separate dataframes by risk level
    col1, col2, col3 = st.columns(3)
    
    high = risk_df[risk_df['risk_level'] == 'High']
    medium = risk_df[risk_df['risk_level'] == 'Medium']
    low = risk_df[risk_df['risk_level'] == 'Low']
    
    # displaying each risk group in its own column with colour coded boxes
    with col1:
        st.error(f"🔴 High Risk ({len(high)} countries)")
        for _, row in high.iterrows():
            st.write(f"**{row['country']}** — {row['risk_score']:.3f}")
    
    with col2:
        st.warning(f"🟡 Medium Risk ({len(medium)} countries)")
        for _, row in medium.iterrows():
            st.write(f"**{row['country']}** — {row['risk_score']:.3f}")
    
    with col3:
        st.success(f"🟢 Low Risk ({len(low)} countries)")
        for _, row in low.iterrows():
            st.write(f"**{row['country']}** — {row['risk_score']:.3f}")
    
    st.markdown("---")
    
    # horizontal bar chart showing all countries ranked by risk score
    colors = {'High': '#B91C1C', 'Medium': '#B45309', 'Low': '#22863A'}
    fig = px.bar(
        risk_df.sort_values('risk_score', ascending=True),
        x='risk_score',
        y='country',
        color='risk_level',
        color_discrete_map=colors,
        orientation='h',
        labels={'risk_score': 'Risk Score', 'country': 'Country', 'risk_level': 'Risk Level'},
        title='Risk Scores by Country'
    )
    fig.update_layout(height=600)
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    # important limitation about underreporting bias in lower income countries
    st.warning("**Limitation:** Countries with lower risk scores may reflect underreporting rather than genuinely lower flu activity. Countries with less testing infrastructure tend to report fewer cases. This classification should be interpreted alongside knowledge of each country's reporting capacity.")

# forecasting page
elif page == "Forecasting":
    st.title("Flu Activity Forecasting")
    st.markdown("Short-term influenza activity estimates comparing two forecasting approaches — linear regression and rolling average.")
    
    st.markdown("---")
    
    # loading the forecast results that were saved from model.py
    forecast_df = pd.read_csv('outputs/tables/forecast_results.csv')
    forecast_df['week_start_date'] = pd.to_datetime(forecast_df['week_start_date'])
    
    # calculating performance metrics for both models
    from sklearn.metrics import mean_absolute_error, r2_score
    
    lr_mae = mean_absolute_error(forecast_df['confirmed_cases'], forecast_df['lr_predicted_cases'])
    lr_r2 = r2_score(forecast_df['confirmed_cases'], forecast_df['lr_predicted_cases'])
    
    rolling_mae = mean_absolute_error(forecast_df['confirmed_cases'], forecast_df['rolling_predicted_cases'])
    rolling_r2 = r2_score(forecast_df['confirmed_cases'], forecast_df['rolling_predicted_cases'])
    
    # side by side model comparison metrics
    st.subheader("Model Comparison")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Linear Regression**")
        m1, m2 = st.columns(2)
        with m1:
            st.metric("R² Score", f"{lr_r2:.3f}")
        with m2:
            st.metric("MAE", f"{lr_mae:,.0f} cases")
    
    with col2:
        st.markdown("**Rolling Average**")
        m3, m4 = st.columns(2)
        with m3:
            st.metric("R² Score", f"{rolling_r2:.3f}")
        with m4:
            st.metric("MAE", f"{rolling_mae:,.0f} cases")
    
    st.markdown("---")
    
    # chart showing actual cases vs both model predictions
    st.subheader("Actual vs Predicted Cases — United States (2025-2026)")
    
    fig = go.Figure()
    
    # actual case counts in teal
    fig.add_trace(go.Scatter(
        x=forecast_df['week_start_date'],
        y=forecast_df['confirmed_cases'],
        name='Actual Cases',
        line=dict(color='#0D9488', width=2)
    ))
    
    # linear regression predictions in red dashed
    fig.add_trace(go.Scatter(
        x=forecast_df['week_start_date'],
        y=forecast_df['lr_predicted_cases'],
        name=f'Linear Regression (R²={lr_r2:.3f})',
        line=dict(color='#B91C1C', width=2, dash='dash')
    ))
    
    # rolling average predictions in orange dotted
    fig.add_trace(go.Scatter(
        x=forecast_df['week_start_date'],
        y=forecast_df['rolling_predicted_cases'],
        name=f'Rolling Average (R²={rolling_r2:.3f})',
        line=dict(color='#F59E0B', width=2, dash='dot')
    ))
    
    fig.update_layout(
        height=500,
        xaxis_title='Date',
        yaxis_title='Confirmed Cases',
        legend=dict(orientation='h', yanchor='bottom', y=1.02)
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # key findings for each model
    st.subheader("Key Findings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.info("**Linear Regression** provides a stable baseline estimate throughout the year but significantly underestimates peak case counts. It captures the general seasonal direction but misses the magnitude of outbreaks.")
    
    with col2:
        st.info("**Rolling Average** better captures seasonal patterns in typical years by using historical week-by-week averages. It performs better in the second half of the test period where flu activity returned to more historically normal levels.")
    
    # explaining why the february 2025 peak was unpredictable
    st.warning("**Why both models missed the February 2025 peak:** The anomalous spike to 56,000 cases likely reflects the COVID-19 immunity debt effect — reduced flu exposure during 2020-2021 left populations more vulnerable when restrictions lifted. No historical model could predict this unprecedented level of activity.")
    
    st.markdown("---")
    # future improvements section
    st.info("**Future Improvements:** Both models have limitations when dealing with anomalous flu seasons. More sophisticated approaches such as XGBoost models would better capture non-linear patterns and could be explored in future work.")