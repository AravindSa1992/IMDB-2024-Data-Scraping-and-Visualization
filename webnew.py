import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import mysql.connector
import seaborn as sns

# ---- Custom CSS for Background, Sidebar, and Section Styling ----
st.markdown(
    """
    <style>
        /* Page background gradient */
        .stApp {
            background: linear-gradient(135deg, #74ebd5 0%, #ACB6E5 100%);
            color: #000000;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }

        /* Sidebar background */
        [data-testid="stSidebar"] {
            background-color: #808080;  /* Change this color as you like */
        }

        /* General container padding */
        .block-container {
            padding: 2rem 3rem 3rem 3rem;
        }

        /* Section styling with different background colors and border */
        .section {
            padding: 20px;
            margin-bottom: 30px;
            border-radius: 10px;
            border: 2px solid #ddd;
            box-shadow: 3px 3px 10px rgba(0, 0, 0, 0.1);
            color: #000000;
        }

        /* Different background colors for sections - alternate */
        .section:nth-child(odd) {
            background-color: #000000;
        }

        .section:nth-child(even) {
            background-color: #000000;
        }

        /* Headers style */
        h1, h2, h3 {
            color: #000000;
            font-weight: 700;
        }

        /* Dataframe background */
        .stDataFrame {
            background-color: #000000 !important;
            border-radius: 5px;
            border: 1px solid #ddd;
        }
    </style>
    """,
    unsafe_allow_html=True
)

# ---- MySQL Connection ----
def get_mysql_connection():
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="1234",
            database="aravind"
        )
    except Exception as e:
        st.error(f"Database connection failed: {e}")
        st.stop()

# ---- Load all data into DataFrame ----
@st.cache_data
def load_data():
    try:
        conn = get_mysql_connection()
        query = "SELECT Title, Genre, Duration, Rating, Votes FROM genre_list"
        df = pd.read_sql(query, conn)
        conn.close()
        return df
    except Exception as e:
        st.error(f"Failed to load data: {e}")
        return pd.DataFrame()

# ---- App Navigation ----
title_selection = st.sidebar.radio(
    'Select Option',
    ['Interactive Visualization', 'Interactive Filtering Functionality'],
    index=0
)

