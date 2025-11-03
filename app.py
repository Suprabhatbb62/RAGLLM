import streamlit as st
import os
import json
import tempfile
from typing import List, Optional
from pydantic import BaseModel, ValidationError
from openai import OpenAI
import PyPDF2
from guardrails import Guard
# from guardrails.hub import JSONGuard

# ------------------------------------
# ✅ Streamlit Configuration
# ------------------------------------
st.set_page_config(page_title="AI Architecture Decision Support", layout="wide")

# ------------------------------------
# ✅ Pydantic Schema
# ------------------------------------
class PatternRecommendation(BaseModel):
    pattern: str
    description: str
    pros: List[str]
    cons: List[str]
    tradeoffs: Optional[List[str]]
    estimated_effort: Optional[str]
    recommended_tech_stack: Optional[List[str]]
    confidence: Optional[float]

class AgentOutput(BaseModel):
    project_summary: str
    candidates: List[PatternRecommendation]
    ranking: List[str]
    final_recommendation: str

# ------------------------------------
# ✅ Guardrails Setup (JSON Schema)
# ------------------------------------
guard = Guard.from_pydantic(output_class=AgentOutput)

# ------------------------------------
# ✅ Helper Functions
# ------------------------------------
def read_txt_file(file) -> str:
    raw = file.read()
    try:
        return raw.decode("utf-8")
    except Exception:
        return raw.decode("latin-1")

def read_pdf_file(file) -> str:
    text = []
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(file.read())
        tmp.flush()
        tmp_name = tmp.name

    try:
        reader = PyPDF2.PdfReader(tmp_name)
        for page in reader.pages:
            try:
                page_text = page.extract_text()
                if page_text:
                    text.append(page_text)
            except Exception:
                pass
    except Exception as e:
        st.error(f"PDF parsing failed: {e}")
    finally:
        try:
            os.remove(tmp_name)
        except Exception:
            pass

    return "\n".join(text)

def extract_text_from_upload(uploaded) -> str:
    if not uploaded:
        return ""
    f = uploaded[0]
    if f.name.lower().endswith(".txt"):
        return read_txt_file(f)
    elif f.name.lower().endswith(".pdf"):
        return read_pdf_file(f)
    return ""

def extract_json_from_text(text: str) -> Optional[str]:
    start = text.find("{")
    if start == -1:
        return None
    stack = 0
    end = None
    for i in range(start, len(text)):
        if text[i] == "{":
            stack += 1
        elif text[i] == "}":
            stack -= 1
            if stack == 0:
                end = i
                break
    if end is None:
        return None
    return text[start:end + 1]

# ------------------------------------
# ✅ OpenAI Wrapper
# ------------------------------------
def call_openai_chat(prompt: str, model: str = "gpt-4o-mini", temperature: float = 0.2, max_tokens: int = 1000) -> str:
    api_key = os.getenv("OPENAI_API_KEY") or st.secrets.get("OPENAI_API_KEY", None)
    if not api_key:
        raise RuntimeError("⚠️ OpenAI API key not set. Please set OPENAI_API_KEY as environment variable or in Streamlit secrets.")
    client = OpenAI(api_key=api_key)

    completion = client.chat.completions.create(
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
        messages=[
            {"role": "system", "content": "You are a helpful and expert software architect assistant."},
            {"role": "user", "content": prompt},
        ],
    )
    return completion.choices[0].message.content.strip()

# ------------------------------------
# ✅ Prompt Template
# ------------------------------------
PROMPT_TEMPLATE = """
You are an expert software architect assistant.

Given the project requirements and constraints below, produce an output **strictly** as JSON that fits this schema:

{{ 
  "project_summary": "<one-sentence summary>",
  "candidates": [
    {{
      "pattern": "<pattern name>",
      "description": "<short description>",
      "pros": ["...","...","..."],
      "cons": ["...","..."],
      "tradeoffs": ["...","..."],
      "estimated_effort": "<Low/Medium/High>",
      "recommended_tech_stack": ["...","..."],
      "confidence": <0.0-1.0>
    }}
  ],
  "ranking": ["pattern1", "pattern2"],
  "final_recommendation": "<one-paragraph recommendation>"
}}

PROJECT REQUIREMENTS:
{project_text}

CONSTRAINTS:
{constraints}

Instructions:
- Provide 2–4 architecture patterns.
- Confidence must be float (0–1).
- Do NOT include any text outside the JSON.
"""

