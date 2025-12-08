import streamlit as st
import sys
import os
from dotenv import load_dotenv
import datetime
import pytz
import extra_streamlit_components as stx


load_dotenv()

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import backend modules
from backend import parser,chunker, embedder, vectordb, rag_pipeline, summarizer, comparator, auth, chat_service, risk_analyzer, contract_generator, clause_extractor
from backend.config import UPLOAD_DIR

# Page Config
st.set_page_config(page_title="Smart Legal Document Analysis", layout="wide", page_icon="⚖️")

# Custom CSS for fixed chat input and backgrounds
st.markdown("""
<style>
    /* Frosted glass effect for cards */
    .element-container {
        backdrop-filter: blur(5px);
    }
    
    /* Fix login/register page layout */
    .main .block-container {
        max-width: 100%;
        padding: 1rem;
    }
    
    /* Top Right Header (Date/Time + User) */
    .header-container {
        position: fixed;
        top: 5px;
        right: 5px;
        z-index: 99999;
        display: flex;
        align-items: center;
        gap: 15px;
        background-color: rgba(255, 255, 255, 0.95); /* High opacity for visibility */
        # padding: 8px 15px;
        border-radius: 8px;
        # box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        font-family: 'Segoe UI', sans-serif;
        border: 1px solid #eee;
    }
    
    .header-item {
        display: flex;
        flex-direction: column;
        align-items: flex-end;
        line-height: 1.2;
        color: #333;
        font-weight: 500;
    }
    
    .user-profile {
        display: flex;
        align-items: center;
        gap: 8px;
        padding-left: 15px;
        border-left: 1px solid #ddd;
    }
    
    .user-avatar {
        width: 35px;
        height: 35px;
        border-radius: 50%;
        object-fit: cover;
        border: 2px solid #4CAF50;
    }
    
    .user-name {
        font-weight: bold;
        color: #2C3E50;
    }
</style>
""", unsafe_allow_html=True)


def display_header(username):
    ist = pytz.timezone('Asia/Kolkata')
    now = datetime.datetime.now(ist)
    date_str = now.strftime("%d/%b/%Y")
    time_str = now.strftime("%I:%M %p IST")
    
    # Get icon path (convert to base64 or serve via static if needed, but simple path works for local streamlit)
    # For Streamlit local, we can't easily reference local files in HTML <img> tags without base64.
    # So we'll use a simple approach or just rely on text if image fails, but let's try to load it.
    
    import base64
    icon_path = os.path.join(os.path.dirname(__file__), "assets", "user_icon.png")
    img_tag = ""
    if os.path.exists(icon_path):
        with open(icon_path, "rb") as f:
            data = f.read()
            encoded = base64.b64encode(data).decode()
            img_tag = f'<img src="data:image/png;base64,{encoded}" class="user-avatar">'
    else:
        img_tag = '<div style="font-size:24px;">👤</div>'

    st.markdown(f"""
        <div class="header-container">
            <div class="header-item">
                <div style="font-size: 0.9em; color: #666;">📅 {date_str}</div>
                <div style="font-size: 1.1em; color: #000; font-weight: bold;">⏰ {time_str}</div>
            </div>
            <div class="user-profile">
                <div class="user-name">{username}</div>
                {img_tag}
            </div>
        </div>
    """, unsafe_allow_html=True)

# Cookie Manager
def get_manager():
    import extra_streamlit_components as stx
    return stx.CookieManager(key="cookie_manager_main")

cookie_manager = get_manager()

# Initialize Session State
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "username" not in st.session_state:
    st.session_state.username = None
if "current_chat_id" not in st.session_state:
    st.session_state.current_chat_id = None

# Check for persistent login via cookies
if not st.session_state.authenticated:
    try:
        user_cookie = cookie_manager.get(cookie="logged_in_user")
        if user_cookie:
            st.session_state.authenticated = True
            st.session_state.username = user_cookie
    except Exception as e:
        pass