# ============================== #
# 1. INTERACTIVE VISUALIZATION
# ============================== #
if title_selection == 'Interactive Visualization':
    st.title("📊 Interactive Visualization of IMDB 2024 Movies Data")

    conn = get_mysql_connection()
    cursor = conn.cursor()

    # --- Section 1: Top 10 Movies by Rating ---
    with st.container():
        st.markdown('<div class="section">', unsafe_allow_html=True)
        st.header("1. Top 10 Movies by Rating and Votes")
        cursor.execute("SELECT Title, Rating, Votes FROM genre_list ORDER BY Rating DESC, Votes DESC LIMIT 10")
        df_top_movies = pd.DataFrame(cursor.fetchall(), columns=["Title", "Rating", "Votes"])
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("🎬 Top 10 Movies")
            st.dataframe(df_top_movies)
        with col2:
            fig, ax = plt.subplots()
            ax.barh(df_top_movies["Title"], df_top_movies["Rating"], color="teal")
            ax.invert_yaxis()
            ax.set_xlabel("Rating")
            ax.set_title("Top Movies by Rating")
            st.pyplot(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    # --- Section 2: Genre Distribution ---
    with st.container():
        st.markdown('<div class="section">', unsafe_allow_html=True)
        st.header("2. Genre Distribution")
        cursor.execute("SELECT Genre, COUNT(*) AS Count FROM genre_list GROUP BY Genre")
        df_genre = pd.DataFrame(cursor.fetchall(), columns=["Genre", "Count"])
        fig, ax = plt.subplots()
        ax.bar(df_genre["Genre"], df_genre["Count"], color="salmon")
        ax.set_ylabel("Count")
        ax.set_title("Genre Distribution")
        st.pyplot(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    # --- Section 3: Average Duration by Genre ---
    with st.container():
        st.markdown('<div class="section">', unsafe_allow_html=True)
        st.header("3. Average Duration by Genre")
        cursor.execute("SELECT Genre, AVG(Duration) FROM genre_list GROUP BY Genre")
        df_avg_duration = pd.DataFrame(cursor.fetchall(), columns=["Genre", "Avg_Duration"])
        fig, ax = plt.subplots()
        ax.barh(df_avg_duration["Genre"], df_avg_duration["Avg_Duration"], color='skyblue')
        ax.set_xlabel("Average Duration (min)")
        st.pyplot(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    # --- Section 4: Voting Trends ---
    with st.container():
        st.markdown('<div class="section">', unsafe_allow_html=True)
        st.header("4. Voting Trends by Genre")
        cursor.execute("SELECT Genre, AVG(Votes) FROM genre_list GROUP BY Genre")
        df_votes = pd.DataFrame(cursor.fetchall(), columns=["Genre", "Avg_Votes"])
        fig, ax = plt.subplots()
        ax.bar(df_votes["Genre"], df_votes["Avg_Votes"], color="orange")
        ax.set_ylabel("Average Votes")
        st.pyplot(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    # --- Section 5: Rating Distribution ---
    with st.container():
        st.markdown('<div class="section">', unsafe_allow_html=True)
        st.header("5. Rating Distribution")
        cursor.execute("SELECT Rating FROM genre_list")
        df_ratings = pd.DataFrame(cursor.fetchall(), columns=["Rating"])
        fig, ax = plt.subplots()
        sns.histplot(df_ratings["Rating"], bins=20, kde=True, ax=ax)
        st.pyplot(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    # --- Section 6: Genre-Based Rating Leaders ---
    with st.container():
        st.markdown('<div class="section">', unsafe_allow_html=True)
        st.header("6. Genre-Based Rating Leaders")
        cursor.execute("""
            SELECT g.Genre, g.Title, g.Rating
            FROM genre_list g
            JOIN (
                SELECT Genre, MAX(Rating) AS MaxRating
                FROM genre_list
                GROUP BY Genre
            ) max_r
            ON g.Genre = max_r.Genre AND g.Rating = max_r.MaxRating
        """)
        df_top_rated = pd.DataFrame(cursor.fetchall(), columns=["Genre", "Title", "Rating"])
        st.dataframe(df_top_rated.sort_values("Genre"))
        st.markdown('</div>', unsafe_allow_html=True)

    # --- Section 7: Most Popular Genres ---
    with st.container():
        st.markdown('<div class="section">', unsafe_allow_html=True)
        st.header("7. Most Popular Genres by Voting")
        cursor.execute("SELECT Genre, SUM(Votes) FROM genre_list GROUP BY Genre")
        df_votes_sum = pd.DataFrame(cursor.fetchall(), columns=["Genre", "Total_Votes"])
        if df_votes_sum["Total_Votes"].sum() > 0:
            fig, ax = plt.subplots()
            ax.pie(df_votes_sum["Total_Votes"], labels=df_votes_sum["Genre"], autopct='%1.1f%%', startangle=90)
            ax.axis("equal")
            st.pyplot(fig)
        else:
            st.info("No votes data available for pie chart.")
        st.markdown('</div>', unsafe_allow_html=True)

    # --- Section 8: Duration Extremes ---
    with st.container():
        st.markdown('<div class="section">', unsafe_allow_html=True)
        st.header("8. Duration Extremes (Shortest and Longest Movies)")
        cursor.execute("SELECT Title, Duration, Genre FROM genre_list ORDER BY Duration ASC LIMIT 1")
        shortest = pd.DataFrame([cursor.fetchone()], columns=["Title", "Duration", "Genre"])
        cursor.execute("SELECT Title, Duration, Genre FROM genre_list ORDER BY Duration DESC LIMIT 1")
        longest = pd.DataFrame([cursor.fetchone()], columns=["Title", "Duration", "Genre"])
        combined = pd.concat([shortest, longest], ignore_index=True)
        combined.index = ["🎬 Shortest Movie", "🎬 Longest Movie"]
        st.dataframe(combined)
        st.markdown('</div>', unsafe_allow_html=True)

    # --- Section 9: Heatmap of Ratings ---
    with st.container():
        st.markdown('<div class="section">', unsafe_allow_html=True)
        st.header("9. Ratings by Genre")
        cursor.execute("SELECT Genre, AVG(Rating) FROM genre_list GROUP BY Genre")
        df_ratings_avg = pd.DataFrame(cursor.fetchall(), columns=["Genre", "Average_Rating"]).set_index("Genre").T
        fig, ax = plt.subplots(figsize=(12, 2))
        sns.heatmap(df_ratings_avg, annot=True, cmap="coolwarm", fmt=".1f", ax=ax)
        st.pyplot(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    # --- Section 10: Correlation Scatterplot ---
    with st.container():
        st.markdown('<div class="section">', unsafe_allow_html=True)
        st.header("10. Correlation Analysis Between Ratings and Votes")
        cursor.execute("SELECT Votes, Rating FROM genre_list")
        df_corr = pd.DataFrame(cursor.fetchall(), columns=["Votes", "Rating"])
        fig, ax = plt.subplots()
        sns.scatterplot(data=df_corr, x="Votes", y="Rating", ax=ax)
        st.pyplot(fig)
        st.markdown('</div>', unsafe_allow_html=True)

    conn.close()

# ============================== #
# 2. INTERACTIVE FILTERING
# ============================== #
elif title_selection == 'Interactive Filtering Functionality':
    st.title("🔎 Interactive Filtering of IMDB 2024 Movies Data")

    df = load_data()

    if df.empty:
        st.warning("No data found.")
        st.stop()

    # Sidebar filters
    st.sidebar.header("Filter Movies")

    # Duration filter
    duration_filter = st.sidebar.selectbox(
        "Duration (Hours)",
        options=["All", "< 2 hrs", "2–3 hrs", "> 3 hrs"]
    )

    # Rating filter
    min_rating = st.sidebar.slider("Minimum IMDb Rating", min_value=0.0, max_value=10.0, value=0.0, step=0.1)

    # Votes filter
    min_votes = st.sidebar.number_input("Minimum Number of Votes", min_value=0, value=0, step=1000)

    # Genre filter
    unique_genres = df['Genre'].unique()
    selected_genres = st.sidebar.multiselect("Select Genre(s)", options=unique_genres, default=unique_genres)

    # Apply filters
    df['Duration_hrs'] = df['Duration'] / 60
    filtered_df = df.copy()

    if duration_filter == "< 2 hrs":
        filtered_df = filtered_df[filtered_df['Duration_hrs'] < 2]
    elif duration_filter == "2–3 hrs":
        filtered_df = filtered_df[(filtered_df['Duration_hrs'] >= 2) & (filtered_df['Duration_hrs'] <= 3)]
    elif duration_filter == "> 3 hrs":
        filtered_df = filtered_df[filtered_df['Duration_hrs'] > 3]

    # Filter by rating
    filtered_df = filtered_df[filtered_df['Rating'] >= min_rating]

    # Filter by votes
    filtered_df = filtered_df[filtered_df['Votes'] >= min_votes]

    # Filter by genre
    filtered_df = filtered_df[filtered_df['Genre'].isin(selected_genres)]

    # Display results
    st.subheader("🎞️ Filtered Movie Results")
    st.write(f"Showing {len(filtered_df)} movie(s):")
    st.dataframe(filtered_df[['Title', 'Genre', 'Duration', 'Rating', 'Votes']])