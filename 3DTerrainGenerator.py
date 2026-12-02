import streamlit as st
import numpy as np
import plotly.graph_objects as go
from scipy.ndimage import gaussian_filter
import secrets
import io


THEMES = {
    "Earth": (
        ["#e2ce99", "#85ad57", "#356b3e",
         "#78806a", "#a69a89", "#f6f7fa"],
        ["#65c4cd", "#257cb5", "#123c70"]
    ),
    "Mars": (
        ["#d8a27a", "#c77b51", "#a84d32",
         "#793b32", "#ac7562", "#ecd0b6"],
        ["#8eb9cc", "#527b9e", "#263d60"]
    ),
    "Arctic": (
        ["#b3c8c8", "#a9bcb7", "#718e9d",
         "#a4c5db", "#e0edf5", "#ffffff"],
        ["#9ddce4", "#4891ba", "#194c76"]
    ),
    "Fantasy": (
        ["#f5c6b0", "#81cfab", "#5866ae",
         "#8254a3", "#c994de", "#fff0fa"],
        ["#99f5e7", "#3c9fd5", "#342b82"]
    ),
    "Minecraft-inspired": (
        ["#dfd4a0", "#85b447", "#46752a",
         "#77736a", "#aaa6a0", "#f5f5f5"],
        ["#5d9ce8", "#3266cb", "#1c3989"]
    )
}


def normalize(a):
    span = a.max() - a.min()

    if span > 0:
        return (a - a.min()) / span

    return np.zeros_like(a)


def generate_terrain(seed, size, max_height,
                     roughness, terrain_type):

    rng = np.random.default_rng(seed)
    z = np.zeros((size, size))

    for i, fraction in enumerate(
            [0.17, 0.08, 0.035, 0.012]):

        noise = rng.standard_normal((size, size))

        noise = gaussian_filter(
            noise,
            sigma=max(0.7, size * fraction),
            mode="reflect"
        )

        noise = (
            (noise - noise.mean())
            / max(noise.std(), 1e-12)
        )

        z += noise * roughness ** i

    z = normalize(z)

    axis = np.linspace(-1, 1, size)
    x, y = np.meshgrid(axis, axis)

    if terrain_type == "Island":
        edge = np.clip(
            1 - np.hypot(x, y), 0, 1
        )

        z = (0.35 + 0.65 * z) * edge ** 0.8

    elif terrain_type == "Mountain range":
        z = (1 - np.abs(2 * z - 1)) ** 1.5

    elif terrain_type == "Plains":
        z = z ** 2.5

    elif terrain_type == "Canyon":
        channel = np.exp(
            -((x - 0.3 * np.sin(4 * y)) / 0.18) ** 2
        )

        z = 0.55 + 0.45 * z - 0.85 * channel

    return normalize(z) * max_height


def elevation_colors(theme, sea_fraction, show_water):

    land, water = THEMES[theme]

    if not show_water or sea_fraction <= 0:
        return [
            [i / (len(land) - 1), color]
            for i, color in enumerate(land)
        ]

    f = sea_fraction

    scale = [
        [0, water[-1]],
        [f * 0.55, water[1]],
        [f, water[0]]
    ]

    scale += [
        [
            f + (1 - f) *
            (0.001 + 0.999 * i / (len(land) - 1)),
            color
        ]
        for i, color in enumerate(land)
    ]

    return scale


