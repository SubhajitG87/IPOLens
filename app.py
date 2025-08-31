import streamlit as st
import pandas as pd
from datetime import datetime
from ipolens.data_fetcher.calendar import get_ipos
from ipolens.analysis.recommender import analyze_ipos
from ipolens.analysis.analytics import summarize_ipos

# Page configuration
st.set_page_config(
    page_title="IPO Lens - India IPO Tracker",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Header
st.title("🔍 IPO Lens - India IPO Tracker")
st.markdown("*Real-time IPO data from NSE, BSE, and Chittorgarh with intelligent recommendations*")

# Sidebar
st.sidebar.header("Configuration")
source = st.sidebar.selectbox(
    "Select data source", 
    ["all", "nse", "bse", "chittorgarh"],
    help="Choose which exchange(s) to fetch IPO data from"
)

show_analytics = st.sidebar.checkbox("Show Analytics Summary", value=True)
auto_refresh = st.sidebar.checkbox("Auto-refresh data", value=False)

if auto_refresh:
    refresh_interval = st.sidebar.slider("Refresh interval (seconds)", 30, 300, 60)

# Main content
col1, col2 = st.columns([3, 1])

with col2:
    fetch_button = st.button("🔄 Fetch IPOs", type="primary", use_container_width=True)

if fetch_button or auto_refresh:
    with st.spinner("Fetching IPO data..."):
        try:
            ipos = get_ipos(source=source)
            ipos = analyze_ipos(ipos)
            
            if not ipos:
                st.warning("⚠️ No IPO data available from the selected source(s).")
            else:
                # Display metrics
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Total IPOs", len(ipos))
                
                with col2:
                    buy_count = sum(1 for ipo in ipos if ipo.recommendation and "Consider" in ipo.recommendation)
                    st.metric("Recommended", buy_count)
                
                with col3:
                    neutral_count = sum(1 for ipo in ipos if ipo.recommendation and "Neutral" in ipo.recommendation)
                    st.metric("Neutral", neutral_count)
                
                with col4:
                    avoid_count = sum(1 for ipo in ipos if ipo.recommendation and "Avoid" in ipo.recommendation)
                    st.metric("Avoid", avoid_count)
                
                # Display data table
                st.subheader("📊 IPO Data")
                df = pd.DataFrame([ipo.dict() for ipo in ipos])
                
                # Color code recommendations
                def color_recommendations(val):
                    if "Consider" in str(val):
                        return 'background-color: #d4edda; color: #155724'
                    elif "Neutral" in str(val):
                        return 'background-color: #fff3cd; color: #856404'
                    elif "Avoid" in str(val):
                        return 'background-color: #f8d7da; color: #721c24'
                    return ''
                
                styled_df = df.style.applymap(color_recommendations, subset=['recommendation'])
                st.dataframe(styled_df, use_container_width=True)
                
                # Analytics summary
                if show_analytics and ipos:
                    st.subheader("📈 Analytics Summary")
                    summary = summarize_ipos(ipos)
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.json(summary)
                    
                    with col2:
                        # Sector distribution chart
                        if summary.get('by_sector'):
                            sector_data = {sector: data['count'] for sector, data in summary['by_sector'].items()}
                            st.bar_chart(sector_data)
                
                # Export options
                st.subheader("💾 Export Data")
                col1, col2 = st.columns(2)
                
                with col1:
                    csv_data = df.to_csv(index=False)
                    st.download_button(
                        label="📄 Download CSV",
                        data=csv_data,
                        file_name=f"ipo_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
                
                with col2:
                    json_data = df.to_json(orient='records', indent=2)
                    st.download_button(
                        label="📋 Download JSON",
                        data=json_data,
                        file_name=f"ipo_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json"
                    )
                
        except Exception as e:
            st.error(f"❌ Error fetching IPO data: {str(e)}")
            st.info("Please try again or check your internet connection.")

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666;'>
        <p>IPO Lens v1.0.0 | Data sources: NSE, BSE, Chittorgarh</p>
        <p><small>⚠️ This tool is for informational purposes only. Please consult financial advisors before making investment decisions.</small></p>
    </div>
    """, 
    unsafe_allow_html=True
)

# Auto-refresh functionality
if auto_refresh:
    import time
    time.sleep(refresh_interval)
    st.rerun()
