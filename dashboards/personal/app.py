"""Personal dashboard starter: replace the placeholder before submission."""

from pathlib import Path
import pandas as pd
import dash
from dash import Dash, dcc, html, Input, Output, State
import plotly.express as px
import plotly.graph_objects as go




def build_dashboard(data):
    df = data.copy()

    # Prepare the data
    month_order = [
        'January', 'February', 'March', 'April',
        'May', 'June', 'July', 'August',
        'September', 'October', 'November', 'December'
    ]

    df['dteday'] = pd.to_datetime(df['dteday'])
    df['month_name'] = df['dteday'].dt.month_name()

    df['day_type'] = df['workingday'].map({
        0: 'Non-Working Day',
        1: 'Working Day'
    })

    app = Dash(__name__)

    # Shared chart styling
    def style_figure(fig, height):
        fig.update_layout(
            height=height,
            paper_bgcolor='white',
            plot_bgcolor='#f1f5f9',
            margin=dict(l=50, r=30, t=60, b=50),
            font=dict(color='#263445')
        )
        return fig

    def empty_figure(title, height):
        fig = go.Figure()
        fig.update_layout(
            title=title,
            height=height,
            paper_bgcolor='white',
            plot_bgcolor='#f1f5f9',
            annotations=[dict(
                text='No data available for this selection',
                x=0.5, y=0.5,
                xref='paper', yref='paper',
                showarrow=False
            )]
        )
        return fig

    app.layout = html.Div([
        html.Div([
            html.H1(
                'Bike Sharing Dashboard',
                style={'color': '#243b53', 'marginBottom': '5px'}
            ),
            html.P(
                'Exploring how weather, temperature, and day type affect daily bike rentals.',
                style={'color': '#52606d'}
            )
        ]),

        html.Div([
            html.H3('Dashboard Controls'),

            html.Label('Day Type'),
            dcc.Dropdown(
                id='day-filter',
                options=[
                    {'label': 'All Days', 'value': 'all'},
                    {'label': 'Working Day', 'value': 'Working Day'},
                    {'label': 'Non-Working Day', 'value': 'Non-Working Day'}
                ],
                value='all',
                clearable=False
            ),

            html.Br(),
            html.Label('Month Range'),
            dcc.RangeSlider(
                id='month-filter',
                min=1,
                max=12,
                step=1,
                value=[1, 12],
                marks={
                    1: 'Jan', 2: 'Feb', 3: 'Mar',
                    4: 'Apr', 5: 'May', 6: 'Jun',
                    7: 'Jul', 8: 'Aug', 9: 'Sep',
                    10: 'Oct', 11: 'Nov', 12: 'Dec'
                }
            ),

            html.Br(),
            html.Label('Temperature Range'),
            dcc.RangeSlider(
                id='temp-filter',
                min=0,
                max=1,
                step=0.01,
                value=[0, 1],
                marks={
                    0: '0.0', 0.25: '0.25',
                    0.5: '0.5', 0.75: '0.75', 1: '1.0'
                }
            ),

            html.Br(),
            html.Button(
                'Reset Filters',
                id='reset-button',
                n_clicks=0,
                style={
                    'backgroundColor': '#243b53',
                    'color': 'white',
                    'padding': '10px 18px',
                    'border': 'none',
                    'borderRadius': '5px',
                    'cursor': 'pointer'
                }
            )
        ], style={
            'backgroundColor': '#f1f5f9',
            'padding': '20px',
            'borderRadius': '8px',
            'marginBottom': '25px'
        }),

        html.Div([
            html.H3('Daily Rental Distribution'),
            html.P(id='hist-count'),
            dcc.Graph(id='histogram')
        ]),

        html.Div([
            html.H3('Rentals by Day Type'),
            html.P(id='box-count'),
            dcc.Graph(id='boxplot')
        ]),

        html.Div([
            html.H3('Temperature and Rental Demand'),
            html.P(id='scatter-count'),
            dcc.Graph(id='scatter')
        ]),

        html.Div([
            html.H3('Seasonal Rental Trends'),
            html.P(id='line-count'),
            dcc.Graph(id='monthly-line')
        ]),

        html.Hr(),

        html.P(
            'Source: UCI Bike Sharing Dataset, 2011–2012. '
            'Each record represents one day of bike-sharing activity in Washington, DC.'
        ),
        html.P(
            'Limitations: Temperature is normalized, the data contains daily totals '
            'rather than hourly or individual rider information, and monthly averages '
            'combine both years. Relationships do not prove causation.'
        ),
        html.P(
            'Conclusion: Rental demand generally increases during warmer months. '
            'Working and non-working days have fairly similar rental patterns.'
        )

    ], style={
        'maxWidth': '1000px',
        'margin': 'auto',
        'padding': '25px',
        'fontFamily': 'Arial, sans-serif'
    })

    # Reset all controls
    @app.callback(
        Output('day-filter', 'value'),
        Output('month-filter', 'value'),
        Output('temp-filter', 'value'),
        Input('reset-button', 'n_clicks')
    )
    def reset_filters(n_clicks):
        return 'all', [1, 12], [0, 1]

    # Update all four charts when filters change
    @app.callback(
        Output('histogram', 'figure'),
        Output('boxplot', 'figure'),
        Output('scatter', 'figure'),
        Output('monthly-line', 'figure'),
        Output('hist-count', 'children'),
        Output('box-count', 'children'),
        Output('scatter-count', 'children'),
        Output('line-count', 'children'),
        Input('day-filter', 'value'),
        Input('month-filter', 'value'),
        Input('temp-filter', 'value')
    )
    def update_dashboard(day_type, month_range, temp_range):

        # Filter by selected months
        month_df = df[
            (df['mnth'] >= month_range[0]) &
            (df['mnth'] <= month_range[1])
        ].copy()

        # Filter by selected day type
        if day_type != 'all':
            filtered_df = month_df[
                month_df['day_type'] == day_type
            ].copy()
        else:
            filtered_df = month_df.copy()

        # Temperature filter for histogram and scatter
        temp_df = filtered_df[
            (filtered_df['temp'] >= temp_range[0]) &
            (filtered_df['temp'] <= temp_range[1])
        ].copy()

        # Chart 1: Daily rental distribution
        if len(temp_df) > 0:
            hist_fig = px.histogram(
                temp_df,
                x='cnt',
                nbins=20,
                title='Distribution of Daily Bike Rentals',
                labels={
                    'cnt': 'Number of Bike Rentals per Day',
                    'count': 'Number of Days'
                },
                color_discrete_sequence=['steelblue']
            )
            hist_fig = style_figure(hist_fig, 400)
        else:
            hist_fig = empty_figure(
                'Distribution of Daily Bike Rentals', 400
            )

        # Chart 2: Compare both day types
        if len(month_df) > 0:
            box_fig = px.box(
                month_df,
                x='day_type',
                y='cnt',
                color='day_type',
                category_orders={
                    'day_type': [
                        'Non-Working Day',
                        'Working Day'
                    ]
                },
                color_discrete_map={
                    'Non-Working Day': 'orange',
                    'Working Day': 'steelblue'
                },
                title='Daily Rentals: Working vs Non-Working Days',
                labels={
                    'day_type': 'Day Type',
                    'cnt': 'Number of Bike Rentals'
                }
            )
            box_fig = style_figure(box_fig, 400)
        else:
            box_fig = empty_figure(
                'Daily Rentals: Working vs Non-Working Days', 400
            )

        # Chart 3: Temperature and rental demand
        if len(temp_df) > 0:
            scatter_fig = px.scatter(
                temp_df,
                x='temp',
                y='cnt',
                title='Temperature vs. Daily Bike Rentals',
                labels={
                    'temp': 'Normalized Temperature (0–1)',
                    'cnt': 'Number of Bike Rentals per Day'
                },
                color_discrete_sequence=['darkorange']
            )
            scatter_fig = style_figure(scatter_fig, 450)
        else:
            scatter_fig = empty_figure(
                'Temperature vs. Daily Bike Rentals', 450
            )

        # Chart 4: Monthly average rentals
        if len(filtered_df) > 0:
            monthly = (
                filtered_df.groupby('mnth')['cnt']
                .mean()
                .reindex(
                    range(month_range[0], month_range[1] + 1)
                )
            )

            month_labels = [
                month_order[int(month) - 1]
                for month in monthly.index
            ]

            line_fig = px.line(
                x=month_labels,
                y=monthly.values,
                markers=True,
                title='Average Daily Bike Rentals by Month',
                labels={
                    'x': 'Month',
                    'y': 'Average Number of Bike Rentals'
                }
            )
            line_fig.update_traces(line_color='green')
            line_fig = style_figure(line_fig, 400)
        else:
            line_fig = empty_figure(
                'Average Daily Bike Rentals by Month', 400
            )

        return (
            hist_fig,
            box_fig,
            scatter_fig,
            line_fig,
            f'Days included: {len(temp_df)}',
            f'Days included: {len(month_df)}',
            f'Days included: {len(temp_df)}',
            f'Days included: {len(filtered_df)}'
        )

    return app



# After copying your original dataset into data/, replace None below:
# data = pd.read_csv(Path(__file__).resolve().parent / 'data' / 'your_dataset.csv')
# Use the loader appropriate for your actual file format.
data = pd.read_csv(Path(__file__).resolve().parent / 'data' / 'day.csv')
app = build_dashboard(data)
server = app.server

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=8055, debug=False)
