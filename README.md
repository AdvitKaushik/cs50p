# ISS Tracker

#### Video Demo: <https://youtu.be/0yj47ASmnL0>

#### Description:

The **ISS Tracker** is a Python-based project that allows users to follow the **International Space Station (ISS)** in real time. The ISS is one of the most remarkable human-made structures, orbiting Earth about sixteen times every day. Many people are curious about where the station is at any given moment, but existing trackers are often either too complex or not very user-friendly. This project provides a simple, engaging, and educational way to watch the ISS move smoothly across a world map, while also providing readable descriptions of its current location.

---

### Background and Motivation

The motivation for this project came from the idea of making space exploration more accessible to everyone. While the ISS is often discussed in classrooms, documentaries, and news articles, people rarely get the chance to visualize its position in real time. By creating this tracker, I wanted to design a tool that can help students, teachers, and enthusiasts explore space science in an interactive and meaningful way. It bridges the gap between raw data from space and a simple, enjoyable user interface.

---

### How It Works

The project is written in **Python** and built using **Streamlit**, which makes it easy to create a web-based app with interactive visuals. It fetches live positional data of the ISS, specifically its latitude and longitude, from the **Open Notify API**. This API is free to use and does not require authentication, which makes it both reliable and accessible.

To make the data meaningful, the project also uses the **BigDataCloud Reverse Geocoding API**. This service converts raw coordinates into human-readable descriptions, such as the country, region, or even the ocean the ISS is currently above. For example, instead of just seeing coordinates like `45.0, -120.0`, the app might show *“Above Oregon, United States.”* This combination of data sources creates an easy-to-understand view of the ISS’s location.

The map itself is rendered using **PyDeck**, which is a Python binding for Deck.GL. The ISS is represented by a small satellite marker, and its movement is animated smoothly to create a natural gliding effect. The zoom level of the map automatically changes depending on whether the ISS is over land or over ocean, adding to the interactive experience.

---

### Features

1. **Real-Time Tracking** – The app fetches and updates ISS data every few seconds.
2. **Readable Locations** – Coordinates are translated into countries, regions, or ocean names.
3. **Animated Map** – The satellite marker moves smoothly across the globe.
4. **Smart Zooming** – The map zooms in closer when the ISS is above land and zooms out when above the ocean.
5. **Educational Use** – Great for students, classrooms, and space enthusiasts who want to learn more about Earth observation and satellites.

---

### APIs Used

* **Open Notify API**: Provides the current latitude, longitude, and timestamp of the ISS.
* **BigDataCloud Reverse Geocoding API**: Converts raw coordinates into readable place names and identifies whether the ISS is above land or ocean.

Both of these APIs were chosen because they are **free, reliable, and require no API key**, making them highly accessible for learning and experimentation.

---

### Installation and Usage

To run the ISS Tracker on your local machine:

1. **Install dependencies** by running:

   ```bash
   pip install -r requirements.txt
   ```
2. **Run the app** with Streamlit:

   ```bash
   streamlit run project.py
   ```
3. A browser window will open automatically showing the ISS Tracker interface.

---

### Future Improvements

The ISS Tracker already provides a clear, interactive way to monitor the space station, but there are several improvements that can be added in the future:

* Display the **orbital path** of the ISS for better visualization.
* Show information about the **astronauts currently onboard**.
* Include a **history of past locations** so users can look back at the ISS’s journey.
* Provide **notifications** when the ISS is passing above a user’s city or country.

---

### Educational Impact

This project is not just a technical exercise but also a way to spark curiosity about space and technology. By showing real-time data in a friendly format, it helps students understand concepts like orbits, mapping, and APIs. Teachers can use it as a classroom tool to inspire discussions about engineering, science, and geography. Space enthusiasts can use it to stay connected to the ISS and feel part of humanity’s journey in space.

---

### Conclusion

The **ISS Tracker** project demonstrates how programming, APIs, and visualization can come together to create a simple but powerful tool. It shows that complex data—like the orbit of a space station—can be transformed into something fun and accessible. With further improvements, it has the potential to become not just a tracker but also a learning platform.

This project reflects my passion for combining **technology, space science, and education** into something interactive and useful for people everywhere.
