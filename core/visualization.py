import plotly.graph_objects as go

def layout_figure(ship_box, fairleads, bollards, lines, fenders, wind_vec=None, current_vec=None):
    x0, y0, x1, y1 = ship_box
    fig = go.Figure()
    fig.add_shape(type="line", x0=-200, y0=0, x1=200, y1=0, line=dict(width=4))  # pier (top)

    fig.add_shape(type="rect", x0=x0, y0=y0, x1=x1, y1=y1, line=dict(width=2))   # ship

    for p in fairleads:
        fig.add_trace(go.Scatter(x=[p["x"]], y=[p["y"]], mode="markers+text", text=[p["id"]],
                                 textposition="top center", name="Fairlead"))
    for p in bollards:
        fig.add_trace(go.Scatter(x=[p["x"]], y=[p["y"]], mode="markers+text", text=[p["id"]],
                                 textposition="bottom center", name="Bollard"))
    for p in fenders:
        fig.add_trace(go.Scatter(x=[p["x"]], y=[p["y"]], mode="markers+text", text=[p["id"]],
                                 textposition="middle right", name="Fender"))

    for ln in lines:
        fig.add_trace(go.Scatter(x=[ln["fairlead"][0], ln["bollard"][0]],
                                 y=[ln["fairlead"][1], ln["bollard"][1]],
                                 mode="lines", name=f"Line {ln['id']}"))

    def add_vec(origin, vec, label):
        x0, y0 = origin; x1, y1 = origin[0]+vec[0], origin[1]+vec[1]
        fig.add_annotation(x=x1, y=y1, ax=x0, ay=y0, text=label, showarrow=True, arrowside="end")

    if wind_vec is not None:   add_vec((x0-20, y1+20), wind_vec, "Wind")
    if current_vec is not None:add_vec((x1+20, y0-20), current_vec, "Current")

    fig.update_layout(width=900, height=520, xaxis=dict(scaleanchor="y", range=[-200,200]),
                      yaxis=dict(range=[-100,120]), margin=dict(l=10,r=10,t=10,b=10))
    return fig