def main_app():
    # Sidebar for Chat History and Config
    with st.sidebar:
        st.title("💬 Your Chats")
        
        if st.button("➕ New Chat", use_container_width=True):
            st.session_state.current_chat_id = None
            st.rerun()
            
        st.markdown("---")
        
        # Load user chats
        user_chats = chat_service.get_user_chats(st.session_state.username)
        for chat in user_chats:
            col1, col2 = st.columns([0.8, 0.2])
            with col1:
                if st.button(f"📄 {chat['title']}", key=chat['id'], use_container_width=True):
                    st.session_state.current_chat_id = chat['id']
                    st.rerun()
            with col2:
                if st.button("🗑️", key=f"del_{chat['id']}", help="Delete chat"):
                    chat_service.delete_chat(chat['id'])
                    if st.session_state.current_chat_id == chat['id']:
                        st.session_state.current_chat_id = None
                    st.rerun()
                
        st.markdown("---")
        st.markdown("---")
        
        st.markdown("---")
        st.markdown("---")
        
        if st.button("Logout", key="logout_btn"):
            # Delete cookie
            cookie_manager.delete("logged_in_user")
            # Clear session state
            st.session_state.authenticated = False
            st.session_state.username = None
            st.session_state.current_chat_id = None
            # Do not rerun immediately, let the component trigger the update
            
    st.title("⚖️ Smart Legal Document Analysis Platform")
    
    # Display Header (Date/Time + User)
    display_header(st.session_state.username)

    # Main Tabs
    tabs = st.tabs(["📂 Upload & Index","💬 Chatbot", "📝 Clause Extraction & Summary", "⚖️ Contract Compare", "⚠️ Risk Analysis", "✍️ Draft Contract"])

    # ------------------------ TAB 1: Legal Q&A (Chat Interface) ------------------------
    with tabs[1]:
        st.header("Chatbot")
        
        # Display Chat History
        if st.session_state.current_chat_id:
            messages = chat_service.get_chat_messages(st.session_state.current_chat_id)
            for idx, msg in enumerate(messages):
                with st.chat_message(msg['role']):
                    if msg['role'] == 'assistant':
                        col1, col2 = st.columns([0.95, 0.05])
                        with col1:
                            st.write(msg['content'])
                        with col2:
                            # Copy button with unique key
                            copy_key = f"copy_{st.session_state.current_chat_id}_{idx}"
                            if st.button("⎘", key=copy_key, help="Copy to clipboard"):
                                # Use pyperclip alternative - write to clipboard via JS
                                st.components.v1.html(
                                    f"""
                                    <script>
                                    const text = {repr(msg['content'])};
                                    navigator.clipboard.writeText(text).then(function() {{
                                        console.log('Copied successfully');
                                    }}, function(err) {{
                                        console.error('Could not copy text: ', err);
                                    }});
                                    </script>
                                    """,
                                    height=0,
                                )
                                st.toast("✅ Copied!", icon="✅")
                    else:
                        st.write(msg['content'])
        else:
            st.info("Start a new chat or select one from the sidebar.")

        # Chat Input
        if query := st.chat_input("Ask a legal question..."):
            # Create new chat if none selected
            if not st.session_state.current_chat_id:
                title = query[:30] + "..." if len(query) > 30 else query
                chat_id = chat_service.create_chat(st.session_state.username, title)
                st.session_state.current_chat_id = chat_id
                   
            
            # Display user message immediately
            with st.chat_message("user"):
                st.write(query)
            
            # Save user message
            chat_service.add_message(st.session_state.current_chat_id, "user", query)
            
            # Get AI Response
            with st.spinner("Analyzing documents..."):
                try:
                    # Get history for context
                    history = chat_service.get_chat_messages(st.session_state.current_chat_id)
                    answer = rag_pipeline.get_answer(query, chat_history=history)
                    
                    # Display AI response
                    with st.chat_message("assistant"):
                        col1, col2 = st.columns([0.95, 0.05])
                        with col1:
                            st.write(answer)
                        with col2:
                            # Copy button for new response
                            if st.button("⎘", key="copy_latest", help="Copy to clipboard"):
                                # Use components.html for reliable clipboard access
                                st.components.v1.html(
                                    f"""
                                    <script>
                                    const text = {repr(answer)};
                                    navigator.clipboard.writeText(text).then(function() {{
                                        console.log('Copied successfully');
                                    }}, function(err) {{
                                        console.error('Could not copy text: ', err);
                                    }});
                                    </script>
                                    """,
                                    height=0,
                                )
                                st.toast("✅ Copied!", icon="✅")
                    
                    # Save AI response
                    chat_service.add_message(st.session_state.current_chat_id, "assistant", answer)
                    
                except Exception as e:
                    st.error(f"Error generating answer: {e}")

    # ------------------------ TAB 2: Upload ------------------------
    with tabs[0]:
        st.header("Upload Legal Document")
        st.markdown("Upload a PDF or DOCX file to index it for search and Q&A.")
        
        file = st.file_uploader("Choose a file", type=["pdf", "docx"])

        if file:
            path = os.path.join(UPLOAD_DIR, file.name)
            with open(path, "wb") as f:
                f.write(file.read())

            st.success(f"File '{file.name}' uploaded successfully.")
            
            if st.button("Process Document"):
                with st.spinner("Extracting text..."):
                    try:
                        text = parser.extract_text(path)
                        
                        
                        with st.spinner("Chunking and Embedding..."):
                            chunks = chunker.split_into_clauses(text)
                            embeddings = embedder.embed_text(chunks)
                            
                            metadata = [{"filename": file.name, "source": "upload"} for _ in chunks]
                            vectordb.add_documents(chunks, embeddings, metadata)
                            
                        st.success(f"Successfully indexed {len(chunks)} clauses into the vector database!")
                        
                        # Quick Analysis
                        with st.spinner("Generating document analysis..."):
                            overview = summarizer.summarize_document(text)
                            st.markdown("---")
                            st.subheader("📄 Document Analysis")
                            st.info(overview)
                            
                    except Exception as e:
                        st.error(f"Error : Invalid document uploaded")

    # ------------------------ TAB 3: Clause Extraction & Summary ------------------------
    with tabs[2]:
        st.header("📝 Clause Extraction & Summary")
        st.markdown("Extract specific clauses from contracts or summarize legal text.")
        
        # Helper to get files
        uploaded_files = [f for f in os.listdir(UPLOAD_DIR) if f.endswith(('.pdf', '.docx'))]
        
        mode = st.radio("Select Mode", ["Extract Clause", "Summarize Text"], horizontal=True)
        
        if mode == "Extract Clause":
            input_method = st.radio("Input Method", ["Paste Text", "Select Uploaded File"], horizontal=True, key="extract_method")
            
            extract_text_input = ""
            if input_method == "Paste Text":
                extract_text_input = st.text_area("Paste Full Contract Text:", height=200, key="extract_input")
            else:
                if uploaded_files:
                    selected_file = st.selectbox("Select File", uploaded_files, key="extract_file")
                    if selected_file:
                        file_path = os.path.join(UPLOAD_DIR, selected_file)
                        extract_text_input = parser.extract_text(file_path)
                        st.info(f"Loaded {len(extract_text_input)} characters from {selected_file}")
                else:
                    st.warning("No uploaded files found. Please upload a document in the 'Upload & Index' tab.")

            clause_type = st.selectbox("Select Clause to Extract", 
                ["Termination", "Indemnity", "Confidentiality", "Payment Terms", "Liability", "Governing Law", "Force Majeure", "Custom"])
            
            if clause_type == "Custom":
                clause_type = st.text_input("Enter Custom Clause Name")
            
            if st.button("Extract Clause"):
                if extract_text_input:
                    with st.spinner(f"Extracting {clause_type} clause..."):
                        try:
                            extracted = clause_extractor.extract_clause(extract_text_input, clause_type)
                            st.subheader(f"📄 Extracted {clause_type} Clause")
                            st.info(extracted)
                            
                            # Copy button
                            if st.button("⎘ Copy Extracted Text"):
                                st.components.v1.html(
                                    f"""
                                    <script>
                                    navigator.clipboard.writeText({repr(extracted)});
                                    </script>
                                    """,
                                    height=0
                                )
                                st.toast("Copied to clipboard!")
                        except Exception as e:
                            st.error(f"Error extracting clause: {e}")
                else:
                    st.warning("Please provide contract text.")
                    
        else: # Summarize Mode
            input_method = st.radio("Input Method", ["Paste Text", "Select Uploaded File"], horizontal=True, key="summ_method")
            
            text = ""
            if input_method == "Paste Text":
                text = st.text_area("Paste Legal Clause for Summary:", height=200, key="summ_input")
            else:
                if uploaded_files:
                    selected_file = st.selectbox("Select File", uploaded_files, key="summ_file")
                    if selected_file:
                        file_path = os.path.join(UPLOAD_DIR, selected_file)
                        text = parser.extract_text(file_path)
                        st.info(f"Loaded {len(text)} characters from {selected_file}")
                else:
                    st.warning("No uploaded files found.")

            if st.button("Summarize"):
                if text:
                    with st.spinner("Summarizing..."):
                        try:
                            summary = summarizer.summarize_clause(text)
                            st.markdown("### Summary")
                            st.write(summary)
                        except Exception as e:
                            st.error(f"Error summarizing: {e}")
                else:
                    st.warning("Please provide text.")

    # ------------------------ TAB 4: Contract Compare ------------------------
    with tabs[3]:
        st.header("Compare Two Contracts")
        
        uploaded_files = [f for f in os.listdir(UPLOAD_DIR) if f.endswith(('.pdf', '.docx'))]
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Contract A")
            method_a = st.radio("Input A", ["Paste Text", "Select File"], horizontal=True, key="comp_a_method")
            c1 = ""
            if method_a == "Paste Text":
                c1 = st.text_area("Paste Contract A", height=300, key="comp_a_text")
            else:
                if uploaded_files:
                    file_a = st.selectbox("Select File A", uploaded_files, key="comp_a_file")
                    if file_a:
                        c1 = parser.extract_text(os.path.join(UPLOAD_DIR, file_a))
                        st.success(f"Loaded {file_a}")
                else:
                    st.warning("No files uploaded.")

        with col2:
            st.subheader("Contract B")
            method_b = st.radio("Input B", ["Paste Text", "Select File"], horizontal=True, key="comp_b_method")
            c2 = ""
            if method_b == "Paste Text":
                c2 = st.text_area("Paste Contract B", height=300, key="comp_b_text")
            else:
                if uploaded_files:
                    file_b = st.selectbox("Select File B", uploaded_files, key="comp_b_file")
                    if file_b:
                        c2 = parser.extract_text(os.path.join(UPLOAD_DIR, file_b))
                        st.success(f"Loaded {file_b}")
                else:
                    st.warning("No files uploaded.")

        if st.button("Compare Contracts"):
            if c1 and c2:
                with st.spinner("Comparing..."):
                    try:
                        comparison = comparator.compare_contracts(c1, c2)
                        st.markdown("### Comparison Analysis")
                        st.write(comparison)
                    except Exception as e:
                        st.error(f"Error comparing: {e}")
            else:
                st.warning("Please provide text for both contracts.")

    # ------------------------ TAB 5: Risk Analysis ------------------------
    with tabs[4]:
        st.header("⚠️ Contract Risk Analysis")
        st.markdown("Identify high-risk clauses and get AI-driven negotiation tips.")
        
        uploaded_files = [f for f in os.listdir(UPLOAD_DIR) if f.endswith(('.pdf', '.docx'))]
        input_method = st.radio("Input Method", ["Paste Text", "Select Uploaded File"], horizontal=True, key="risk_method")
        
        risk_text = ""
        if input_method == "Paste Text":
            risk_text = st.text_area("Paste Contract Text for Risk Analysis", height=300, placeholder="Paste the full contract or specific clauses here...")
        else:
            if uploaded_files:
                selected_file = st.selectbox("Select File for Risk Analysis", uploaded_files, key="risk_file")
                if selected_file:
                    file_path = os.path.join(UPLOAD_DIR, selected_file)
                    risk_text = parser.extract_text(file_path)
                    st.info(f"Loaded {len(risk_text)} characters from {selected_file}")
                    with st.expander("View Extracted Text"):
                        st.text(risk_text[:1000] + "...")
            else:
                st.warning("No uploaded files found.")
        
        if st.button("Analyze Risks", type="primary"):
            if risk_text:
                with st.spinner("Analyzing contract risks..."):
                    try:
                        analysis = risk_analyzer.analyze_risk(risk_text)
                        
                        # Display Overall Score
                        score = analysis.get("overall_score", 0)
                        risk_level = analysis.get("risk_level", "Unknown")
                        
                        col1, col2 = st.columns([1, 3])
                        with col1:
                            st.metric("Risk Score", f"{score}/100", delta=risk_level, delta_color="inverse")
                        with col2:
                            if score < 30:
                                st.success("✅ Low Risk: This contract appears relatively safe.")
                            elif score < 70:
                                st.warning("⚠️ Medium Risk: Proceed with caution. Review flagged clauses.")
                            else:
                                st.error("🚨 High Risk: Significant issues detected. Negotiation recommended.")
                        
                        st.markdown("---")
                        st.subheader("🚩 Risky Clauses & Negotiation Playbook")
                        
                        for item in analysis.get("risky_clauses", []):
                            with st.expander(f"🔴 {item.get('clause_topic', 'Risk Item')}"):
                                st.markdown(f"**Original Clause:**\n> *{item.get('original_text', 'N/A')}*")
                                st.markdown(f"**⚠️ Why it's Risky:**\n{item.get('risk_reason', 'N/A')}")
                                st.markdown(f"**🛡️ Negotiation Tip:**\n{item.get('negotiation_tip', 'N/A')}")
                                
                                st.markdown("**✅ Better Version:**")
                                better_version = item.get('better_version', 'N/A')
                                st.code(better_version, language="text")
                                
                                # Copy button for better version
                                if st.button("⎘ Copy Clause", key=f"copy_risk_{item.get('clause_topic')}"):
                                    st.components.v1.html(
                                        f"""
                                        <script>
                                        navigator.clipboard.writeText({repr(better_version)});
                                        </script>
                                        """,
                                        height=0
                                    )
                                    st.toast("Copied to clipboard!")
                                    
                    except Exception as e:
                        st.error(f"Error analyzing risks: {e}")
            else:
                st.warning("Please provide contract text.")

    # ------------------------ TAB 6: Contract Generator ------------------------
    with tabs[5]:
        st.header("✍️ AI Contract Drafter")
        st.markdown("Generate professional legal agreements in seconds.")
        
        col1, col2 = st.columns([1, 1])
        with col1:
            contract_type = st.text_input("Contract Type", placeholder="e.g., Freelance Agreement, NDA, Lease")
        with col2:
            party_names = st.text_input("Parties Involved", placeholder="e.g., John Doe (Client) and Jane Smith (Freelancer)")
            
        key_details = st.text_area("Key Details & Requirements", height=150, placeholder="e.g., Payment terms: 50% upfront, Timeline: 2 weeks, Scope: Web Development...")
        
        if st.button("Generate Contract", type="primary"):
            if contract_type and key_details:
                with st.spinner("Drafting your contract..."):
                    try:
                        # Combine inputs for the backend
                        full_details = f"Parties: {party_names}\nDetails: {key_details}"
                        draft = contract_generator.generate_contract(contract_type, full_details)
                        
                        st.subheader("📄 Drafted Contract")
                        st.text_area("Generated Text (Editable)", value=draft, height=600)
                        
                        st.download_button(
                            label="⬇️ Download Contract",
                            data=draft,
                            file_name=f"{contract_type.replace(' ', '_')}_Draft.txt",
                            mime="text/plain"
                        )
                    except Exception as e:
                        st.error(f"Error generating contract: {e}")
            else:
                st.warning("Please provide at least a Contract Type and Key Details.")

