"""Visualization generation using Plotly"""

import webbrowser
from datetime import datetime
from pathlib import Path

import plotly.graph_objects as go
from plotly.subplots import make_subplots


class ReportGenerator:
    """Generate interactive HTML reports with Plotly charts"""

    def __init__(self, output_dir="output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_report(self, strain_data, hr_data, energy_data, summary_stats):
        """
        Generate complete HTML report with all visualizations

        Args:
            strain_data: Strain trends data from analyzer
            hr_data: Heart rate patterns data from analyzer
            energy_data: Energy expenditure data from analyzer
            summary_stats: Summary statistics from analyzer

        Returns:
            Path to generated HTML file
        """
        # Create figure with subplots
        fig = make_subplots(
            rows=4, cols=2,
            subplot_titles=(
                'Daily Strain',
                'Weekly Average Strain',
                'Heart Rate Patterns',
                'Energy Expenditure (kJ)',
                'Summary Statistics',
                ''
            ),
            specs=[
                [{"type": "scatter"}, {"type": "bar"}],
                [{"type": "scatter"}, {"type": "scatter"}],
                [{"type": "table", "colspan": 2}, None],
                [{"type": "xy"}, None]
            ],
            row_heights=[0.25, 0.25, 0.25, 0.25],
            vertical_spacing=0.12,
            horizontal_spacing=0.1
        )

        # 1. Daily Strain (Line chart)
        if strain_data['dates']:
            fig.add_trace(
                go.Scatter(
                    x=strain_data['dates'],
                    y=strain_data['strains'],
                    mode='lines+markers',
                    name='Daily Strain',
                    line=dict(color='#6C5CE7', width=2),
                    marker=dict(size=4)
                ),
                row=1, col=1
            )

        # 2. Weekly Average Strain (Bar chart)
        if strain_data['weekly_dates']:
            fig.add_trace(
                go.Bar(
                    x=strain_data['weekly_dates'],
                    y=strain_data['weekly_avg_strains'],
                    name='Weekly Avg Strain',
                    marker=dict(color='#00B894')
                ),
                row=1, col=2
            )

        # 3. Heart Rate Patterns
        if hr_data['dates']:
            fig.add_trace(
                go.Scatter(
                    x=hr_data['dates'],
                    y=hr_data['avg_hr'],
                    mode='lines',
                    name='Avg HR',
                    line=dict(color='#74B9FF', width=2)
                ),
                row=2, col=1
            )
            fig.add_trace(
                go.Scatter(
                    x=hr_data['dates'],
                    y=hr_data['max_hr'],
                    mode='lines',
                    name='Max HR',
                    line=dict(color='#FF7675', width=2, dash='dash')
                ),
                row=2, col=1
            )

        # 4. Energy Expenditure
        if energy_data['dates']:
            fig.add_trace(
                go.Scatter(
                    x=energy_data['dates'],
                    y=energy_data['kilojoules'],
                    mode='lines+markers',
                    name='Daily kJ',
                    line=dict(color='#FD79A8', width=2),
                    marker=dict(size=4),
                    fill='tozeroy',
                    fillcolor='rgba(253, 121, 168, 0.2)'
                ),
                row=2, col=2
            )

        # 5. Summary Statistics Table
        fig.add_trace(
            go.Table(
                header=dict(
                    values=['<b>Metric</b>', '<b>Value</b>'],
                    fill_color='#6C5CE7',
                    font=dict(color='white', size=14),
                    align='left'
                ),
                cells=dict(
                    values=[
                        [
                            'Total Cycles (Days)',
                            'Total Energy (kJ)',
                            'Average Strain',
                            'Average Heart Rate',
                            'Date Range'
                        ],
                        [
                            summary_stats['total_cycles'],
                            f"{summary_stats['total_kilojoules']:,.0f}",
                            summary_stats['avg_strain'],
                            f"{summary_stats['avg_hr']} bpm",
                            summary_stats['date_range']
                        ]
                    ],
                    fill_color='#F8F9FA',
                    font=dict(size=12),
                    align='left',
                    height=30
                )
            ),
            row=3, col=1
        )

        # Update layout
        fig.update_layout(
            title={
                'text': '<b>Whoop Daily Strain & Activity Analysis</b>',
                'x': 0.5,
                'xanchor': 'center',
                'font': {'size': 24, 'color': '#2C3E50'}
            },
            showlegend=True,
            height=1400,
            template='plotly_white',
            hovermode='x unified'
        )

        # Update axes labels
        fig.update_xaxes(title_text="Date", row=1, col=1)
        fig.update_yaxes(title_text="Strain", row=1, col=1)

        fig.update_xaxes(title_text="Week Starting", row=1, col=2)
        fig.update_yaxes(title_text="Avg Strain", row=1, col=2)

        fig.update_xaxes(title_text="Date", row=2, col=1)
        fig.update_yaxes(title_text="Heart Rate (bpm)", row=2, col=1)

        fig.update_xaxes(title_text="Date", row=2, col=2)
        fig.update_yaxes(title_text="Kilojoules", row=2, col=2)

        # Generate filename with timestamp
        timestamp = datetime.now().strftime('%Y-%m-%d')
        filename = f"whoop_analysis_{timestamp}.html"
        filepath = self.output_dir / filename

        # Save to HTML
        fig.write_html(
            str(filepath),
            config={
                'displayModeBar': True,
                'displaylogo': False,
                'modeBarButtonsToRemove': ['lasso2d', 'select2d']
            }
        )

        return filepath

    def open_report(self, filepath):
        """Open the report in the default web browser"""
        try:
            webbrowser.open(f'file://{filepath.absolute()}')
            print(f"Opening report in browser...")
        except Exception as e:
            print(f"Could not open browser automatically: {e}")
            print(f"Please open manually: {filepath.absolute()}")


def generate_and_open_report(strain_data, hr_data, energy_data, summary_stats, output_dir="output"):
    """
    Convenience function to generate and open report

    Args:
        strain_data: Strain trends data
        hr_data: Heart rate patterns data
        energy_data: Energy expenditure data
        summary_stats: Summary statistics
        output_dir: Output directory path

    Returns:
        Path to generated report
    """
    generator = ReportGenerator(output_dir)
    filepath = generator.generate_report(strain_data, hr_data, energy_data, summary_stats)
    print(f"Report generated: {filepath}")

    generator.open_report(filepath)
    return filepath
