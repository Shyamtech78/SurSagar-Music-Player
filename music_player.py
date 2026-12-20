
import os
import json
from pathlib import Path

import requests
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv

# Basic setup
BASE_DIR = Path(__file__).resolve().parent
SONG_DIR = BASE_DIR / "song"

load_dotenv(BASE_DIR / ".env")
API_KEY = st.secrets.get("YOUTUBE_API_KEY", os.getenv("YOUTUBE_API_KEY"))
st.set_page_config(
    page_title="SurSagar - Music Player",
    page_icon="🎵",
    layout="wide"
)

# Session state
defaults = {
    "page": "Home",
    "history": [],
    "home_results": [],
    "search_results": [],
    "category_results": {},
    "queue": [],
    "queue_index": 0,
    "favorites": [],
    "recent": [],
    "search_query": "",
    "selected_language": "Hindi"
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# Navigation
def navigate(page):
    if st.session_state.page != page:
        st.session_state.history.append(st.session_state.page)
    st.session_state.page = page


def go_back():
    if st.session_state.history:
        st.session_state.page = st.session_state.history.pop()
    else:
        st.session_state.page = "Home"


# YouTube search
def search_youtube(query):
    if not API_KEY:
        st.error("YouTube API key nahi mili. Apni .env file check karo.")
        return []

    url = "https://www.googleapis.com/youtube/v3/search"

    params = {
        "part": "snippet",
        "q": query,
        "type": "video",
        "videoEmbeddable": "true",
        "maxResults": 12,
        "key": API_KEY
    }

    try:
        response = requests.get(url, params=params, timeout=15)
        data = response.json()

        if response.status_code != 200:
            message = data.get("error", {}).get("message", "API request failed")
            st.error(f"YouTube API error: {message}")
            return []

        songs = []

        for item in data.get("items", []):
            video_id = item["id"].get("videoId")
            snippet = item.get("snippet", {})

            if video_id:
                songs.append({
                    "video_id": video_id,
                    "title": snippet.get("title", "Unknown Song"),
                    "artist": snippet.get("channelTitle", "Unknown Channel"),
                    "thumbnail": snippet.get("thumbnails", {}).get(
                        "high", {}
                    ).get("url", "")
                })

        return songs

    except requests.RequestException as error:
        st.error(f"Internet connection error: {error}")
        return []


# Local MP3 songs
def get_local_songs():
    SONG_DIR.mkdir(exist_ok=True)

    songs = []

    for file in SONG_DIR.iterdir():
        if file.is_file() and file.suffix.lower() == ".mp3":
            songs.append(file)

    return sorted(songs)


# Favorites
def save_favorite(song):
    video_id = song.get("video_id")

    if not video_id:
        return

    existing = [
        item for item in st.session_state.favorites
        if item.get("video_id") == video_id
    ]

    if existing:
        st.session_state.favorites = [
            item for item in st.session_state.favorites
            if item.get("video_id") != video_id
        ]
        st.toast("Removed from Favorites")
    else:
        st.session_state.favorites.append(song)
        st.toast("Added to Favorites ❤️")


# Add recently played
def add_recent(song):
    if not song:
        return

    video_id = song.get("video_id")

    if not video_id:
        return

    st.session_state.recent = [
        item for item in st.session_state.recent
        if item.get("video_id") != video_id
    ]

    st.session_state.recent.insert(0, song)
    st.session_state.recent = st.session_state.recent[:10]


# Play queue
def play_queue(songs, index=0):
    if not songs:
        st.warning("No songs found.")
        return

    st.session_state.queue = songs
    st.session_state.queue_index = index

    add_recent(songs[index])
    st.rerun()


# CSS design
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #090914, #111127, #17112b);
    color: white;
}

section[data-testid="stSidebar"] {
    background: #10101e;
    border-right: 1px solid #292943;
}

h1, h2, h3 {
    color: #ffffff !important;
}

p, label {
    color: #c9c9dc;
}

