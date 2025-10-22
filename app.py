
import streamlit as st
import json
import time
 # Your existing matching function

# 1. Configure page
st.set_page_config(page_title="AI Matchmaker", layout="centered")

# 2. Load sample profiles

from pathlib import Path

# 1. Get absolute path to users.json
current_dir = Path(__file__).parent.resolve()
users_path = current_dir / "users.json"

# 2. Load data with error handling
try:
    with open(users_path, "r") as f:
        users = json.load(f)
except FileNotFoundError:
    st.error("❌ users.json not found! Using demo data.")
    users = [  # Fallback data
        {
            "id": 1, "name": "Demo User",
            "bio": "Love hiking and coding",
            "interests": ["tech", "nature"],
            "gender": "Female",
            "looking_for": ["Male"]
        }
    ]
except json.JSONDecodeError:
    st.error("❌ Invalid users.json format! Using demo data.")
    users = [{"name": "Backup User", "bio": "Default profile"}]

# 3. Your Streamlit UI code
import streamlit as st
import json
import time
from pathlib import Path
from match import MatchingAgent  # Your backend class

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 1. PAGE CONFIG & DATA LOADING
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

st.set_page_config(
    page_title="AI Matchmaker", 
    page_icon="💘", 
    layout="wide",
    initial_sidebar_state="expanded"
)

@st.cache_data
def load_users():
    try:
        users_path = Path(__file__).parent / "users.json"
        with open(users_path) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        st.error("❌ users.json not found or invalid! Using fallback demo data.")
        return [
            {
                "id": 1, "name": "Alex",
                "bio": "Software engineer who loves hiking and indie music",
                "interests": ["programming", "hiking", "music"],
                "gender": "Female", "looking_for": "Male", "age": 24
            },
            {
                "id": 2, "name": "Jordan",
                "bio": "Outdoorsy photographer who enjoys jazz festivals",
                "interests": ["photography", "travel", "music"],
                "gender": "Female", "looking_for": "Male", "age": 26
            }
        ]

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 2. PROFILE CREATION FORM
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def profile_form():
    with st.form("profile_form", border=True):
        st.title("💖 AI Matchmaker")
        st.write("Complete your profile to find compatible matches.")
        
        cols = st.columns(2)
        with cols[0]:
            name = st.text_input("Your Name", placeholder="John Doe")
            age = st.slider("Age", 18, 99, 25)
        with cols[1]:
            gender = st.selectbox("Gender", ["Male", "Female", "Non-binary"])
            looking_for = st.multiselect(
                "Interested In", 
                ["Male", "Female", "Non-binary"],
                default=["Female"]
            )
        
        bio = st.text_area(
            "Describe yourself", 
            placeholder="I'm a tech enthusiast who loves hiking and concerts...",
            height=100
        )
        
        interests = st.multiselect(
            "Your Interests",
            ["Hiking", "Music", "Tech", "Photography", "Travel", "Sports"],
            default=["Hiking", "Music"]
        )
        
        submitted = st.form_submit_button("🔍 Find My Matches", use_container_width=True)
        
        if not name or not bio:
            st.warning("Please fill required fields.")
            submitted = False
            
    return submitted, {
        "id": -1,
        "name": name,
        "age": age,
        "gender": gender,
        "bio": bio,
        "interests": interests,
        "looking_for": looking_for[0] if looking_for else ""
    }

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 3. MATCH DISPLAY
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def show_match(match, rank):
    with st.container(border=True):
        cols = st.columns([1, 4])
        with cols[0]:
            st.image(
                f"https://api.dicebear.com/7.x/initials/svg?seed={match['user']['name']}",
                width=100
            )
            st.button(
                f"💌 Connect with {match['user']['name']}",
                key=f"connect_{rank}",
                use_container_width=True
            )
        
        with cols[1]:
            st.subheader(f"🌟 #{rank}: {match['user']['name']} ({match['score']:.0%} match)")
            st.caption(f"**Age:** {match['user'].get('age', 'N/A')}")
            st.write(match['user']['bio'])

            st.progress(match['score'], text="Overall Compatibility")

            with st.expander("📊 Match Breakdown"):
                st.markdown(f"➤ **Bio similarity:** {match['details']['bio_similarity']:.0%}")
                st.markdown(f"➤ **Shared interests:** {match['details']['interests']:.0%}")
                st.markdown(f"➤ **Personality fit:** {match['details']['personality']:.0%}")

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 4. MAIN APP LOGIC
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def main():
    users = load_users()
    submitted, user_profile = profile_form()
    
    if submitted:
        with st.spinner("🧠 Analyzing profiles using AI..."):
            try:
                agent = MatchingAgent(users)
                matches = agent.get_matches(user_profile, top_k=3)
                time.sleep(1)
                
                st.success(f"✅ Found {len(matches)} match{'es' if len(matches) != 1 else ''}!")
                st.divider()
                
                for i, match in enumerate(matches, 1):
                    show_match(match, i)
                    
                st.balloons()
                
            except Exception as e:
                st.error(f"⚠️ Matching failed: {str(e)}")

if __name__ == "__main__":
    main()
