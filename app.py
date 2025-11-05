import streamlit as st
import pickle
import pandas as pd
import numpy as np

# Set page configuration for a professional look
st.set_page_config(
    page_title="Restaurant Recommender",
    page_icon="🍔",
    layout="wide"
)


# --- Load Data and Similarity Matrix ---
# The @st.cache_data decorator ensures data is loaded only once
@st.cache_data
def load_data():
    try:
        # Load the DataFrame
        df = pickle.load(open('restaurant_df.pkl', 'rb'))

        # Load the similarity matrix
        similarity = pickle.load(open('similarity_matrix.pkl', 'rb'))

        return df, similarity
    except FileNotFoundError:
        st.error("Error: 'restaurant_df.pkl' or 'similarity_matrix.pkl' not found.")
        st.stop()
    except Exception as e:
        st.error(f"An error occurred during data loading: {e}")
        st.stop()


new_df, similarity = load_data()


# --- Recommendation Function ---
def recommend(restaurant_name):
    """
    Recommends top 5 restaurants based on cosine similarity.
    """
    # Find the index of the input restaurant
    try:
        restaurant_index = new_df[new_df['Restaurant Name'] == restaurant_name].index[0]
    except IndexError:
        # This case should ideally not happen if the dropdown is used,
        # but it's a good safeguard.
        return []

    # Get the distances/similarities for this restaurant
    distances = similarity[restaurant_index]

    # Sort the list and get the top 5 (excluding the restaurant itself)
    restaurant_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]

    recommendations = []
    for i in restaurant_list:
        # Get the recommended restaurant name and its cuisines for display
        rec_name = new_df.iloc[i[0]]['Restaurant Name']
        rec_cuisines = new_df.iloc[i[0]]['Cuisines']
        recommendations.append((rec_name, rec_cuisines))

    return recommendations


# --- Streamlit App Interface ---

# Header Section
st.title("🍔 Restaurant Recommendation System")
st.markdown("""
This system suggests dining options based on your selected restaurant's **location**, **price range**, **rating**, and **cuisines**.
""")

st.write("---")

# Dropdown for restaurant selection
restaurant_list = new_df['Restaurant Name'].unique()
selected_restaurant = st.selectbox(
    "**Select a Restaurant to Get Similar Recommendations:**",
    restaurant_list
)

# Recommendation Button
if st.button('Show Recommendations'):
    st.subheader(f"Top 5 Restaurants Recommended for You:")

    # Get the recommendations
    recommended_restaurants = recommend(selected_restaurant)

    # Display the results in a professional format
    if recommended_restaurants:
        cols = st.columns(5)

        for i, (name, cuisines) in enumerate(recommended_restaurants):
            with cols[i]:
                st.markdown(f"### {i + 1}. {name}")
                st.write(f"**Cuisines:** {cuisines}")
                st.markdown("---")
    else:
        st.warning(f"Could not find similar restaurants for '{selected_restaurant}'.")

st.write("---")

# Optional: Show the details of the selected restaurant
if selected_restaurant:
    st.sidebar.subheader(f"Details for: {selected_restaurant}")
    details = new_df[new_df['Restaurant Name'] == selected_restaurant].iloc[0]
    st.sidebar.write(f"**Cuisines:** {details['Cuisines']}")
    st.sidebar.write(f"**Price Range:** {details['Price range']} / 4")
    st.sidebar.write(f"**Rating:** {details['Aggregate rating']}")
    st.sidebar.write(f"**City:** {details['City']}")
    st.sidebar.write(f"**Locality:** {details['Locality']}")