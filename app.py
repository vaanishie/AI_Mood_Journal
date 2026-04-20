import streamlit as st
import pandas as pd
import datetime
import matplotlib.pyplot as plt
import plotly.express as px
from wordcloud import WordCloud
import random

st.set_page_config(page_title="AI Mood Journal", page_icon="🌸")


st.markdown("""
<style>

.stApp{
background:linear-gradient(180deg,#f3e8ff,#ede9fe);
font-family:"Poppins","Segoe UI",sans-serif;
}

h1{color:white;text-shadow:0 3px 10px rgba(0,0,0,0.25);}
h2{color:#4338ca;}
p,label{color:#312e81;}

.stButton>button{
background:linear-gradient(135deg,#818cf8,#a78bfa);
border-radius:20px;
border:none;
color:white;
}

/* input styling */

textarea,
.stTextArea textarea,
.stTextInput input,
.stDateInput input,
input[type="date"]{
background:white !important;
color:#1f2937 !important;
border-radius:12px !important;
border:2px solid #e5e7eb !important;
}

/* cursor color */

textarea,
.stTextArea textarea,
.stTextInput input{
caret-color:#6366F1 !important;
}

textarea::placeholder{
color:#9ca3af !important;
}

textarea:focus{
outline:none;
box-shadow:0 0 6px rgba(167,139,250,0.6);
}

/* glass card */

.glass-card{
background:rgba(255,255,255,0.35);
backdrop-filter:blur(14px);
border-radius:20px;
padding:20px;
box-shadow:0 10px 30px rgba(0,0,0,0.1);
border:1px solid rgba(255,255,255,0.4);
margin-bottom:20px;
color: #6d28d9 !important;
}

/* floating animation */

@keyframes floatSlow{
0%{transform:translateY(0px);}
50%{transform:translateY(-30px);}
100%{transform:translateY(0px);}
}

.sky-icon{
position:fixed;
opacity:0.18;
animation:floatSlow 10s ease-in-out infinite;
pointer-events:none;
filter:drop-shadow(0px 0px 6px rgba(255,255,255,0.6));
}

/* welcome box */

.welcome-box{
background:white;
padding:35px;
border-radius:20px;
text-align:center;
max-width:420px;
margin:auto;
margin-top:120px;
box-shadow:0 10px 25px rgba(0,0,0,0.15);
border:2px solid #e9d5ff;
}

.welcome-title{
color:#6b21a8;
font-size:28px;
font-weight:600;
margin-bottom:10px;
}

.welcome-text{
color:#7c3aed;
font-size:16px;
margin-bottom:20px;
}

/* mood garden */

.garden-container{
display:flex;
flex-wrap:wrap;
gap:14px;
padding:20px;
background:#f5f3ff;
border-radius:20px;
justify-content:center;
}

.garden-item{
font-size:36px;
animation:sway 3s ease-in-out infinite;
}

@keyframes sway{
0%{transform:rotate(-4deg)}
50%{transform:rotate(4deg)}
100%{transform:rotate(-4deg)}
}

.grass{
font-size:40px;
text-align:center;
margin-top:10px;
}

</style>
""", unsafe_allow_html=True)


sky_icons = ["✨","🌟","💫","⭐","🫧","☁️","🌙","☀️"]

for i in range(45):
    top = random.randint(0,100)
    left = random.randint(0,100)
    size = random.randint(14,28)
    duration = random.randint(6,14)
    icon = random.choice(sky_icons)

    st.markdown(
        f"""
        <div class="sky-icon" style="
        top:{top}%;
        left:{left}%;
        font-size:{size}px;
        animation-duration:{duration}s;">
        {icon}
        </div>
        """,
        unsafe_allow_html=True
    )

#user system

if "username" not in st.session_state:
    st.markdown("""
    <div class="welcome-box">
        <div class="welcome-title">Welcome to Your Mood Journal 🌸</div>
        <div class="welcome-text">
        A gentle space to reflect on your emotions and thoughts.
        What should I call you?
        </div>
    </div>
    """, unsafe_allow_html=True)

    name = st.text_input("", key="name_input")
    if name:
        st.session_state.username = name
        st.rerun()
    st.stop()


current_hour = datetime.datetime.now().hour
if current_hour < 12:
    greeting = "Good Morning ☀️"
elif current_hour < 18:
    greeting = "Good Afternoon 🌤️"
else:
    greeting = "Good Evening 🌙"

st.markdown(
f"<h2 style='color:#4338ca;text-align:center'>{greeting}, {st.session_state.username} 🌸</h2>",
unsafe_allow_html=True
)

st.markdown(
"""
<p style='text-align:center;color:#6366f1;font-size:16px'>
Take a moment to reflect and capture how you're feeling today.
</p>
""",
unsafe_allow_html=True
)

# NAVIGATION 


