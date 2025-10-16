from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import pandas as pd
import io
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend

class PDFReportGenerator:
    """Generate PDF reports for carbon budget analysis."""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
    
    def setup_custom_styles(self):
        """Setup custom paragraph styles."""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkgreen
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=12,
            textColor=colors.darkblue
        ))
    
    def create_budget_gauge_image(self, actual: float, budget: float, month: str) -> io.BytesIO:
        """Create a budget gauge image for PDF."""
        fig, ax = plt.subplots(figsize=(8, 6))
        
        # Create gauge
        theta = np.linspace(0, np.pi, 100)
        r = np.ones_like(theta)
        
        # Plot gauge background
        ax.plot(theta, r, 'k-', linewidth=3)
        
        # Color zones
        green_theta = theta[theta <= np.pi/2]
        yellow_theta = theta[(theta > np.pi/2) & (theta <= 2*np.pi/3)]
        red_theta = theta[theta > 2*np.pi/3]
        
        ax.fill_between(green_theta, 0, 1, alpha=0.3, color='green')
        ax.fill_between(yellow_theta, 0, 1, alpha=0.3, color='yellow')
        ax.fill_between(red_theta, 0, 1, alpha=0.3, color='red')
        
        # Add actual value indicator
        actual_angle = (actual / budget) * np.pi
        if actual_angle > np.pi:
            actual_angle = np.pi
        
        ax.plot([actual_angle, actual_angle], [0, 1.1], 'r-', linewidth=4)
        
        # Add text
        ax.text(0, 0, f'Actual: {actual:.3f} tCO₂e\nBudget: {budget:.3f} tCO₂e\nVariance: {actual-budget:+.3f} tCO₂e', 
                ha='center', va='center', fontsize=12, bbox=dict(boxstyle="round,pad=0.3", facecolor="white"))
        
        ax.set_xlim(0, np.pi)
        ax.set_ylim(0, 1.2)
        ax.set_title(f'Carbon Budget Performance - {month}', fontsize=14, fontweight='bold')
        ax.axis('off')
        
        # Save to bytes
        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png', dpi=150, bbox_inches='tight')
        img_buffer.seek(0)
        plt.close()
        
        return img_buffer
    
    def create_top_drivers_image(self, top_drivers_df: pd.DataFrame) -> io.BytesIO:
        """Create top drivers chart image for PDF."""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        bars = ax.barh(top_drivers_df['source'], top_drivers_df['co2e_t'])
        ax.set_xlabel('CO₂e (tonnes)')
        ax.set_title('Top 5 Emission Drivers', fontsize=14, fontweight='bold')
        
        # Add value labels on bars
        for i, bar in enumerate(bars):
            width = bar.get_width()
            ax.text(width + 0.01, bar.get_y() + bar.get_height()/2, 
                   f'{width:.3f}', ha='left', va='center')
        
        plt.tight_layout()
        
        # Save to bytes
        img_buffer = io.BytesIO()
        plt.savefig(img_buffer, format='png', dpi=150, bbox_inches='tight')
        img_buffer.seek(0)
        plt.close()
        
        return img_buffer
    
    def create_variance_table(self, variance_df: pd.DataFrame) -> Table:
        """Create a formatted variance table for PDF."""
        # Prepare data
        data = [['Month', 'Actual (tCO₂e)', 'Budget (tCO₂e)', 'Variance (tCO₂e)', 'Variance (%)', 'Status']]
        
        for _, row in variance_df.iterrows():
            status_color = 'Favorable' if row['variance_t'] < 0 else 'Unfavorable'
            data.append([
                row['month'],
                f"{row['co2e_t']:.3f}",
                f"{row['carbon_budget_tco2e']:.3f}",
                f"{row['variance_t']:+.3f}",
                f"{row['variance_pct']:+.1f}",
                status_color
            ])
        
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        return table
    
    def create_action_recommendations_table(self, recommendations: list) -> Table:
        """Create action recommendations table for PDF."""
        if not recommendations or recommendations[0].get("action") == "On target":
            data = [['Status', 'Description'], ['On Target', 'No reductions needed']]
        else:
            data = [['Priority', 'Source', 'Current Amount', 'Reduction Needed (tCO₂e)', 'Amount to Reduce', 'Unit']]
            
            for rec in recommendations:
                data.append([
                    str(rec['priority']),
                    rec['source'],
                    f"{rec['current_amount']:,.0f}",
                    f"{rec['reduction_needed_tco2e']:.3f}",
                    f"{rec['amount_to_reduce']:,.0f}",
                    rec['unit']
                ])
        
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 9)
        ]))
        
        return table
    
    def generate_report(self, calculator: 'CarbonCalculator', month: str, output_path: str):
        """Generate complete PDF report."""
        # Get data
        variance_data = calculator.calculate_variance()
        latest_variance = variance_data[variance_data['month'] == month].iloc[0]
        top_drivers = calculator.get_top_drivers(month)
        recommendations = calculator.get_action_recommendations(month)
        
        # Create PDF
        doc = SimpleDocTemplate(output_path, pagesize=A4)
        story = []
        
        # Title
        story.append(Paragraph("Carbon Budget Controller Report", self.styles['CustomTitle']))
        story.append(Paragraph(f"Monthly Analysis - {month}", self.styles['SectionHeader']))
        story.append(Spacer(1, 20))
        
        # Executive Summary
        story.append(Paragraph("Executive Summary", self.styles['SectionHeader']))
        
        summary_text = f"""
        <b>Actual Emissions:</b> {latest_variance['co2e_t']:.3f} tCO₂e<br/>
        <b>Budget Target:</b> {latest_variance['carbon_budget_tco2e']:.3f} tCO₂e<br/>
        <b>Variance:</b> {latest_variance['variance_t']:+.3f} tCO₂e ({latest_variance['variance_pct']:+.1f}%)<br/>
        <b>Status:</b> {latest_variance['status']}<br/>
        """
        story.append(Paragraph(summary_text, self.styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Budget Performance Chart
        story.append(Paragraph("Budget Performance", self.styles['SectionHeader']))
        gauge_img = self.create_budget_gauge_image(
            latest_variance['co2e_t'], 
            latest_variance['carbon_budget_tco2e'],
            month
        )
        story.append(Image(gauge_img, width=6*inch, height=4.5*inch))
        story.append(Spacer(1, 20))
        
        # Top Drivers Chart
        story.append(Paragraph("Top Emission Drivers", self.styles['SectionHeader']))
        drivers_img = self.create_top_drivers_image(top_drivers)
        story.append(Image(drivers_img, width=7*inch, height=4*inch))
        story.append(Spacer(1, 20))
        
        # Variance Table
        story.append(Paragraph("Variance Analysis", self.styles['SectionHeader']))
        variance_table = self.create_variance_table(variance_data)
        story.append(variance_table)
        story.append(Spacer(1, 20))
        
        # Action Recommendations
        story.append(Paragraph("Action Recommendations", self.styles['SectionHeader']))
        recommendations_table = self.create_action_recommendations_table(recommendations)
        story.append(recommendations_table)
        story.append(Spacer(1, 20))
        
        # Quick Win Suggestions
        if recommendations and recommendations[0].get("action") != "On target":
            story.append(Paragraph("Quick Win Suggestions", self.styles['SectionHeader']))
            
            suggestions_text = """
            <b>Electricity:</b> LED retrofits, HVAC optimization, load shifting to off-peak hours<br/>
            <b>Diesel:</b> Route optimization, vehicle maintenance, fuel efficiency improvements<br/>
            <b>Freight:</b> Mode switching (road to rail), consolidation, route optimization<br/>
            <b>General:</b> Energy audits, process optimization, employee awareness programs<br/>
            """
            story.append(Paragraph(suggestions_text, self.styles['Normal']))
        
        # Build PDF
        doc.build(story)
        
        return output_path
