# app.py
import streamlit as st

st.set_page_config(
    page_title="Premier League Narrative Visualization",
    layout="wide"
)

st.title("Premier League Performance Analysis (2023–2025)")

st.markdown(
"""
This interactive visualization explores patterns in **English Premier League team performance
across the 2023–24 and 2024–25 seasons**.

Using match-level data from two full seasons, the goal of this project is to understand how
team success emerges from different components of play. Rather than focusing only on final
league standings, the visualizations break performance into several dimensions including:

- **Seasonal performance trends**
- **Match-by-match attacking output**
- **Home vs away advantages**
- **Goal-scoring variability**
- **Referee tendencies and match discipline**

Together these views help reveal how team performance evolves over time and how different
factors contribute to success during a season.
"""
)

st.divider()

st.header("Research Questions")

st.markdown(
"""
The visualizations explore several guiding questions:

**1. How consistent are team performances across seasons?**  
Do top teams maintain dominance year to year, or do rankings fluctuate?

**2. How do attacking statistics evolve throughout a season?**  
Does goal scoring increase or decline as teams progress through matchweeks?

**3. How large is the home-field advantage?**  
Do teams systematically perform better when playing at home?

**4. What matches produce unusually high or low scoring outcomes?**

**5. Do referees differ in how strictly they officiate matches?**
"""
)

st.divider()

st.header("How to Use This Visualization")

st.markdown(
"""
This application combines **interactive charts and narrative explanation**.

Many charts allow interaction through:

- **Dropdown menus** to change the metric displayed
- **Clickable points** to highlight specific teams
- **Tooltips** that reveal detailed match statistics
- **Linked views** where selections update other charts

These interactions allow readers to explore both the **overall story of league performance**
and the **details behind individual teams or matches**.
"""
)

st.divider()

st.info(
"""
Use the **sidebar navigation** to explore the project:

• **Explore** – Interactive visualizations from the analysis  
• **Methods** – Data sources and transformation steps
"""
)
