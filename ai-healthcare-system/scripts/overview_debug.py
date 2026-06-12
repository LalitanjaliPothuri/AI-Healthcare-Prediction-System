from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import healthcare_ai.data as d
import plotly.express as px

beds = d.get_beds()
series = d.make_patient_flow_series()
print('beds:\n', beds)
print('series head:\n', series.head())

try:
    fig_beds = px.bar(beds, x='Bed Type', y=['Occupied', 'Available'], barmode='group', title='Bed Occupancy')
    fig_beds.write_html('debug_beds.html')
    print('Wrote debug_beds.html')
except Exception as e:
    print('bed fig error', e)

try:
    fig_flow = px.line(series, x='Date', y='Inflow', title='Patient Inflow')
    fig_flow.write_html('debug_flow.html')
    print('Wrote debug_flow.html')
except Exception as e:
    print('flow fig error', e)
