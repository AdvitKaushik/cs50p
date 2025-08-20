import sys
import time
from datetime import datetime
from typing import Tuple

import requests as rq
import streamlit as st
import pydeck as pdk
from PIL import Image, ImageDraw
import base64
from io import BytesIO

# ----- Settings -----
AUTO_ANIMATE = True
REFRESH_SEC = 5
FPS = 30
FOLLOW = True
ZOOM = 2.5
ZOOM_LAND = 5
USE_EMOJI = True
ISS_URL = "http://api.open-notify.org/iss-now.json"

# Smooth zoom
def ease_in_out(t: float) -> float:
    return 3*t*t - 2*t*t*t

# Get ISS position
def fetch_iss(url: str = ISS_URL, timeout: int = 10) -> Tuple[float, float, int]:
    resp = rq.get(url, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    lon = float(data["iss_position"]["longitude"])
    lat = float(data["iss_position"]["latitude"])
    ts = int(data["timestamp"])
    return lat, lon, ts

# Find location name from coordinates
def rough_location(lat: float, lon: float, timeout: int = 10) -> Tuple[str, bool]:
    try:
        url = "https://api.bigdatacloud.net/data/reverse-geocode-client"
        r = rq.get(url, params={"latitude": lat, "longitude": lon, "localityLanguage": "en"}, timeout=timeout)
        r.raise_for_status()
        j = r.json()

        country = j.get("countryName")
        region = j.get("principalSubdivision") or j.get("locality") or j.get("city")
        continent = j.get("continent")

        ocean = None
        li = j.get("localityInfo", {})
        for bucket in ("informative", "administrative"):
            for item in li.get(bucket, []) or []:
                if "ocean" in (item.get("name") or "").lower():
                    ocean = item.get("name")
                    break
            if ocean:
                break

        if region and country:
            return f"Above {region}, {country}", True
        if country:
            return f"Over {country}", True
        if ocean:
            return f"Over the {ocean}", False
        if continent:
            return f"Over {continent}", False
        return f"Near {lat:.2f}, {lon:.2f}", False
    except Exception:
        return f"Near {lat:.2f}, {lon:.2f}", False

# Make satellite icon
def make_satellite_icon_data_url(size: int = 32) -> Tuple[str, int, int]:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([size*0.38, size*0.38, size*0.62, size*0.62], fill=(90, 90, 90, 255))
    d.rectangle([size*0.15, size*0.42, size*0.35, size*0.58], fill=(30, 144, 255, 255))
    d.rectangle([size*0.65, size*0.42, size*0.85, size*0.58], fill=(30, 144, 255, 255))
    d.rectangle([size*0.35, size*0.47, size*0.38, size*0.53], fill=(170,170,170,255))
    d.rectangle([size*0.62, size*0.47, size*0.65, size*0.53], fill=(170,170,170,255))
    buf = BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{b64}", size, size

# Show map with ISS marker
def render_map(lat: float, lon: float, zoom_level: float, icon_url: str, icon_w: int, icon_h: int) -> pdk.Deck:
    records = [{"lat": lat, "lon": lon, "emoji": "🛰️",
                "icon": {"url": icon_url, "width": icon_w, "height": icon_h,
                          "anchorY": icon_h//2, "anchorX": icon_w//2}}]

    layers = []
    if USE_EMOJI:
        layers.append(
            pdk.Layer(
                "TextLayer",
                data=records,
                get_position='[lon, lat]',
                get_text='"{emoji}"',
                get_size=32,
                get_color=[0, 0, 0],
                get_alignment_baseline="'bottom'",
                billboard=True,
                update_triggers={"get_position": [lat, lon], "data": [lat, lon]},
            )
        )

    layers.append(
        pdk.Layer(
            "IconLayer",
            data=records,
            get_icon="icon",
            get_size=4,
            size_scale=10,
            get_position='[lon, lat]',
            pickable=False,
            update_triggers={"get_position": [lat, lon], "data": [lat, lon]},
        )
    )

    if FOLLOW:
        view = pdk.ViewState(latitude=lat, longitude=lon, zoom=zoom_level)
    else:
        view = st.session_state.get("view", pdk.ViewState(latitude=lat, longitude=lon, zoom=zoom_level))

    deck = pdk.Deck(layers=layers, initial_view_state=view, map_style="dark")
    st.session_state["view"] = deck.initial_view_state
    return deck

# Main function to run app
def main() -> None:
    st.set_page_config(page_title="ISS Tracker", page_icon="🛰️", layout="wide")
    st.title("ISS Current Location 🛰️")

    icon_url, icon_w, icon_h = make_satellite_icon_data_url(32)

    ts_box = st.empty()
    loc_box = st.empty()
    map_box = st.empty()

    if "pos" not in st.session_state:
        try:
            lat0, lon0, ts0 = fetch_iss()
        except rq.RequestException as e:
            st.error(f"Could not fetch ISS data: {e}")
            sys.exit(1)
        st.session_state["pos"] = (lat0, lon0, ts0)

    if "zoom" not in st.session_state:
        st.session_state["zoom"] = ZOOM
    if "target_zoom" not in st.session_state:
        st.session_state["target_zoom"] = ZOOM

    def animate_loop():
        while True:
            try:
                new_lat, new_lon, new_ts = fetch_iss()
            except rq.RequestException as e:
                st.warning(f"Fetch failed: {e}")
                time.sleep(REFRESH_SEC)
                continue

            old_lat, old_lon, _ = st.session_state["pos"]
            old_zoom = st.session_state.get("zoom", ZOOM)

            loc_text, is_land = rough_location(new_lat, new_lon)
            loc_box.info(f"{loc_text}")
            target_zoom = ZOOM_LAND if is_land else ZOOM
            st.session_state["target_zoom"] = target_zoom

            frames = max(1, int(REFRESH_SEC * FPS))
            for i in range(1, frames + 1):
                t = i / frames
                e = ease_in_out(t)
                cur_lat = old_lat + (new_lat - old_lat) * t
                cur_lon = old_lon + (new_lon - old_lon) * t
                cur_zoom = old_zoom + (target_zoom - old_zoom) * e

                ts_box.success(f"🛰️ Last Updated: {datetime.fromtimestamp(new_ts)}")
                deck = render_map(cur_lat, cur_lon, cur_zoom, icon_url, icon_w, icon_h)
                map_box.pydeck_chart(deck)
                time.sleep(1 / FPS)

            st.session_state["zoom"] = target_zoom
            st.session_state["pos"] = (new_lat, new_lon, new_ts)

            if not AUTO_ANIMATE:
                break

    if AUTO_ANIMATE:
        animate_loop()
    else:
        lat, lon, ts = st.session_state["pos"]
        label, _is_land = rough_location(lat, lon)
        ts_box.success(f"🛰️ Last Updated: {datetime.fromtimestamp(ts)}")
        map_box.pydeck_chart(render_map(lat, lon, st.session_state.get("zoom", ZOOM), icon_url, icon_w, icon_h))

if __name__ == "__main__":
    main()