.hero {
    padding: 45px 30px;
    border-radius: 22px;
    background: linear-gradient(120deg, #32115c, #151b45, #531c50);
    border: 1px solid #55417d;
    margin-bottom: 25px;
}

.hero h1 {
    font-size: 44px;
    font-weight: 800;
}

.hero p {
    font-size: 17px;
    color: #e1d9f5;
}

.song-card {
    background: #19192b;
    border: 1px solid #30304c;
    border-radius: 15px;
    padding: 12px;
    margin-bottom: 12px;
}

.song-card img {
    width: 100%;
    border-radius: 10px;
}

.song-card h4 {
    color: white;
    font-size: 15px;
}

.song-card p {
    color: #aaaac5;
    font-size: 12px;
}

.footer {
    text-align: center;
    padding: 25px;
    margin-top: 35px;
    background: #10101e;
    border-radius: 15px;
    color: #c9c9dc;
}

.stButton button {
    border-radius: 10px;
    border: 1px solid #55417d;
    background: #272044;
    color: white;
}

.stButton button:hover {
    background: #5936a0;
    color: white;
    border-color: #a58bff;
}

</style>
""", unsafe_allow_html=True)


# Sidebar
with st.sidebar:
    st.markdown("# 🎵 SurSagar")
    st.caption("Your Music, Your Mood")
    st.divider()

    if st.button("🏠 Home", use_container_width=True):
        navigate("Home")

    if st.button("🎶 Hindi Songs", use_container_width=True):
        navigate("Hindi Songs")

    if st.button("🎵 Bhojpuri Songs", use_container_width=True):
        navigate("Bhojpuri Songs")

    if st.button("🎤 Punjabi Songs", use_container_width=True):
        navigate("Punjabi Songs")

    if st.button("▶️ YouTube Music", use_container_width=True):
        navigate("YouTube Music")

    if st.button("❤️ My Favorites", use_container_width=True):
        navigate("My Favorites")

    if st.button("📁 Local MP3 Songs", use_container_width=True):
        navigate("Local Songs")

    st.divider()

    if st.button("⬅️ Back", use_container_width=True):
        go_back()


# Song cards
def show_results(songs):
    if not songs:
        st.info("Abhi koi song nahi mila. Search karke dekho.")
        return

    for i in range(0, len(songs), 3):
        columns = st.columns(3)

        for j, song in enumerate(songs[i:i + 3]):
            with columns[j]:
                st.markdown('<div class="song-card">', unsafe_allow_html=True)

                if song.get("thumbnail"):
                    st.image(song["thumbnail"], use_container_width=True)

                st.markdown(f"**{song['title']}**")
                st.caption(song.get("artist", "Unknown Channel"))

                if st.button(
                    "▶ Play",
                    key=f"play_{song['video_id']}_{i}_{j}",
                    use_container_width=True
                ):
                    play_queue(songs, i + j)

                if st.button(
                    "❤️ Favorite",
                    key=f"fav_{song['video_id']}_{i}_{j}",
                    use_container_width=True
                ):
                    save_favorite(song)

                st.markdown("</div>", unsafe_allow_html=True)


# Home page
def home_page():
    st.markdown("""
    <div class="hero">
        <h1>🎵 Welcome to SurSagar</h1>
        <p>Your music, your mood. Discover Hindi, Bhojpuri and Punjabi music.</p>
    </div>
    """, unsafe_allow_html=True)

    query = st.text_input(
        "🔍 Search Song or Singer",
        placeholder="Search your favourite song or singer..."
    )

    if st.button("Search Music", use_container_width=True):
        if query.strip():
            with st.spinner("Searching songs..."):
                st.session_state.search_results = search_youtube(query)
            navigate("Search Results")
            st.rerun()

    st.markdown("## 🌍 Explore Languages")

    c1, c2, c3 = st.columns(3)

    with c1:
        if st.button("🇮🇳 Hindi Music", use_container_width=True):
            navigate("Hindi Songs")

    with c2:
        if st.button("🎵 Bhojpuri Music", use_container_width=True):
            navigate("Bhojpuri Songs")

    with c3:
        if st.button("🎤 Punjabi Music", use_container_width=True):
            navigate("Punjabi Songs")

    st.divider()

    st.markdown("## 🔥 Discover Music")

    if not st.session_state.home_results:
        with st.spinner("Loading music..."):
            st.session_state.home_results = search_youtube(
                "Latest Hindi Bhojpuri Punjabi hit songs"
            )

    show_results(st.session_state.home_results)

    st.divider()
    st.markdown("## 🕘 Recently Played")

    if st.session_state.recent:
        show_results(st.session_state.recent)
    else:
        st.caption("Your recently played songs will appear here.")

    st.divider()
    st.markdown("## 🎤 Popular Singers")

    singers = [
        "Arijit Singh",
        "Pawan Singh",
        "Khesari Lal Yadav",
        "Shreya Ghoshal",
        "Diljit Dosanjh",
        "Neha Kakkar"
    ]

    cols = st.columns(3)

    for i, singer in enumerate(singers):
        with cols[i % 3]:
            if st.button(f"🎙️ {singer}", key=f"singer_{i}"):
                st.session_state.search_results = search_youtube(
                    singer + " songs"
                )
                navigate("Search Results")
                st.rerun()


# Category page
def category_page(language):
    st.title(f"🎵 {language} Songs")

    if language not in st.session_state.category_results:
        with st.spinner(f"Loading {language} music..."):
            st.session_state.category_results[language] = search_youtube(
                f"Latest popular {language} songs"
            )

    show_results(st.session_state.category_results[language])

    if st.button("🔄 Refresh Songs"):
        st.session_state.category_results[language] = search_youtube(
            f"Latest {language} hit songs"
        )
        st.rerun()


# YouTube search page
def youtube_page():
    st.title("▶️ YouTube Music")
    st.write("Search songs from YouTube.")

    query = st.text_input(
        "Song or Singer Name",
        key="youtube_search_input"
    )

    if st.button("Search YouTube"):
        if query.strip():
            with st.spinner("Searching..."):
                st.session_state.search_results = search_youtube(query)
            navigate("Search Results")
            st.rerun()


# Search results
def search_results_page():
    st.title("🔎 Search Results")
    show_results(st.session_state.search_results)


# Favorites page
def favorites_page():
    st.title("❤️ My Favorites")

    if st.session_state.favorites:
        show_results(st.session_state.favorites)
    else:
        st.info("Abhi Favorites mein koi song nahi hai.")


# Local songs page
def local_songs_page():
    st.title("📁 Local MP3 Songs")

    songs = get_local_songs()

    st.caption("Apni MP3 files project ke song folder mein rakho.")

    if not songs:
        st.info("Abhi MP3 songs available nahi hain. Apne song folder mein MP3 files add karo.")
        return

    for song in songs:
        st.write(f"🎵 {song.name}")

        try:
            st.audio(str(song), format="audio/mp3")
        except Exception:
            st.warning(f"{song.name} play nahi ho paya.")


# Music player
def music_player():
    queue = st.session_state.queue

    if not queue:
        return

    index = st.session_state.queue_index

    if index >= len(queue):
        st.session_state.queue_index = 0
        index = 0

    current = queue[index]

    st.divider()
    st.markdown("## 🎧 Now Playing")

    st.write(f"**{current['title']}**")
    st.caption(current.get("artist", "Unknown Channel"))

    controls = st.columns([1, 1, 1])

    with controls[0]:
        if st.button("⏮ Previous", use_container_width=True):
            new_index = (index - 1) % len(queue)
            st.session_state.queue_index = new_index
            add_recent(queue[new_index])
            st.rerun()

    with controls[1]:
        st.write(f"Song {index + 1} / {len(queue)}")

    with controls[2]:
        if st.button("Next ⏭", use_container_width=True):
            new_index = (index + 1) % len(queue)
            st.session_state.queue_index = new_index
            add_recent(queue[new_index])
            st.rerun()

    # YouTube embedded player with automatic next song
    queue_json = json.dumps([
        item["video_id"] for item in queue
    ])

    player_html = """
    <div id="player" style="width:100%;"></div>

    <script>
    const songQueue = QUEUE_DATA;
    let currentIndex = CURRENT_INDEX;

    let player;

    function onYouTubeIframeAPIReady() {
        player = new YT.Player('player', {
            height: '390',
            width: '100%',
            videoId: songQueue[currentIndex],
            playerVars: {
                'autoplay': 1,
                'playsinline': 1,
                'rel': 0
            },
            events: {
                'onReady': function(event) {
                    event.target.playVideo();
                },
                'onStateChange': function(event) {
                    if (event.data === YT.PlayerState.ENDED) {
                        currentIndex++;

                        if (currentIndex >= songQueue.length) {
                            currentIndex = 0;
                        }

                        player.loadVideoById(songQueue[currentIndex]);
                    }
                }
            }
        });
    }

    const tag = document.createElement('script');
    tag.src = "https://www.youtube.com/iframe_api";
    document.body.appendChild(tag);
    </script>
    """

    player_html = player_html.replace(
        "QUEUE_DATA", queue_json
    ).replace(
        "CURRENT_INDEX", str(index)
    )

    components.html(player_html, height=410, scrolling=False)


# Developer footer - normal Streamlit components
def developer_footer():
    st.divider()

    with st.container(border=True):
        st.markdown("## 🎵 About SurSagar")

        st.write(
            "SurSagar is a personal music player project created "
            "to bring Hindi, Bhojpuri and Punjabi music together."
        )

        st.divider()

        st.markdown("### 👨‍💻 About Developer")

        st.write("**B.Tech - Artificial Intelligence and Machine Learning**")

        st.write(
            "I am Shyam Singh 3rd-year B.Tech AIML student interested in "
            "Python programming, Artificial Intelligence and Machine Learning."
        )

        st.markdown(
            "**Skills:** Python | NumPy | pandas | Streamlit"
        )

        st.write(
            "I built SurSagar as a personal project to improve "
            "my programming and development skills."
        )

        st.divider()

        st.markdown("### Connect With Me")

        st.markdown(
            "[📸 Instagram](https://www.instagram.com/shyam_singh___3/)"
        )

        st.markdown(
            "[💻 GitHub](https://github.com/Shyamtech78)"
        )

        st.caption("Made with ❤️ for music lovers")


# Display pages
page = st.session_state.page

if page == "Home":
    home_page()

elif page == "Hindi Songs":
    category_page("Hindi")

elif page == "Bhojpuri Songs":
    category_page("Bhojpuri")

elif page == "Punjabi Songs":
    category_page("Punjabi")

elif page == "YouTube Music":
    youtube_page()

elif page == "Search Results":
    search_results_page()

elif page == "My Favorites":
    favorites_page()

elif page == "Local Songs":
    local_songs_page()

else:
    st.title("SurSagar")
    st.write("Page not found.")
    if st.button("Go Home"):
        navigate("Home")
        st.rerun()


# Player and footer
music_player()
developer_footer()