def login_page():

    st.markdown("""
        <style>
            .login-card {
                background: white;
                padding: 2rem 2.5rem;
                border-radius: 12px;
                width: 100%;
                max-width: 420px;
            }
        </style>
    """, unsafe_allow_html=True)

    _, col, _ = st.columns([1,2,1])

    with col:
        st.markdown('<div class="login-card">', unsafe_allow_html=True)

        st.markdown("<h1 style='text-align: center; color: #2C3E50;'>Smart Legal Document Analysis</h1>", unsafe_allow_html=True)
        st.markdown("<h3 style='text-align: center;'>🔐 Login</h3>", unsafe_allow_html=True)
        st.markdown("---")
        
        username = st.text_input("Username", placeholder="Enter your username")
        password = st.text_input("Password", type="password", placeholder="Enter your password")

        if st.button("Login", use_container_width=True, type="primary"):
            if auth.authenticate_user(username, password):
                st.session_state.authenticated = True
                st.session_state.username = username
                # Set cookie for 30 days (30 * 24 * 60 * 60 seconds)
                cookie_manager.set("logged_in_user", username, max_age=30*24*60*60)
                st.success("Login successful!")
                # Do not rerun immediately, let the component trigger the update
            else:
                st.error("Invalid username or password")

        st.write("")
        st.write("Don't have an account?")
        
        if st.button("Create Account", use_container_width=True):
            st.session_state.page = "Register"
            st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)


