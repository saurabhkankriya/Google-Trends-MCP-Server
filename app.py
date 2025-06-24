from pytrends.request import TrendReq
from typing import List, Dict, Union
import gradio as gr
import pandas as pd

# Predefined time ranges
TIME_RANGES = {
    "Past hour": "now 1-H",
    "Past 4 hours": "now 4-H",
    "Past day": "now 1-d",
    "Past 7 days": "now 7-d",
    "Past 30 days": "today 1-m",
    "Past 90 days": "today 3-m",
    "Past 12 months": "today 12-m",
    "Past 5 years": "today 5-y",
}

# Some common geo locations
GEO_LOCATIONS = {
    "Worldwide": "",
    "United States": "US",
    "United Kingdom": "GB",
    "India": "IN",
    "Canada": "CA",
    "Australia": "AU",
    "Germany": "DE",
    "France": "FR",
    "Japan": "JP",
    "Brazil": "BR",
}

def fetch_interest_over_time(
        keywords: List[str],
        timeframe: str = "today 12-m",
        geo: str = "") -> List[Dict]:
    """
    Get interest over time for up to five keywords.
    
    Args:
        keywords: List of keywords to search for
        timeframe: Time range for the data
        geo: Geographic location (country code)
    
    Returns:
        List of dictionaries containing the trend data
    """
    try:
        tr = TrendReq(hl="en-US", tz=330)  # 330 = Asia/Kolkata
        tr.build_payload(keywords, timeframe=timeframe, geo=geo)
        df = tr.interest_over_time()
        if df is None or df.empty:
            return {"error": "No data available for the given parameters."}
        df = df.reset_index()
        df.rename(columns={"date": "week"}, inplace=True)
        df.drop(columns=["isPartial"], inplace=True, errors="ignore")
        return df.to_dict(orient="records")
    except Exception as e:
        return {"error": f"An error occurred: {str(e)}"}

def google_trends(query: str, time_range: str, location: str) -> Union[Dict, List[Dict]]:
    """
    Process Google Trends request with the given parameters.
    
    Args:
        query: Comma-separated keywords
        time_range: Selected time range
        location: Selected geographic location
    """
    kw_list = [k.strip() for k in query.split(",") if k.strip()]
    
    if not kw_list:
        return {"error": "Please provide at least one valid keyword."}
    if len(kw_list) > 5:
        return {"error": "Google Trends allows a maximum of 5 keywords per request. Please reduce the number of keywords."}
    
    timeframe = TIME_RANGES[time_range]
    geo = GEO_LOCATIONS[location]
    
    return fetch_interest_over_time(kw_list, timeframe, geo)

# Create the Gradio interface
demo = gr.Interface(
    fn=google_trends,
    inputs=[
        gr.Textbox(
            label="Keywords (comma-separated)", 
            placeholder="Enter up to 5 keywords separated by commas, e.g., python, javascript, rust"
        ),
        gr.Dropdown(
            choices=list(TIME_RANGES.keys()),
            value="Past 12 months",
            label="Time Range"
        ),
        gr.Dropdown(
            choices=list(GEO_LOCATIONS.keys()),
            value="Worldwide",
            label="Location"
        )
    ],
    outputs=gr.JSON(label="Trend Data"),
    title="Google Trends Explorer",
    description="Explore search trends across different regions and time periods. Enter up to 5 keywords separated by commas.",
    examples=[
        ["artificial intelligence, machine learning", "Past 90 days", "Worldwide"],
        ["bitcoin, ethereum, dogecoin", "Past 12 months", "United States"],
        ["python, javascript, java", "Past 30 days", "India"]
    ]
)

# Launch the MCP server
demo.launch(mcp_server=True)
