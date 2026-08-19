import streamlit as st
import PyPDF2
from groq import Groq

# Give our script access to the Groq AI
client = Groq(api_key="YOUR_GROQ_API_KEY_HERE")

# ==========================================
# PART 1: THE FRONT DOOR (User Interface)
# ==========================================
st.set_page_config(page_title="Document Pipeline", layout="centered")
st.title("📄 Intelligent Document Pipeline")
st.write("Upload a messy business document, and AI will turn it into clean database code.")

# Create an upload button on the screen
uploaded_file = st.file_uploader("Upload a PDF file", type="pdf")

# If the user actually uploaded something, start the pipeline!
if uploaded_file is not None:
    
    # ==========================================
    # PART 2: THE UNPACKER (PDF to Text)
    # ==========================================
    st.info("Step 1: Reading the PDF...")
    
    # Open the PDF file
    pdf_reader = PyPDF2.PdfReader(uploaded_file)
    raw_text = ""
    
    # Go through every page and copy the text
    for page in pdf_reader.pages:
        if page.extract_text():
            raw_text += page.extract_text()
            
    # Create a dropdown so the user can see how messy the raw text is
    with st.expander("View the messy raw text"):
        st.write(raw_text)
        
    # ==========================================
    # PART 3: THE BRAIN (AI Extraction)
    # ==========================================
    st.info("Step 2: AI is analyzing and structuring the data...")
    
    # We give the AI a very strict "System Prompt". 
    # We tell it exactly what data we want and force it to use JSON format.
    prompt = f"""
    You are a strict data extraction AI working for a finance company.
    Read the messy text below. Find the key information and output it STRICTLY as a JSON object.
    
    We need these exact keys in the JSON:
    - "Document_Type" (Is it an invoice, resume, receipt, report?)
    - "Main_Entity_Name" (Who or what company is this about?)
    - "Important_Dates" (List any dates found)
    - "Financial_Values" (List any money amounts found)
    - "Summary" (One short sentence explaining the document)
    
    Here is the messy text to read:
    {raw_text[:3000]} 
    """
    try:
            response = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.0 
            )
            
            # 1. Get the raw response from the AI
            raw_output = response.choices[0].message.content
            
            # 2. Clean away the annoying markdown backticks
            clean_json = raw_output.replace("```json", "").replace("```", "").strip()
            
            # 3. Print the clean JSON data onto the screen!
            st.success("Extraction Complete!")
            st.json(clean_json)
            
    except Exception as e:
            st.error(f"Something went wrong: {e}")