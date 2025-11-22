import streamlit as st
import google.generativeai as genai
from docx import Document
import io
import time

# Page Configuration
st.set_page_config(
    page_title="Casual Translator (EN > ID)",
    page_icon="😎",
    layout="centered"
)

# Custom CSS for a cleaner look
st.markdown("""
    <style>
    .stButton>button {
        width: 100%;
        background-color: #FF4B4B;
        color: white;
    }
    .stProgress > div > div > div > div {
        background-color: #FF4B4B;
    }
    </style>
    """, unsafe_allow_html=True)

# Main Title
st.title("Casual Translator (EN > ID) 😎")
st.markdown("Upload your English `.docx` file, and get a **super casual, easy-to-read Indonesian translation**.")

# Sidebar for API Key
with st.sidebar:
    st.header("🔑 API Configuration")
    api_key = st.text_input("Enter Gemini API Key", type="password", help="Get your key at aistudio.google.com")
    st.info("Your API key is used locally and not saved anywhere.")
    st.markdown("---")
    st.markdown("### How to use:")
    st.markdown("1. Enter your Gemini API Key.")
    st.markdown("2. Upload a `.docx` file.")
    st.markdown("3. Click **Start Translation**.")
    st.markdown("4. Wait for the magic!")
    st.markdown("5. Download the result.")

def translate_text_casual(text, model):
    """
    Translates text to casual Indonesian using Gemini.
    """
    try:
        # The System Prompt is key here for the persona
        prompt = f"""
        You are a professional translator who specializes in "Bahasa Gaul" or "Bahasa Santai" (Casual Indonesian).
        
        YOUR MISSION:
        Translate the following English text into Indonesian.
        
        CRITICAL RULES:
        1.  **TONE**: Must be CASUAL, CONVERSATIONAL, and RELAXED. Like a friend talking to a friend.
        2.  **NO ROBOTIC LANGUAGE**: Avoid formal words like "Adalah", "Merupakan", "Hendaklah".
        3.  **VOCABULARY**: Use words like "banget", "nggak", "bikin", "kayaknya", "nih", "tuh".
        4.  **MEANING**: Keep the original meaning accurate, but change the sentence structure to sound natural in daily Indonesian conversation.
        
        Example 1:
        Input: "It is imperative that we proceed immediately."
        Output: "Kita harus banget jalan sekarang juga."
        
        Example 2:
        Input: "I apologize for the inconvenience."
        Output: "Maaf ya kalau bikin repot."

        Text to translate:
        "{text}"
        """
        
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        st.warning(f"Error translating paragraph: {e}")
        return f"[TRANSLATION FAILED] {text}"

# Main Application Logic
uploaded_file = st.file_uploader("Choose a Word file (.docx)", type=["docx"])

if uploaded_file is not None:
    if not api_key:
        st.warning("⚠️ Please enter your Gemini API Key in the sidebar to proceed.")
    else:
        if st.button("Start Translation 🚀"):
            try:
                # Configure Gemini
                genai.configure(api_key=api_key)
                # Use gemini-1.5-flash for better speed and rate limits
                model = genai.GenerativeModel('gemini-1.5-flash')

                # Load Document
                doc = Document(uploaded_file)
                
                # Count paragraphs for progress bar
                paragraphs_to_translate = [p for p in doc.paragraphs if p.text.strip()]
                total_paragraphs = len(paragraphs_to_translate)
                
                if total_paragraphs == 0:
                    st.error("The document appears to be empty!")
                else:
                    # UI Elements for progress
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    processed_count = 0
                    
                    status_text.text("Warming up the AI engine...")
                    
                    # Iterate and Translate
                    for paragraph in doc.paragraphs:
                        original_text = paragraph.text.strip()
                        
                        if original_text:
                            # Update status
                            status_text.text(f"Translating paragraph {processed_count + 1} of {total_paragraphs}...")
                            
                            # Translate
                            translated_text = translate_text_casual(original_text, model)
                            
                            # Replace text
                            paragraph.text = translated_text
                            
                            # Update progress
                            processed_count += 1
                            progress_bar.progress(processed_count / total_paragraphs)
                            
                            # Sleep to respect rate limits (essential for free tier)
                            time.sleep(1.0) 

                    status_text.success("Translation Complete! 🎉")
                    progress_bar.progress(1.0)
                    
                    # Prepare Download
                    buffer = io.BytesIO()
                    doc.save(buffer)
                    buffer.seek(0)
                    
                    st.download_button(
                        label="Download Translated Document 📥",
                        data=buffer,
                        file_name=f"Casual_ID_{uploaded_file.name}",
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                    )

            except Exception as e:
                st.error(f"An error occurred: {str(e)}")
                st.info("Please check your API Key and try again.")
