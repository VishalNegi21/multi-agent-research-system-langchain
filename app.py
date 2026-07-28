import streamlit as st
from src.pipelines.pipelines import research_pipeline



# Page Configuration

st.set_page_config(
    page_title="Multi Agent Research System",
    page_icon="🤖",
    layout="wide"
)


# Header

st.title("🤖 Multi Agent Research System")

st.markdown(
    """
    This application uses:

    - 🔎 **Search Agent** → Finds reliable web sources
    - 🌐 **Reader Agent** → Extracts useful information from URLs
    - ✍️ **Writer Chain** → Creates research report
    - 🧐 **Critic Chain** → Reviews and improves quality

    Built using LangChain + LLM + Tavily + BeautifulSoup
    """
)


# Sidebar

with st.sidebar:

    st.header("About Project")

    st.write(
        """
        A multi-agent research pipeline that:
        
        1. Searches the internet
        2. Scrapes relevant information
        3. Generates a structured report
        4. Critiques the generated report
        """
    )

    st.divider()

    st.write("Tech Stack")

    st.code(
        """
LangChain
LangGraph Agents
Tavily Search
BeautifulSoup
Gemini
Streamlit
        """
    )

# User Input

topic = st.text_input(
    "Enter Research Topic",
    placeholder="Example: Impact of AI on healthcare in 2026"
)


run_button = st.button(
    "🚀 Start Research",
    type="primary"
)


# Run Pipeline

if run_button:

    if not topic.strip():

        st.warning("Please enter a topic first.")

    else:

        with st.spinner("Agents are working... This may take some time."):

            try:

                result = research_pipeline(topic)


                st.success("Research Completed Successfully 🎉")


                # -----------------------------
                # Search Results
                # -----------------------------

                with st.expander("🔎 Search Agent Output"):

                    st.write(
                        result.get(
                            "search_result",
                            "No search result found"
                        )
                    )


                # -----------------------------
                # Scraped Content
                # -----------------------------

                with st.expander("🌐 Reader Agent Output"):

                    st.write(
                        result.get(
                            "scraped_content",
                            "No scraped content found"
                        )
                    )


              
                # Final Report
             

                st.subheader("📄 Final Research Report")

                report = result.get(
                    "report",
                    "No report generated"
                )


                st.markdown(report)


               
                # Critic Feedback
              

                with st.expander("🧐 Critic Feedback"):

                    st.write(
                        result.get(
                            "feedback",
                            "No feedback generated"
                        )
                    )

                # Download Report
                
                st.download_button(
                    label="⬇️ Download Report",
                    data=report,
                    file_name="research_report.md",
                    mime="text/markdown"
                )


            except Exception as e:

                st.error(
                    f"Something went wrong:\n\n{e}"
                )