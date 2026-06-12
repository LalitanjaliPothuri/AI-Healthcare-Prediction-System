from pathlib import Path
import sys, traceback
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import healthcare_ai.data as d
import plotly.express as px

out_dir = Path(__file__).resolve().parents[1]

try:
    beds = d.get_beds()
    series = d.make_patient_flow_series()
    print('beds:\n', beds)
    print('series head:\n', series.head())
except Exception as e:
    print('Error fetching data:')
    traceback.print_exc()

try:
    fig_beds = px.bar(beds, x='Bed Type', y=['Occupied', 'Available'], barmode='group', title='Bed Occupancy')
    path = out_dir / 'debug_beds_verbose.html'
    fig_beds.write_html(str(path))
    print('Wrote', path)
except Exception as e:
    print('bed fig error:')
    traceback.print_exc()

try:
    fig_flow = px.line(series, x='Date', y='Inflow', title='Patient Inflow')
    path = out_dir / 'debug_flow_verbose.html'
    fig_flow.write_html(str(path))
    print('Wrote', path)
except Exception as e:
    print('flow fig error:')
    traceback.print_exc()

print('done')