col1, col2 = st.columns(2)
with col1:
    if st.button("✍ Write Journal"):
        st.session_state.page = "journal"
with col2:
    if st.button("📊 Mood Dashboard"):
        st.session_state.page = "dashboard"

if "page" not in st.session_state:
    st.session_state.page = "journal"

# UPDATED EMOTION DATA

emotion_keywords = {
"Anger":[
"angry","mad","annoyed","frustrated","irritated","hate","furious",
"pissed","upset","rage","argument","fight"
],
"Fear":[
"scared","afraid","nervous","anxious","worried","panic","stress",
"stressed","uneasy","overthinking","tense"
],
"Joy":[
"happy","excited","great","good","amazing","love","grateful",
"proud","relieved","fun","enjoy","smile"
],
"Sadness":[
"sad","tired","lonely","hurt","cry","crying","broken","empty",
"hopeless","down","depressed","terrible","miserable"
],
"Surprise":[
"surprised","unexpected","shocked","wow","suddenly","didn't expect"
],
"Love":[
"love","care","support","kind","friend","family","together"
],
"Disgust":[
"disgusted","gross","sick","nasty","repulsed"
],
"Shame":[
"guilty","ashamed","regret","sorry","embarrassed","mistake",
"hate myself","my fault"
]
}

emotion_weights = {
"broken":3, "hopeless":3, "miserable":3,
"sad":2, "lonely":2, "terrible":2,
"panic":3, "anxious":3,
"stressed":2, "worried":2,
"furious":3, "rage":3,
"angry":2, "mad":2,
"hate myself":4, "guilty":3, "ashamed":3,
"amazing":3, "excited":2, "grateful":2
}

mood_score_map = {
"Joy":2, "Love":2, "Surprise":1,
"Fear":-1, "Anger":-2, "Sadness":-2,
"Disgust":-1, "Shame":-2, "Neutral":0
}


# UPDATED EMOTION ANALYSIS

def analyze_emotions(text):
    text = text.lower()
    emotion_scores = {}
    detected_words = []

    for emotion, words in emotion_keywords.items():
        score = 0
        for word in words:
            if word in text:
                weight = emotion_weights.get(word, 1)
                score += weight
                detected_words.append(word)
        emotion_scores[emotion] = score

    sorted_emotions = sorted(
        emotion_scores.items(),
        key=lambda x: x[1],
        reverse=True
    )

    primary = sorted_emotions[0][0] if sorted_emotions[0][1] > 0 else "Neutral"
    secondary = sorted_emotions[1][0] if sorted_emotions[1][1] > 0 else "None"

    return primary, secondary, detected_words

# REFLECTION LOGIC

def detect_themes(primary):
    theme_map={
        "Anger":"Boundaries / Justice",
        "Fear":"Safety / Uncertainty",
        "Joy":"Achievement / Fulfillment",
        "Sadness":"Loss / Reflection",
        "Surprise":"Unexpected Change",
        "Love":"Connection / Intimacy",
        "Shame":"Self-Reflection",
        "Disgust":"Personal Boundaries"
    }
    return theme_map.get(primary, "General Reflection")

def generate_reflection(primary, secondary, theme):
    responses={
        "Joy":"It sounds like you're experiencing a moment of happiness or fulfillment.",
        "Sadness":"There seems to be a sense of heaviness or reflection present.",
        "Fear":"Your words suggest uncertainty or tension.",
        "Anger":"There may be frustration or injustice in what you're describing.",
        "Love":"Your writing carries warmth and connection.",
        "Surprise":"Something unexpected seems to have caught your attention.",
        "Shame":"It sounds like you're reflecting deeply on yourself.",
        "Disgust":"There seems to be strong discomfort in what you're describing.",
        "Neutral":"You seem to be in a calm, observant state of mind."
    }
    
    primary_text = responses.get(primary, "Thank you for sharing your thoughts.")
    
    if secondary != "None" and secondary != primary:
        combined = f"{primary_text} There are also traces of {secondary.lower()} mixed in."
    else:
        combined = primary_text

    # Question removed as requested
    return f"{combined}\n\n**Theme:** {theme}"

#data loading

def load_data():
    try:
        df=pd.read_csv("journal_data.csv")
    except:
        df=pd.DataFrame(columns=[
        "date","user","entry","primary_emotion",
        "secondary_emotion","theme","mood_score"
        ])
    return df

def save_data(df):
    df.to_csv("journal_data.csv",index=False)

df=load_data()

# WRITE JOURNAL + QUICK MOOD


