import pandas as pd
from dash import Dash, dcc, html, Input, Output
import plotly.express as px

DATA_URL = "https://raw.githubusercontent.com/ommagdum/Applied-Data-Science-Capstone-IBM/main/Spacex.csv"
df = pd.read_csv(DATA_URL)
df.columns = [c.strip() for c in df.columns]
for c in df.select_dtypes(include="object").columns:
    df[c] = df[c].astype(str).str.strip()

app = Dash(__name__)
sites = sorted(df["Launch_Site"].dropna().unique())
app.layout = html.Div([
    html.H1("SpaceX Falcon 9 Launch Dashboard"),
    html.Label("Launch site"),
    dcc.Dropdown(options=[{"label":"All sites","value":"ALL"}] +
                 [{"label":s,"value":s} for s in sites],
                 value="ALL", id="site-filter", clearable=False),
    html.Label("Minimum payload mass (kg)"),
    dcc.Slider(0, int(df["PAYLOAD_MASS__KG_"].max()), 500, value=0,
               id="mass-filter", tooltip={"placement":"bottom","always_visible":True}),
    dcc.Graph(id="outcome-chart"),
    dcc.Graph(id="payload-chart")
], style={"maxWidth":"1100px","margin":"auto","padding":"24px"})

@app.callback(
    Output("outcome-chart","figure"),
    Output("payload-chart","figure"),
    Input("site-filter","value"),
    Input("mass-filter","value")
)
def update(site, min_mass):
    d = df[df["PAYLOAD_MASS__KG_"] >= min_mass]
    if site != "ALL":
        d = d[d["Launch_Site"] == site]
    f1 = px.histogram(d, x="Landing_Outcome", color="Landing_Outcome",
                      title="Landing outcomes", text_auto=True)
    f1.update_layout(showlegend=False, xaxis_tickangle=-35)
    f2 = px.scatter(d, x="PAYLOAD_MASS__KG_", y="Orbit", color="Launch_Site",
                    hover_data=["Date","Booster_Version","Customer"],
                    title="Payload mass by orbit")
    return f1, f2

if __name__ == "__main__":
    app.run(debug=True)
