import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
import logging

class CarbonCalculator:
    """Core class for carbon emissions calculations and budget analysis."""
    
    def __init__(self):
        self.activity_data = None
        self.emission_factors = None
        self.budget_data = None
        self.results = {}
        
    def load_data(self, activity_df: pd.DataFrame, 
                  emission_factors_df: pd.DataFrame, 
                  budget_df: pd.DataFrame):
        """Load the three required CSV dataframes."""
        self.activity_data = activity_df
        self.emission_factors = emission_factors_df
        self.budget_data = budget_df
        
    def calculate_co2e(self) -> Dict:
        """Calculate CO₂e emissions from activity data."""
        if not all([self.activity_data is not None, 
                   self.emission_factors is not None]):
            raise ValueError("Activity data and emission factors must be loaded first")
        
        # Merge activity data with emission factors
        merged_data = self.activity_data.merge(
            self.emission_factors, 
            left_on='source', 
            right_on='source', 
            how='left'
        )
        
        # Calculate CO₂e for each activity
        merged_data['co2e_kg'] = merged_data['amount'] * merged_data['ef_kgco2e_per_unit']
        merged_data['co2e_t'] = merged_data['co2e_kg'] / 1000
        
        # Aggregate by site and source
        site_totals = merged_data.groupby(['month', 'site', 'source']).agg({
            'co2e_t': 'sum',
            'amount': 'sum'
        }).reset_index()
        
        # Company totals
        company_totals = merged_data.groupby(['month', 'source']).agg({
            'co2e_t': 'sum',
            'amount': 'sum'
        }).reset_index()
        company_totals['site'] = 'Company'
        
        # Combine results
        all_totals = pd.concat([site_totals, company_totals], ignore_index=True)
        
        self.results['detailed'] = merged_data
        self.results['aggregated'] = all_totals
        
        return self.results
    
    def calculate_variance(self) -> Dict:
        """Calculate variance against budget."""
        if not self.results:
            self.calculate_co2e()
        
        # Get total emissions by month
        monthly_totals = self.results['aggregated'].groupby('month').agg({
            'co2e_t': 'sum'
        }).reset_index()
        
        # Merge with budget
        variance_data = monthly_totals.merge(
            self.budget_data, 
            on='month', 
            how='left'
        )
        
        # Calculate variance
        variance_data['variance_t'] = variance_data['co2e_t'] - variance_data['carbon_budget_tco2e']
        variance_data['variance_pct'] = (variance_data['variance_t'] / variance_data['carbon_budget_tco2e']) * 100
        variance_data['status'] = variance_data['variance_t'].apply(
            lambda x: 'Favorable' if x < 0 else 'Unfavorable'
        )
        
        self.results['variance'] = variance_data
        return variance_data
    
    def get_top_drivers(self, month: str = None) -> pd.DataFrame:
        """Get top 5 emission drivers."""
        if not self.results:
            self.calculate_co2e()
        
        data = self.results['aggregated']
        if month:
            data = data[data['month'] == month]
        
        # Get company totals for the month
        company_data = data[data['site'] == 'Company'].copy()
        company_data = company_data.sort_values('co2e_t', ascending=False)
        
        # Calculate percentages
        total_co2e = company_data['co2e_t'].sum()
        company_data['percentage'] = (company_data['co2e_t'] / total_co2e) * 100
        
        return company_data.head(5)
    
    def get_action_recommendations(self, month: str) -> List[Dict]:
        """Generate specific action recommendations."""
        variance_data = self.calculate_variance()
        month_variance = variance_data[variance_data['month'] == month]
        
        if month_variance.empty:
            return []
        
        variance_t = month_variance['variance_t'].iloc[0]
        
        if variance_t <= 0:
            return [{"action": "On target", "description": "No reductions needed"}]
        
        # Get top drivers for the month
        top_drivers = self.get_top_drivers(month)
        recommendations = []
        
        for _, driver in top_drivers.iterrows():
            source = driver['source']
            co2e_t = driver['co2e_t']
            amount = driver['amount']
            
            # Calculate reduction needed
            reduction_needed = variance_t * (co2e_t / top_drivers['co2e_t'].sum())
            
            # Get emission factor
            ef = self.emission_factors[self.emission_factors['source'] == source]['ef_kgco2e_per_unit'].iloc[0]
            
            # Calculate amount to reduce
            amount_to_reduce = (reduction_needed * 1000) / ef
            
            recommendations.append({
                "source": source,
                "current_amount": amount,
                "reduction_needed_tco2e": round(reduction_needed, 3),
                "amount_to_reduce": round(amount_to_reduce, 0),
                "unit": self.emission_factors[self.emission_factors['source'] == source]['unit'].iloc[0],
                "priority": len(recommendations) + 1
            })
        
        return recommendations
