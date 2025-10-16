import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from carbon_calculator import CarbonCalculator
import io

# Page configuration
st.set_page_config(
    page_title="Carbon Budget Controller",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #2E8B57;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #2E8B57;
    }
    .variance-positive {
        color: #d73027;
        font-weight: bold;
    }
    .variance-negative {
        color: #1a9641;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

def create_budget_gauge(actual: float, budget: float, title: str):
    """Create a gauge chart for budget vs actual."""
    variance = actual - budget
    variance_pct = (variance / budget) * 100
    
    fig = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = actual,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': title},
        delta = {'reference': budget, 'valueformat': '.3f'},
        gauge = {
            'axis': {'range': [None, budget * 1.5]},
            'bar': {'color': "darkgreen"},
            'steps': [
                {'range': [0, budget], 'color': "lightgray"},
                {'range': [budget, budget * 1.2], 'color': "yellow"},
                {'range': [budget * 1.2, budget * 1.5], 'color': "red"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': budget
            }
        }
    ))
    
    fig.update_layout(height=300)
    return fig

def create_top_drivers_chart(top_drivers_df: pd.DataFrame):
    """Create a horizontal bar chart for top emission drivers."""
    fig = px.bar(
        top_drivers_df, 
        x='co2e_t', 
        y='source',
        orientation='h',
        title="Top 5 Emission Drivers",
        labels={'co2e_t': 'CO₂e (tonnes)', 'source': 'Source'},
        color='co2e_t',
        color_continuous_scale='RdYlGn_r'
    )
    
    fig.update_layout(height=400, yaxis={'categoryorder':'total ascending'})
    return fig

def create_variance_table(variance_df: pd.DataFrame):
    """Create a styled variance table."""
    styled_df = variance_df.copy()
    styled_df['variance_t'] = styled_df['variance_t'].round(3)
    styled_df['variance_pct'] = styled_df['variance_pct'].round(1)
    
    return styled_df

