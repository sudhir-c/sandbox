import streamlit as st
import ollama

st.set_page_config(page_title="Local SLM Chat", page_icon="⚡")
st.title("Sandbox chat")

# 1. Sidebar for Model Selection
# 1. Sidebar for Model Selection (FIXED VERSION)
with st.sidebar:
    st.header("Settings")
    try:
        # Get the list of models
        response = ollama.list()
        
        # FIX: In the latest version, 'models' is a list of objects. 
        # We need to extract the 'model' or 'name' string from each object.
        model_list = [m.get('model', m.get('name')) for m in response.get('models', [])]
        
        if not model_list:
            st.error("No models found in Ollama. Run 'ollama pull qwen3:0.6b' in your terminal.")
            selected_model = "qwen3:0.6b" # Fallback
        else:
            selected_model = st.selectbox("Select Model", model_list)
            
    except Exception as e:
        st.error(f"Could not connect to Ollama: {e}")
        selected_model = "qwen3:0.6b"

    if st.button("Clear Conversation"):
        st.session_state.messages = []
        st.rerun()

# 2. Initialize Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

# 3. Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 4. Handle User Input
if prompt := st.chat_input("Type your message here..."):
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Add to history
    st.session_state.messages.append({"role": "user", "content": prompt})

    # 5. Generate Response from Ollama
    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        full_response = ""
        
        # We use streaming for that cool "typing" effect
        response = ollama.chat(
            model=selected_model,
            messages=st.session_state.messages,
            stream=True,
        )

        for chunk in response:
            content = chunk['message']['content']
            full_response += content
            response_placeholder.markdown(full_response + "▌")
        
        response_placeholder.markdown(full_response)

    # Save assistant response to history
    st.session_state.messages.append({"role": "assistant", "content": full_response})