# ------------------------------------
# ✅ Streamlit UI
# ------------------------------------
st.title("🏗️ AI Architecture Decision Support — Streamlit + Guardrails Demo")
st.write("Upload your project requirements or paste text below. The AI agent will analyze and suggest architecture patterns with pros/cons and trade-offs.")

with st.expander("1️⃣ Enter project requirements (text)"):
    project_text = st.text_area("Project Requirements:", height=180)

with st.expander("2️⃣ Or upload a file (.pdf or .txt)"):
    uploaded_files = st.file_uploader("Upload a file", type=["pdf", "txt"], accept_multiple_files=True)

if uploaded_files:
    file_text = extract_text_from_upload(uploaded_files)
    if file_text:
        st.info("✅ Extracted text (first 1200 chars shown):")
        st.code(file_text[:1200] + ("\n...[truncated]" if len(file_text) > 1200 else ""))
        if not project_text.strip():
            project_text = file_text

constraints_text = st.text_area("Constraints (budget, team size, compliance, etc.):", height=100)

# Sidebar settings
st.sidebar.header("⚙️ Model Settings")
model_choice = st.sidebar.selectbox(
    "Select OpenAI Model",
    options=["gpt-4o-mini", "gpt-4o", "gpt-4-turbo", "gpt-3.5-turbo"]
)
temperature = st.sidebar.slider("Temperature (creativity)", 0.0, 1.0, 0.2)
max_tokens = st.sidebar.slider("Max tokens (response length)", 256, 2000, 800)

# ------------------------------------
# ✅ Analyze Button
# ------------------------------------
if st.button("🔍 Analyze"):
    
    if not project_text.strip():
        st.error("Please provide project requirements text or upload a file.")
        st.stop()

    prompt = PROMPT_TEMPLATE.format(
        project_text=project_text.strip(),
        constraints=constraints_text.strip()
    )

    st.write("### 🔎 Prompt Preview")
    st.code(prompt[:1000] + ("\n...[truncated]" if len(prompt) > 1000 else ""))

    with st.spinner("Calling OpenAI model and validating output..."):
        try:
            raw_output = call_openai_chat(prompt, model=model_choice, temperature=temperature, max_tokens=max_tokens)
            st.balloons()
            st.success("✅ Model responded successfully.")
        except Exception as e:
            st.exception(f"Model call failed: {e}")
            st.stop()

        st.write("### 🧾 Raw Model Output (first 1500 chars)")
        st.code(raw_output[:1500] + ("\n...[truncated]" if len(raw_output) > 1500 else ""))

        # Guardrails validation
        try:
            validated_output, _ = guard.parse(raw_output)
            parsed = validated_output
            st.success("✅ Output validated successfully using Guardrails.")
        except Exception as e:
            st.warning(f"⚠️ Guardrails validation failed: {e}")
            js_text = extract_json_from_text(raw_output)
            if not js_text:
                st.error("No valid JSON detected.")
                st.stop()
            parsed = json.loads(js_text)
            st.success("✅ Extracted fallback JSON successfully.")

        # Pretty Display
        try:
            obj = AgentOutput.model_validate(parsed)
        except Exception:
            st.error("Failed to parse final JSON schema. Showing raw result.")
            st.code(json.dumps(parsed, indent=2))
            st.stop()

        st.markdown("## ✅ Final Recommendation")
        st.markdown(f"**Project Summary:** {obj.project_summary}")

        for idx, cand in enumerate(obj.candidates, 1):
            st.markdown(f"### {idx}. {cand.pattern} (Confidence: {cand.confidence})")
            st.markdown(f"- **Description:** {cand.description}")
            st.markdown("**Pros:**")
            for p in cand.pros:
                st.write(f"  - {p}")
            st.markdown("**Cons:**")
            for c in cand.cons:
                st.write(f"  - {c}")
            if cand.tradeoffs:
                st.markdown("**Trade-offs:**")
                for t in cand.tradeoffs:
                    st.write(f"  - {t}")
            if cand.recommended_tech_stack:
                st.markdown(f"**Tech Stack:** {', '.join(cand.recommended_tech_stack)}")
            if cand.estimated_effort:
                st.markdown(f"**Estimated Effort:** {cand.estimated_effort}")

        st.markdown("### 🏁 Ranking")
        st.write(obj.ranking)
        st.markdown("### 📋 Final Recommendation")
        st.write(obj.final_recommendation)

        st.download_button(
            label="💾 Download JSON Output",
            data=json.dumps(obj.model_dump(), indent=2),
            file_name="architecture_recommendation.json",
            mime="application/json"
        )

st.sidebar.markdown("---")
st.sidebar.info("Built with ❤️ using Streamlit + OpenAI + Guardrails")