def register_page():

    st.markdown("""
        <style>
            .register-card {
                background: white;
                padding: 2rem 2.5rem;
                border-radius: 12px;
                width: 100%;
                max-width: 420px;
            }
        </style>
    """, unsafe_allow_html=True)

    _, col, _ = st.columns([1,2,1])

    with col:
        st.markdown('<div class="register-card">', unsafe_allow_html=True)

        st.markdown("<h1 style='text-align: center; color: #2C3E50;'>Smart Legal Document Analysis</h1>", unsafe_allow_html=True)
        st.markdown("<h3 style='text-align: center;'>📝 Register</h3>", unsafe_allow_html=True)
        st.write("Create your account")
        st.markdown("---")

        new_user = st.text_input("Username", placeholder="Choose a username")
        new_pass = st.text_input("Password", type="password", placeholder="Create a password")
        confirm = st.text_input("Confirm Password", type="password", placeholder="Confirm your password")

        if st.button("Register", use_container_width=True, type="primary"):
            if new_pass != confirm:
                st.error("Passwords do not match")
            elif auth.register_user(new_user, new_pass):
                st.success("Registration successful! Please login.")
            else:
                st.error("Username already exists")

        st.write("")
        st.write("Already have an account?")

        if st.button("Back to Login", use_container_width=True):
            st.session_state.page = "Login"
            st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)


# PAGE ROUTER
if "page" not in st.session_state:
    st.session_state.page = "Login"

if st.session_state.get("authenticated", False):
    main_app()
else:
    st.markdown("""
        <style>
            [data-testid="stSidebar"] {
                display: none;
            }
        </style>
    """, unsafe_allow_html=True)

    if st.session_state.page == "Login":
        login_page()
    else:
        register_page()
