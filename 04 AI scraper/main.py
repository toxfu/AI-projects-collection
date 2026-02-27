import streamlit as st
from scrape import return_text
from model import model

# Streamlit UI
st.title("AI Web Scraper")
url = st.text_input("Enter Website URL")

# Step 1: Scrape the Website
if st.button("Scrape Website"):
    if url:
        st.write("Scraping the website...")

        # Scrape the website
        dom_content = return_text(url)

        # Store the DOM content in Streamlit session state
        st.session_state.dom_content = dom_content

        # Display the DOM content in an expandable text box
        with st.expander("View DOM Content"):
            st.text_area("DOM Content", f'{dom_content[:1000]}...', height=300)


# Step 2: Ask Questions About the DOM Content
if "dom_content" in st.session_state:
    parse_description = st.text_area("Describe what you want to parse")

    if st.button("Parse Content"):
        if parse_description:
            st.write("Parsing the content...")

            parsed_result = model(st.session_state.dom_content, parse_description)
            st.write(parsed_result)