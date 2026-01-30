import streamlit as st
from openai import OpenAI
import pandas as pd
import requests

# --- CONFIGURATION ---

AIRTABLE_BASE_ID = st.secrets["AIRTABLE_BASE_ID"]
AIRTABLE_TABLE_NAME = st.secrets["AIRTABLE_TABLE_NAME"]
AIRTABLE_API_KEY = st.secrets["AIRTABLE_API_KEY"]


def get_client_config(bot_id):
    """Fetches specific client rules from Airtable based on URL ID"""
    url = f"https://api.airtable.com/v0/{AIRTABLE_BASE_ID}/{AIRTABLE_TABLE_NAME}"
    headers = {"Authorization": f"Bearer {AIRTABLE_API_KEY}"}
    params = {"filterByFormula": f"{{id}}='{bot_id}'"}

    response = requests.get(url, headers=headers, params=params)
    data = response.json()

    if data.get('records'):
        return data['records'][0]['fields']
    return None


# --- APP LOGIC ---

# 1. Look at the URL to see which client this is
# Example URL: https://your-app.streamlit.app/?bot=tony-pizza
query_params = st.query_params
target_id = query_params.get("bot", "default")

# 2. Fetch that client's specific rules and API key
config = get_client_config(target_id)

if not config:
    st.error("⚠️ Invalid Bot ID. Please contact your provider.")
    st.stop()

# 3. Setup the UI using the Client's Name
st.set_page_config(page_title=config['name'])
st.title(f"🤖 {config['name']} Assistant")

# 4. Initialize Chat with Client's OpenAI Key
client = OpenAI(api_key=config['api_key'])

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": config['rules']}]

# Display history
for message in st.session_state.messages:
    if message["role"] != "system":
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# Chat Input
if prompt := st.chat_input("How can I help?"):
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Generate response
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=st.session_state.messages
    )

    answer = response.choices[0].message.content
    with st.chat_message("assistant"):
        st.markdown(answer)
    st.session_state.messages.append({"role": "assistant", "content": answer})