if st.session_state.page=="journal":

    st.markdown('<div class="glass-card">',unsafe_allow_html=True)
    
    selected_date=st.date_input("Journal Date",value=datetime.date.today())

    # --- NEW QUICK MOOD LOGGING ---
    st.subheader("Quick Mood Log")
    mood_options = {
        "😊 Happy": 2,
        "😌 Calm": 1,
        "😐 Neutral": 0,
        "😨 Anxious": -1,
        "😔 Sad": -2,
        "😡 Angry": -2,
        "😴 Tired": -1
    }
    selected_mood_label = st.selectbox("How are you feeling right now?", list(mood_options.keys()))
    
    if st.button("Save Mood Only"):
        new_mood_entry = {
            "date": selected_date,
            "user": st.session_state.username,
            "entry": f"Quick Log: {selected_mood_label}",
            "primary_emotion": selected_mood_label.split()[-1],
            "secondary_emotion": "None",
            "theme": "Quick Check-in",
            "mood_score": mood_options[selected_mood_label]
        }
        df = pd.concat([df, pd.DataFrame([new_mood_entry])], ignore_index=True)
        save_data(df)
        st.success(f"Mood logged as {selected_mood_label}!")

    st.divider()

    # --- JOURNAL ENTRY SECTION ---
    prompts=[
    "How are you feeling today?", "What moment from today stayed with you the most?",
    "What thoughts have been repeating in your mind lately?", "What made you smile today?",
    "What challenged you emotionally today?", "What are you grateful for today?",
    "What emotion stayed with you the longest today?", "Is there something you wish had gone differently today?",
    "What surprised you today?", "What are you learning about yourself lately?"
    ]
    prompt=random.choice(prompts)
    entry=st.text_area("Write your thoughts", height=200, placeholder=prompt)

    if st.button("Generate Reflection"):
        primary, secondary, detected_words = analyze_emotions(entry)
        theme = detect_themes(primary)
        reflection = generate_reflection(primary, secondary, theme)
        score = mood_score_map.get(primary, 0)

        new_entry={
        "date":selected_date,
        "user":st.session_state.username,
        "entry":entry,
        "primary_emotion":primary,
        "secondary_emotion":secondary,
        "theme":theme,
        "mood_score":score
        }

        df=pd.concat([df,pd.DataFrame([new_entry])],ignore_index=True)
        save_data(df)

        st.subheader("Emotion Analysis")
        st.write("Primary Emotion:", primary)
        st.write("Secondary Emotion:", secondary)
        st.write("Keywords detected:", detected_words)

        st.subheader("Reflection")
        st.markdown(f"<div class='glass-card'>{reflection}</div>",unsafe_allow_html=True)

    st.markdown('</div>',unsafe_allow_html=True)


# DASHBOARD 

elif st.session_state.page=="dashboard":

    user_df=df[df["user"]==st.session_state.username]

    if len(user_df)==0:
        st.write("No entries yet.")

    else:
        # --- MOOD JOURNEY GRAPH (Full Width) ---
        trend=user_df.groupby("date")["mood_score"].mean().reset_index()

        fig=px.line(trend,x="date",y="mood_score",markers=True)

        fig.update_traces(
            line=dict(color="#6366F1",width=4),
            marker=dict(size=12,color="#A78BFA")
        )

        fig.update_layout(
            plot_bgcolor="#faf5ff",
            paper_bgcolor="#faf5ff",
            hovermode="x unified"
        )

        st.markdown('<div class="glass-card">',unsafe_allow_html=True)
        st.subheader("Mood Journey")
        st.plotly_chart(fig,use_container_width=True)
        st.markdown('</div>',unsafe_allow_html=True)

        # --- WORD CLOUD (Full Width, Underneath) ---
        text=" ".join(user_df["entry"].astype(str))

        if text.strip():
            wc=WordCloud(
                width=800,
                height=400,
                background_color="#f3e8ff",
                colormap="Purples",
                max_words=120,
                min_font_size=8
            ).generate(text)

            fig_wc,ax=plt.subplots()
            ax.imshow(wc)
            ax.axis("off")

            st.markdown('<div class="glass-card">',unsafe_allow_html=True)
            st.subheader("Emotional Word Cloud")
            st.pyplot(fig_wc)
            st.markdown('</div>',unsafe_allow_html=True)

        # --- MOOD GARDEN (Remains at bottom) ---
        st.subheader("Mood Garden 🌱")

        garden=[]
        for score in user_df["mood_score"]:
            if score>=2: garden.append("🌻")
            elif score==1: garden.append("🌼")
            elif score==0: garden.append("🌿")
            elif score==-1: garden.append("🌷")
            else: garden.append("🍂")

        html='<div class="garden-container">'
        for plant in garden:
            html+=f'<div class="garden-item">{plant}</div>'
        html+='</div>'

        st.markdown(html,unsafe_allow_html=True)
        st.markdown('<div class="grass">🌱🌱🌱🌱🌱🌱🌱🌱🌱🌱🌱🌱🌱🌱🌱🌱</div>',unsafe_allow_html=True)