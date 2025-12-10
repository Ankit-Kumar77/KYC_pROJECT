import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings('ignore')

class KYCAnalyzer:
    """Comprehensive KYC data analyzer with insights and visualizations"""
    
    def __init__(self, excel_path):
        """Initialize analyzer with Excel data"""
        import os
        from pathlib import Path
        
        # Check if file exists
        if not os.path.exists(excel_path):
            raise FileNotFoundError(f"Excel file not found: {excel_path}")
        
        self.df = pd.read_excel(excel_path, header=0)
        self.df.columns = self.df.iloc[0]
        self.df = self.df[1:].reset_index(drop=True)
        self.df = self.df.drop(columns=[self.df.columns[0]])  # Drop NaN column
        
        # Convert data types with error handling
        try:
            self.df['Failure Percentage'] = self.df['Failure Percentage'].astype(float)
            self.df['Time Taken (in seconds)'] = self.df['Time Taken (in seconds)'].astype(int)
            self.df['Attempt Count'] = self.df['Attempt Count'].astype(int)
        except Exception as e:
            raise ValueError(f"Error converting data types: {e}")
        
        print("✓ Data loaded successfully!")
        print(f"Total records: {len(self.df)}")
        
    def get_summary_stats(self):
        """Get comprehensive summary statistics"""
        stats = {
            'total_customers': len(self.df),
            'successful_kyc': len(self.df[self.df['Error'] == 'KYC Successful']),
            'failed_kyc': len(self.df[self.df['Error'] != 'KYC Successful']),
            'avg_failure_rate': self.df['Failure Percentage'].mean(),
            'avg_time_taken': self.df['Time Taken (in seconds)'].mean(),
            'max_time_taken': self.df['Time Taken (in seconds)'].max(),
            'avg_attempts': self.df['Attempt Count'].mean(),
            'max_attempts_exceeded': len(self.df[self.df['Error'].str.contains('Maximum', na=False)])
        }
        
        stats['success_rate'] = (stats['successful_kyc'] / stats['total_customers']) * 100
        stats['failure_rate'] = (stats['failed_kyc'] / stats['total_customers']) * 100
        
        return stats
    
    def analyze_stages(self):
        """Analyze drop-off at each KYC stage"""
        stage_analysis = self.df.groupby('Stage Name').agg({
            'Failure Percentage': ['mean', 'max', 'min'],
            'Time Taken (in seconds)': ['mean', 'max', 'min'],
            'Attempt Count': 'mean',
            'Customer ID': 'count'
        }).round(2)
        
        stage_analysis.columns = ['Avg_Failure_%', 'Max_Failure_%', 'Min_Failure_%',
                                   'Avg_Time_Sec', 'Max_Time_Sec', 'Min_Time_Sec',
                                   'Avg_Attempts', 'Customer_Count']
        
        return stage_analysis.sort_values('Avg_Failure_%', ascending=False)
    
    def analyze_errors(self):
        """Analyze error distribution"""
        error_analysis = self.df.groupby('Error').agg({
            'Customer ID': 'count',
            'Failure Percentage': 'mean',
            'Time Taken (in seconds)': 'mean',
            'Attempt Count': 'mean'
        }).round(2)
        
        error_analysis.columns = ['Count', 'Avg_Failure_%', 'Avg_Time_Sec', 'Avg_Attempts']
        error_analysis['Percentage'] = (error_analysis['Count'] / len(self.df) * 100).round(2)
        
        return error_analysis.sort_values('Count', ascending=False)
    
    def identify_bottlenecks(self):
        """Identify key bottlenecks in KYC process"""
        bottlenecks = []
        
        # High time-consuming stages
        high_time_stages = self.df.groupby('Stage Name')['Time Taken (in seconds)'].mean()
        for stage, time in high_time_stages.items():
            if time > 20:  # Threshold: >20 seconds
                bottlenecks.append({
                    'type': 'High Response Time',
                    'stage': stage,
                    'value': f"{time:.2f} seconds",
                    'severity': 'High' if time > 30 else 'Medium'
                })
        
        # High failure stages
        high_failure_stages = self.df.groupby('Stage Name')['Failure Percentage'].mean()
        for stage, failure in high_failure_stages.items():
            if failure > 0.2:  # Threshold: >20%
                bottlenecks.append({
                    'type': 'High Failure Rate',
                    'stage': stage,
                    'value': f"{failure*100:.2f}%",
                    'severity': 'High' if failure > 0.3 else 'Medium'
                })
        
        # Multiple attempts
        high_attempts = self.df[self.df['Attempt Count'] >= 3]
        if len(high_attempts) > 0:
            bottlenecks.append({
                'type': 'Multiple Attempts',
                'stage': 'All Stages',
                'value': f"{len(high_attempts)} customers ({len(high_attempts)/len(self.df)*100:.2f}%)",
                'severity': 'High'
            })
        
        return pd.DataFrame(bottlenecks)
    
    def generate_recommendations(self):
        """Generate actionable recommendations"""
        stats = self.get_summary_stats()
        stage_analysis = self.analyze_stages()
        error_analysis = self.analyze_errors()
        
        recommendations = []
        
        # 1. Document Scan Issues
        if 'Document Scan' in stage_analysis.index:
            scan_failure = stage_analysis.loc['Document Scan', 'Avg_Failure_%']
            if scan_failure > 20:
                recommendations.append({
                    'priority': 'HIGH',
                    'area': 'Document Scan',
                    'issue': f'High failure rate: {scan_failure}%',
                    'recommendation': 'Implement AI-powered document quality checker, add real-time guidance for proper scanning'
                })
        
        # 2. Response Time Issues
        if stats['avg_time_taken'] > 25:
            recommendations.append({
                'priority': 'HIGH',
                'area': 'System Performance',
                'issue': f'Average time: {stats["avg_time_taken"]:.2f}s (exceeds 20s threshold)',
                'recommendation': 'Optimize server response time, implement caching, use CDN for document uploads'
            })
        
        # 3. Duplicate KYC
        duplicate_count = len(self.df[self.df['Error'].str.contains('already exists', na=False)])
        if duplicate_count > 0:
            recommendations.append({
                'priority': 'MEDIUM',
                'area': 'Duplicate Detection',
                'issue': f'{duplicate_count} customers faced duplicate KYC errors',
                'recommendation': 'Add pre-check before upload, show clear message if KYC exists, provide update option'
            })
        
        # 4. Attempt Limits
        if stats['max_attempts_exceeded'] > 0:
            recommendations.append({
                'priority': 'MEDIUM',
                'area': 'User Experience',
                'issue': f'{stats["max_attempts_exceeded"]} customers exceeded attempt limits',
                'recommendation': 'Increase attempts to 5, provide help desk contact after 3 failed attempts'
            })
        
        # 5. Success Rate
        if stats['success_rate'] < 50:
            recommendations.append({
                'priority': 'CRITICAL',
                'area': 'Overall Success Rate',
                'issue': f'Only {stats["success_rate"]:.2f}% success rate',
                'recommendation': 'Implement progressive disclosure, add contextual help, provide video tutorials'
            })
        
        return pd.DataFrame(recommendations)
    
    def visualize_stage_funnel(self, save_path='static/stage_funnel.html'):
        """Create interactive funnel visualization"""
        stage_order = ['Select Document Type', 'Document Scan', 'Upload Document', 
                       'KYC Check', 'KYC Approved']
        
        stage_counts = self.df['Stage Name'].value_counts()
        ordered_counts = [stage_counts.get(stage, 0) for stage in stage_order]
        
        fig = go.Figure(go.Funnel(
            y=stage_order,
            x=ordered_counts,
            textinfo="value+percent initial",
            marker={"color": ["#3498db", "#e74c3c", "#f39c12", "#9b59b6", "#2ecc71"]}
        ))
        
        fig.update_layout(
            title="KYC Process Funnel - Drop-off Analysis",
            height=500
        )
        
        fig.write_html(save_path)
        return fig
    
    def visualize_error_distribution(self, save_path='static/error_distribution.html'):
        """Create error distribution visualization"""
        error_counts = self.df['Error'].value_counts()
        
        fig = px.bar(
            x=error_counts.values,
            y=error_counts.index,
            orientation='h',
            title='Error Distribution in KYC Process',
            labels={'x': 'Number of Occurrences', 'y': 'Error Type'},
            color=error_counts.values,
            color_continuous_scale='Reds'
        )
        
        fig.update_layout(height=600, showlegend=False)
        fig.write_html(save_path)
        return fig
    
    def visualize_time_vs_failure(self, save_path='static/time_failure_correlation.html'):
        """Create time vs failure correlation plot"""
        fig = px.scatter(
            self.df,
            x='Time Taken (in seconds)',
            y='Failure Percentage',
            color='Stage Name',
            size='Attempt Count',
            hover_data=['Error'],
            title='Time Taken vs Failure Percentage by Stage',
            labels={'Time Taken (in seconds)': 'Time (seconds)', 
                    'Failure Percentage': 'Failure Rate'}
        )
        
        fig.add_hline(y=0.20, line_dash="dash", line_color="red", 
                     annotation_text="20% Failure Threshold")
        fig.add_vline(x=20, line_dash="dash", line_color="orange", 
                     annotation_text="20s Time Threshold")
        
        fig.update_layout(height=600)
        fig.write_html(save_path)
        return fig
    
    def generate_report(self, output_dir='static'):
        """Generate comprehensive analysis report"""
        print("\n" + "="*80)
        print("KYC DROP-OFF ANALYSIS REPORT")
        print("="*80)
        
        # Summary Statistics
        stats = self.get_summary_stats()
        print("\n📊 SUMMARY STATISTICS")
        print("-" * 80)
        print(f"Total Customers: {stats['total_customers']}")
        print(f"Successful KYC: {stats['successful_kyc']} ({stats['success_rate']:.2f}%)")
        print(f"Failed KYC: {stats['failed_kyc']} ({stats['failure_rate']:.2f}%)")
        print(f"Average Failure Rate: {stats['avg_failure_rate']*100:.2f}%")
        print(f"Average Time Taken: {stats['avg_time_taken']:.2f} seconds")
        print(f"Maximum Time Taken: {stats['max_time_taken']} seconds")
        print(f"Average Attempts: {stats['avg_attempts']:.2f}")
        print(f"Max Attempts Exceeded: {stats['max_attempts_exceeded']} customers")
        
        # Stage Analysis
        print("\n📈 STAGE-WISE ANALYSIS")
        print("-" * 80)
        stage_analysis = self.analyze_stages()
        print(stage_analysis)
        
        # Error Analysis
        print("\n⚠️  ERROR ANALYSIS")
        print("-" * 80)
        error_analysis = self.analyze_errors()
        print(error_analysis.head(10))
        
        # Bottlenecks
        print("\n🚨 IDENTIFIED BOTTLENECKS")
        print("-" * 80)
        bottlenecks = self.identify_bottlenecks()
        for _, row in bottlenecks.iterrows():
            print(f"[{row['severity']}] {row['type']} at {row['stage']}: {row['value']}")
        
        # Recommendations
        print("\n💡 RECOMMENDATIONS")
        print("-" * 80)
        recommendations = self.generate_recommendations()
        for _, rec in recommendations.iterrows():
            print(f"\n[{rec['priority']}] {rec['area']}")
            print(f"  Issue: {rec['issue']}")
            print(f"  → {rec['recommendation']}")
        
        print("\n" + "="*80)
        
        # Generate visualizations
        print("\n📊 Generating visualizations...")
        self.visualize_stage_funnel(f'{output_dir}/stage_funnel.html')
        self.visualize_error_distribution(f'{output_dir}/error_distribution.html')
        self.visualize_time_vs_failure(f'{output_dir}/time_failure_correlation.html')
        print("✓ Visualizations saved in 'static' directory")
        
        # Save reports
        stats_df = pd.DataFrame([stats])
        stats_df.to_csv(f'{output_dir}/summary_stats.csv', index=False)
        stage_analysis.to_csv(f'{output_dir}/stage_analysis.csv')
        error_analysis.to_csv(f'{output_dir}/error_analysis.csv')
        bottlenecks.to_csv(f'{output_dir}/bottlenecks.csv', index=False)
        recommendations.to_csv(f'{output_dir}/recommendations.csv', index=False)
        print("✓ Reports saved as CSV files")
        
        return {
            'stats': stats,
            'stage_analysis': stage_analysis,
            'error_analysis': error_analysis,
            'bottlenecks': bottlenecks,
            'recommendations': recommendations
        }


if __name__ == '__main__':
    # Run analysis
    analyzer = KYCAnalyzer('Digital KYC_Reduce Drop-Off_Lift Conversion.xlsx')
    results = analyzer.generate_report()
