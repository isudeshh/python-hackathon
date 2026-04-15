import base64
from io import BytesIO
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.io as pio
import pandas as pd
import numpy as np
from dashboard.db.mongo_client import get_waste_data

# Ensure Matplotlib doesn't try to open windows
plt.switch_backend('Agg')

def get_base64_image(fig):
    buffer = BytesIO()
    fig.savefig(buffer, format='png', bbox_inches='tight', transparent=True)
    buffer.seek(0)
    image_png = buffer.getvalue()
    buffer.close()
    plt.close(fig)
    return base64.b64encode(image_png).decode('utf-8')

def get_visualizations(selected_city=None):
    df = get_waste_data()
    df['date'] = pd.to_datetime(df['date'])
    plots = {}
    
    cities = sorted(df['region'].unique().tolist())
    
    # Calculate Leaderboard BEFORE filtering for the active city dashboard
    leaderboard_df = df.groupby('region')[['segregation_efficiency', 'collection_efficiency']].mean()
    leaderboard_df['sustainability_score'] = (leaderboard_df['segregation_efficiency'] + leaderboard_df['collection_efficiency']) / 2
    leaderboard = leaderboard_df.sort_values('sustainability_score', ascending=False).head(5).reset_index().to_dict('records')

    if selected_city and selected_city in cities:
        df = df[df['region'] == selected_city]
        
    # 1. Total waste by region (Matplotlib)
    fig1, ax1 = plt.subplots(figsize=(8, 4))
    waste_by_region = df.groupby('region')['waste_generated_tons'].sum().sort_values(ascending=False)
    ax1.bar(waste_by_region.index, waste_by_region.values, color='#10b981')
    ax1.set_title('Waste Analysis by Region', color='white', pad=20)
    ax1.set_ylabel('Waste (Tons)', color='white')
    ax1.tick_params(colors='white')
    fig1.patch.set_facecolor('none')
    ax1.set_facecolor('none')
    for tick in ax1.get_xticklabels():
        tick.set_rotation(45)
    plots['total_waste_region'] = get_base64_image(fig1)

    # 2. Seasonal Variation (Plotly)
    seasonal_data = df.groupby(['date', 'season'])['waste_generated_tons'].sum().reset_index()
    seasonal_data = seasonal_data.sort_values('date')
    fig2 = px.line(seasonal_data, x='date', y='waste_generated_tons', color='season',
                   title='Waste Generation Trends',
                   template='plotly_dark')
    fig2.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                       font=dict(color='white'), margin=dict(l=20, r=20, t=40, b=20))
    plots['seasonal_variation'] = pio.to_html(fig2, full_html=False, include_plotlyjs=False)

    # 3. Population Density vs Waste Generated (Plotly Scatter)
    fig3 = px.scatter(df, x='population_density', y='waste_generated_tons', color='urbanization_level',
                      hover_data=['region'], title='Demographics vs Waste Output',
                      template='plotly_dark', color_continuous_scale='Viridis')
    fig3.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    plots['pop_vs_waste'] = pio.to_html(fig3, full_html=False, include_plotlyjs=False)
    
    # 4. Regional Inefficiency (Matplotlib)
    fig4, ax4 = plt.subplots(figsize=(8, 4))
    eff_data = df.groupby('region')[['segregation_efficiency', 'collection_efficiency']].mean()
    eff_data.plot(kind='bar', ax=ax4, color=['#3b82f6', '#f59e0b'])
    ax4.set_title('Average Operational Efficiency', color='white')
    ax4.tick_params(colors='white')
    fig4.patch.set_facecolor('none')
    ax4.set_facecolor('none')
    legend = ax4.legend(facecolor='black', edgecolor='white')
    for text in legend.get_texts():
        text.set_color('white')
    plots['efficiency_region'] = get_base64_image(fig4)

    # EXTRA CREATIVE: 5. Predictive Forecast (3 Month Trend)
    df_sorted = df.sort_values('date')
    last_date = df_sorted['date'].max()
    future_dates = pd.date_range(start=last_date + pd.Timedelta(days=30), periods=3, freq='ME')
    
    # Simple linear forecast
    y = df_sorted.groupby('date')['waste_generated_tons'].sum().values
    x = np.arange(len(y))
    if len(x) > 1:
        z = np.polyfit(x, y, 1)
        p = np.poly1d(z)
        forecast_values = [p(len(x) + i) for i in range(3)]
    else:
        forecast_values = [y[0]] * 3

    forecast_df = pd.DataFrame({'date': future_dates, 'waste_generated_tons': forecast_values})
    fig5 = px.line(forecast_df, x='date', y='waste_generated_tons', 
                   title='AI Predictive Projection (Next 3 Months)',
                   line_dash_sequence=['dash'], template='plotly_dark')
    fig5.update_traces(line_color='#ef4444')
    fig5.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    plots['forecast'] = pio.to_html(fig5, full_html=False, include_plotlyjs=False)

    # 6. Key Metrics & Eco-Impacts
    total_waste = df['waste_generated_tons'].sum()
    metrics = {
        'total_waste': f"{total_waste:,.0f}",
        'avg_segregation': f"{df['segregation_efficiency'].mean():.1f}%",
        'avg_collection': f"{df['collection_efficiency'].mean():.1f}%",
        # Eco-Impacts
        'trees_saved': f"{int(total_waste * 0.42)}", # Approx factor for mixed waste recycling potential
        'energy_potential': f"{int(total_waste * 280):,}", # kWh potential from organic fraction
        'co2_offset': f"{total_waste * 1.15:.1f}", # Tons of CO2
        'leaderboard': leaderboard
    }

    return plots, metrics, cities
