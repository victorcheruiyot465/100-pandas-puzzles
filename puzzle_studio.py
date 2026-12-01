import json
import re
from pathlib import Path
import streamlit as st

st.set_page_config(page_title="Pandas Puzzle Studio",page_icon="▦",layout="wide")
st.markdown("<style>.stApp{background:#10151d;color:#f2eee2}[data-testid=stSidebar]{background:#171d27}.stButton>button{background:#d8b75a;color:#15191f;font-weight:700}</style>",unsafe_allow_html=True)
st.title("Pandas Puzzle Studio")
st.caption("Browse the original notebook challenges, try a solution, then reveal the reference answer.")

def source(cell):
    value=cell.get("source","")
    return "".join(value) if isinstance(value,list) else value

def read_cells(filename):
    path=Path(filename)
    if not path.exists(): return []
    return json.loads(path.read_text(encoding="utf-8")).get("cells",[])

def collect(filename):
    cells=read_cells(filename); items={}; current=None
    for cell in cells:
        text=source(cell).strip()
        match=re.search(r"(?m)^\s*#{1,6}\s*(?:Puzzle\s*)?(\d{1,3})\b",text)
        if match:
            current=int(match.group(1));items.setdefault(current,{"prompt":[],"code":[]})
        if current is None and text:
            current=1;items.setdefault(current,{"prompt":[],"code":[]})
        if current is not None and text:
            bucket="prompt" if cell.get("cell_type")=="markdown" else "code"
            items.setdefault(current,{"prompt":[],"code":[]})[bucket].append(text)
    return items

questions=collect("100-pandas-puzzles.ipynb")
solutions=collect("100-pandas-puzzles-with-solutions.ipynb")
if not questions:
    st.error("Could not find numbered puzzle cells in the source notebook.");st.stop()
numbers=sorted(questions)
number=st.sidebar.selectbox("Puzzle",numbers,format_func=lambda n:f"Puzzle {n}")
item=questions[number]
st.progress(numbers.index(number)/max(len(numbers)-1,1),text=f"Puzzle {number} of {numbers[-1]}")
for text in item["prompt"]: st.markdown(text)
for code in item["code"]: st.code(code,language="python")
answer=solutions.get(number,{}).get("code",[])
if answer:
    if st.toggle("Reveal reference solution"):
        for code in answer: st.code(code,language="python")
else:
    st.caption("This notebook entry has no matching numbered solution cell.")
st.caption("Solutions are shown only when you choose to reveal them. The source notebooks remain the canonical exercise materials.")