def make_figure(z, max_height, sea,
                show_water, theme, view):

    axis = np.linspace(0, 10000, z.shape[0])

    colors = elevation_colors(
        theme,
        sea / max_height,
        show_water
    )

    display_z = z

    if theme == "Minecraft-inspired":
        step = max_height / 20
        display_z = np.round(z / step) * step

    fig = go.Figure()

    if view == "3D terrain":

        fig.add_trace(go.Surface(
            x=axis,
            y=axis,
            z=display_z,
            surfacecolor=display_z,
            colorscale=colors,
            cmin=0,
            cmax=max_height,

            colorbar=dict(
                title="Elevation (m)"
            ),

            lighting=dict(
                ambient=0.55,
                diffuse=0.85,
                specular=0.12,
                roughness=0.8
            ),

            lightposition=dict(
                x=10000,
                y=-5000,
                z=20000
            ),

            hovertemplate=(
                "X: %{x:.0f} m<br>"
                "Y: %{y:.0f} m<br>"
                "Elevation: %{z:.1f} m"
                "<extra></extra>"
            ),

            name="Terrain"
        ))

        if show_water and sea > 0:

            water = THEMES[theme][1]

            water_z = np.where(
                display_z < sea,
                sea,
                np.nan
            )

            depth = np.maximum(
                sea - display_z, 0
            )

            fig.add_trace(go.Surface(
                x=axis,
                y=axis,
                z=water_z,
                surfacecolor=depth,

                colorscale=[
                    [0, water[0]],
                    [0.5, water[1]],
                    [1, water[2]]
                ],

                cmin=0,
                cmax=sea,
                showscale=False,
                customdata=depth,

                lighting=dict(
                    ambient=0.85,
                    diffuse=0.4,
                    specular=0.35
                ),

                hovertemplate=(
                    "Water level: %{z:.1f} m<br>"
                    "Depth: %{customdata:.1f} m"
                    "<extra></extra>"
                ),

                name="Water"
            ))

        fig.update_layout(
            scene=dict(
                xaxis_title="X (m)",
                yaxis_title="Y (m)",

                zaxis=dict(
                    title="Elevation (m)",
                    range=[0, max_height * 1.05]
                ),

                aspectmode="manual",

                aspectratio=dict(
                    x=1,
                    y=1,
                    z=0.45
                ),

                camera=dict(
                    eye=dict(
                        x=1.5,
                        y=1.5,
                        z=1.1
                    )
                )
            )
        )

    else:

        fig.add_trace(go.Heatmap(
            x=axis,
            y=axis,
            z=display_z,
            colorscale=colors,
            zmin=0,
            zmax=max_height,

            colorbar=dict(
                title="Elevation (m)"
            ),

            hovertemplate=(
                "X: %{x:.0f} m<br>"
                "Y: %{y:.0f} m<br>"
                "Elevation: %{z:.1f} m"
                "<extra></extra>"
            )
        ))

        fig.update_yaxes(
            scaleanchor="x",
            scaleratio=1,
            title="Y (m)"
        )

        fig.update_xaxes(title="X (m)")

    fig.update_layout(
        height=700,
        margin=dict(l=10, r=10, t=20, b=10),
        uirevision="terrain"
    )

    return fig, display_z


st.set_page_config(
    page_title="3D Terrain Generator",
    layout="wide"
)

st.title("3D Terrain Generator")

st.caption(
    "Generate, explore and export "
    "your own procedural landscapes."
)


if "seed" not in st.session_state:
    st.session_state.seed = 42


def random_seed():
    st.session_state.seed = secrets.randbelow(1000000)


with st.sidebar:

    st.header("Terrain Settings")

    st.button(
        "Randomize Seed",
        on_click=random_seed
    )

    seed = st.number_input(
        "Seed",
        min_value=0,
        max_value=999999,
        step=1,
        key="seed"
    )

    terrain_type = st.selectbox(
        "Terrain Type",
        [
            "Island",
            "Mountain range",
            "Plains",
            "Canyon",
            "Mixed"
        ]
    )

    theme = st.selectbox(
        "Color Theme",
        list(THEMES)
    )

    size = st.slider(
        "Resolution",
        60, 220, 120, step=10
    )

    max_height = st.slider(
        "Maximum Elevation (m)",
        100, 4000, 2000, step=100
    )

    roughness = st.slider(
        "Roughness",
        0.0, 1.0, 0.45, step=0.05
    )

    show_water = st.checkbox(
        "Show Water",
        value=True
    )

    sea_pct = st.slider(
        "Water Level (%)",
        0, 85, 25,
        disabled=not show_water
    )

    st.caption("Map Size: 10 km × 10 km")


sea = max_height * sea_pct / 100

z = generate_terrain(
    seed,
    size,
    max_height,
    roughness,
    terrain_type
)

view = st.radio(
    "Map View",
    ["3D terrain", "2D heightmap"],
    horizontal=True
)

fig, displayed = make_figure(
    z,
    max_height,
    sea,
    show_water,
    theme,
    view
)


if show_water:
    land = displayed >= sea
else:
    land = np.ones_like(displayed, dtype=bool)


a, b, c, d = st.columns(4)

a.metric(
    "Highest Point",
    f"{displayed.max():,.0f} m"
)

b.metric(
    "Mean Elevation",
    f"{displayed.mean():,.0f} m"
)

c.metric(
    "Land Coverage",
    f"{land.mean() * 100:.1f}%"
)

d.metric(
    "Water Level",
    f"{sea:,.0f} m" if show_water else "Off"
)


st.plotly_chart(
    fig,
    use_container_width=True
)

st.caption(
    "Drag to rotate. Scroll to zoom. "
    "Vertical scale is exaggerated."
)


csv = io.StringIO()

np.savetxt(
    csv,
    displayed,
    delimiter=",",
    fmt="%.3f"
)

st.download_button(
    "Download Heightmap (CSV)",
    csv.getvalue(),
    file_name=f"terrain_{seed}.csv",
    mime="text/csv"
)