def main():
    # Header
    st.markdown('<h1 class="main-header">🌱 Carbon Budget Controller</h1>', unsafe_allow_html=True)
    
    # Sidebar for file uploads
    st.sidebar.header("📁 Data Upload")
    
    # File upload sections
    st.sidebar.subheader("Activity Data")
    activity_file = st.sidebar.file_uploader(
        "Upload Activity CSV", 
        type=['csv'],
        help="Format: month, site, source, amount, unit"
    )
    
    st.sidebar.subheader("Emission Factors")
    emission_factors_file = st.sidebar.file_uploader(
        "Upload Emission Factors CSV", 
        type=['csv'],
        help="Format: source, unit, ef_kgco2e_per_unit"
    )
    
    st.sidebar.subheader("Budget Data")
    budget_file = st.sidebar.file_uploader(
        "Upload Budget CSV", 
        type=['csv'],
        help="Format: month, site, carbon_budget_tco2e"
    )
    
    # Initialize calculator
    calculator = CarbonCalculator()
    
    # Process data if all files are uploaded
    if all([activity_file, emission_factors_file, budget_file]):
        try:
            # Load data
            activity_df = pd.read_csv(activity_file)
            emission_factors_df = pd.read_csv(emission_factors_file)
            budget_df = pd.read_csv(budget_file)
            
            # Load into calculator
            calculator.load_data(activity_df, emission_factors_df, budget_df)
            
            # Calculate results
            results = calculator.calculate_co2e()
            variance_data = calculator.calculate_variance()
            
            # Get latest month data
            latest_month = variance_data['month'].iloc[-1]
            latest_variance = variance_data.iloc[-1]
            
            # Main dashboard
            st.header("📊 Executive Dashboard")
            
            # Key metrics row
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric(
                    "Actual CO₂e",
                    f"{latest_variance['co2e_t']:.3f} t",
                    delta=f"{latest_variance['variance_t']:.3f} t"
                )
            
            with col2:
                st.metric(
                    "Budget CO₂e",
                    f"{latest_variance['carbon_budget_tco2e']:.3f} t"
                )
            
            with col3:
                variance_class = "variance-negative" if latest_variance['variance_t'] < 0 else "variance-positive"
                st.markdown(f"""
                <div class="metric-card">
                    <h4>Variance</h4>
                    <p class="{variance_class}">{latest_variance['variance_t']:.3f} t</p>
                    <p class="{variance_class}">{latest_variance['variance_pct']:.1f}%</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col4:
                status_color = "🟢" if latest_variance['variance_t'] < 0 else "🔴"
                st.markdown(f"""
                <div class="metric-card">
                    <h4>Status</h4>
                    <p>{status_color} {latest_variance['status']}</p>
                </div>
                """, unsafe_allow_html=True)
            
            # Budget gauge
            st.subheader("🎯 Budget Performance")
            gauge_fig = create_budget_gauge(
                latest_variance['co2e_t'], 
                latest_variance['carbon_budget_tco2e'],
                f"Carbon Budget - {latest_month}"
            )
            st.plotly_chart(gauge_fig, use_container_width=True)
            
            # Two column layout for charts
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("📈 Top Emission Drivers")
                top_drivers = calculator.get_top_drivers(latest_month)
                drivers_fig = create_top_drivers_chart(top_drivers)
                st.plotly_chart(drivers_fig, use_container_width=True)
            
            with col2:
                st.subheader("📋 Variance Analysis")
                variance_table = create_variance_table(variance_data)
                st.dataframe(variance_table, use_container_width=True)
            
            # Action recommendations
            st.subheader("🎯 Action Recommendations")
            recommendations = calculator.get_action_recommendations(latest_month)
            
            if recommendations:
                for i, rec in enumerate(recommendations):
                    if rec.get("action") == "On target":
                        st.success("✅ On target - No reductions needed")
                    else:
                        with st.expander(f"Priority {rec['priority']}: Reduce {rec['source']}"):
                            st.write(f"**Current Amount:** {rec['current_amount']:,.0f} {rec['unit']}")
                            st.write(f"**Reduction Needed:** {rec['reduction_needed_tco2e']:.3f} tCO₂e")
                            st.write(f"**Amount to Reduce:** {rec['amount_to_reduce']:,.0f} {rec['unit']}")
                            
                            # Quick win suggestions
                            if rec['source'] == 'electricity':
                                st.write("💡 **Quick Wins:** LED retrofits, HVAC optimization, load shifting")
                            elif rec['source'] == 'diesel':
                                st.write("💡 **Quick Wins:** Route optimization, vehicle maintenance, fuel efficiency")
                            elif 'freight' in rec['source']:
                                st.write("💡 **Quick Wins:** Mode switching, consolidation, route optimization")
            
            # Export section
            st.subheader("📄 Export Reports")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("📊 Download Variance Report"):
                    csv = variance_data.to_csv(index=False)
                    st.download_button(
                        label="Download CSV",
                        data=csv,
                        file_name=f"carbon_variance_report_{latest_month}.csv",
                        mime="text/csv"
                    )
            
            with col2:
                if st.button("📈 Download Detailed Data"):
                    detailed_csv = results['detailed'].to_csv(index=False)
                    st.download_button(
                        label="Download CSV",
                        data=detailed_csv,
                        file_name=f"detailed_carbon_data_{latest_month}.csv",
                        mime="text/csv"
                    )
            
        except Exception as e:
            st.error(f"Error processing data: {str(e)}")
            st.write("Please check your CSV file formats and try again.")
    
    else:
        # Show sample data format
        st.info("👆 Please upload all three CSV files to get started")
        
        st.subheader("📋 Expected CSV Formats")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.write("**Activity Data**")
            sample_activity = pd.DataFrame({
                'month': ['2025-10', '2025-10', '2025-10'],
                'site': ['Plant A', 'Plant A', 'Network'],
                'source': ['electricity', 'diesel', 'freight_road'],
                'amount': [12000, 800, 10000],
                'unit': ['kWh', 'liter', 'tonne_km']
            })
            st.dataframe(sample_activity)
        
        with col2:
            st.write("**Emission Factors**")
            sample_ef = pd.DataFrame({
                'source': ['electricity', 'diesel', 'freight_road'],
                'unit': ['kWh', 'liter', 'tonne_km'],
                'ef_kgco2e_per_unit': [0.50, 2.68, 0.062]
            })
            st.dataframe(sample_ef)
        
        with col3:
            st.write("**Budget Data**")
            sample_budget = pd.DataFrame({
                'month': ['2025-10'],
                'site': ['Company'],
                'carbon_budget_tco2e': [8.0]
            })
            st.dataframe(sample_budget)

if __name__ == "__main__":
    main()
