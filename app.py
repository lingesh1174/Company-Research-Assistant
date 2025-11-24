import streamlit as st
from main_agent import MainAgent
import time

st.set_page_config(page_title="Eightfold AI Agent", layout="wide")

st.title("🤖 Eightfold AI – Company Research Assistant")
st.write("Interactive account plan generator — multi-source research, conflict detection, and editable plans.")

# --- Initialize or update plan_text in session state ---
if "plan_text_content" not in st.session_state:
    st.session_state["plan_text_content"] = ""

# Instantiate agent lazily to improve cold starts
if "agent" not in st.session_state:
    try:
        # Note: MainAgent needs to be updated to accept the on_update callback
        st.session_state["agent"] = MainAgent() 
    except Exception as e:
        st.error(f"Error initializing agent: {e}")
        st.stop()

agent = st.session_state["agent"]

# --- CRITICAL PLAN INITIALIZATION LOGIC ---
# This checks if a result exists and forces the session state to adopt the new plan.
result = st.session_state.get("last_result")
if result and result.get("plan") and st.session_state.get("plan_text_content") == "":
    st.session_state["plan_text_content"] = result["plan"]
# --- END CRITICAL PLAN INITIALIZATION LOGIC ---

# Left column: controls & chat
col1, col2 = st.columns([1, 2])
with col1:
    company = st.text_input("Enter company name", value=st.session_state.get("last_company", ""))
    # The 'Chat (step)' mode logic is not fully implemented in the current MainAgent, 
    # so we'll leave this variable for future expansion.
    mode = st.radio("Interaction mode", ["Chat (step)", "Run full report"], index=1) 
    
    if st.button("Start / Continue"):
        if not company.strip():
            st.error("Please enter a valid company name.")
        else:
            st.session_state["last_company"] = company
            st.session_state["progress_logs"] = [] # Clear logs on new run
            
            # CRITICAL FIX 1: Clear the plan_text content before the run starts.
            st.session_state["plan_text_content"] = "" 
            
            # progress area placeholder for the current run status
            progress_text = st.empty()
            progress_logs = st.session_state.get("progress_logs", [])
            
            # Define the update callback function
            def on_update(msg):
                progress_logs.append(msg)
                st.session_state["progress_logs"] = progress_logs
                # ❌ REMOVED: Removed the temporary progress_text update here 
                # to prevent duplicate logging on the screen. The log will update 
                # correctly at the end of the column.
                
            # run
            with st.spinner("Running agent... this may take 20-60s depending on external fetches"):
                # Ensure agent.run handles the on_update callback
                result = agent.run(company, on_update=on_update)
            
            st.session_state["last_result"] = result
            st.success("Research run complete.")
            
            # CRITICAL FIX 2: After a successful run, immediately update the plan_text_content
            st.session_state["plan_text_content"] = result["plan"]
            
            # Update the persistent log display after the run finishes
            progress_text.text("\n".join(st.session_state["progress_logs"][-10:])) 
            st.rerun() # Force rerun to update all components with new session state

    # ✅ FIXED: This is the persistent, intended log display.
    st.markdown("### Progress log")
    logs = st.session_state.get("progress_logs", [])
    st.text("\n".join(logs[-15:]))

    st.markdown("---")
    st.markdown("### Quick actions")
    if st.button("Clear session"):
        for k in list(st.session_state.keys()):
            del st.session_state[k]


with col2:
    result = st.session_state.get("last_result")
    if not result:
        st.info("Run the agent to see results. Try example companies: 'Adobe', 'Zoom', 'Rivian'.")
    else:
        
        # 1. ESSENTIAL OUTPUT: FORMATTED RESEARCH TEXT
        st.subheader("🔍 Company Research Synthesis")
        st.markdown(result.get("research_summary_text", "Could not generate summary text.")) 

        # 2. ESSENTIAL OUTPUT: CONFLICTS
        st.subheader("⚠️ Conflict & Risk Overview")
        st.warning(result.get("conflicts_msg", "No major conflicts detected."))

        # 3. ESSENTIAL OUTPUT: EDITABLE PLAN
        st.subheader("📘 Strategic Account Plan (editable)")
        
        # ❌ REMOVED: Removed the redundant st.markdown() of the plan content.
        # st.markdown(st.session_state["plan_text_content"]) 
        
        st.markdown("---") 

        # ✅ FIXED: The Text Area is now the primary and only display for the editable plan.
        # It correctly pulls its value from the session state variable.
        plan_text_area = st.text_area(
            "Edit plan sections (modify any section header or bullet). Press 'Apply edits' to regenerate the plan and summary using your edits as overrides.", 
            value=st.session_state["plan_text_content"], 
            height=300,
            key="plan_text_widget" 
        )
        # Ensure that any changes made in the text area are immediately written back to the session state.
        st.session_state["plan_text_content"] = plan_text_area 


        col_apply, col_export = st.columns([1,1])
        with col_apply:
            if st.button("Apply edits (regenerate around my edits)"):
                with st.spinner("Regenerating plan and executive summary..."):
                    # This call assumes agent.refine_plan_with_overrides exists and works.
                    refined = agent.refine_plan_with_overrides(
                        company,
                        result.get("conflicts", ""),
                        result.get("research_summary_text", ""),
                        overrides=st.session_state["plan_text_content"]
                    )
                    st.session_state["last_result"]["plan"] = refined["plan"]
                    st.session_state["last_result"]["summary"] = refined["summary"]
                    st.session_state["plan_text_content"] = refined["plan"] 
                    st.success("Plan updated.")

        with col_export:
            content = "\n\n".join([
                f"RESEARCH REPORT:\n{result.get('research_summary_text', '')}",
                f"CONFLICTS LOG:\n{result['conflicts']}",
                f"ACCOUNT PLAN:\n{st.session_state.get('plan_text_content', result['plan'])}",
                f"EXECUTIVE SUMMARY:\n{result['summary']}"
            ])
            st.download_button("Download report (txt)", content, file_name=f"{company}_account_plan.txt")

        st.markdown("---")
        st.subheader("📝 Final Executive Summary")
        st.write(st.session_state.get("last_result", {}).get("summary", ""))

        # 4. SUPPORTING/DEBUG OUTPUTS (HIDDEN IN EXPANDER)
        st.markdown("---")
        with st.expander("Show Detailed Research Sources & Conflict Logs"):
            st.subheader("Raw JSON Research Data (Agent Input/Output)")
            # Note: Assuming result["research"] is a dictionary/object that can be serialized to JSON
            st.json(result["research"]) 

            st.subheader("Raw Source Snippets")
            for s in result["research"].get("raw_sources", []):
                st.write(f"**{s.get('source')}**: {s.get('title', s.get('url', ''))}")
                st.code(s.get('content', 'No content fetched.')[:500])
                if s.get("error"):
                    st.error(f"Source error: {s.get('error')}")

            st.subheader("Full Conflict Log (Verbose)")
            st.code(result.get("conflicts", "")[:4000])
