import subprocess
import time
import os
import sys
import socket
import json
import streamlit as st

# MUST BE THE FIRST COMMAND
st.set_page_config(page_title="Market Analyst AI", layout="wide", page_icon="📈")

# Function to check if a port is already in use
def is_port_in_use(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('127.0.0.1', port)) == 0

def kill_process_on_port(port):
    try:
        subprocess.run(f"lsof -ti:{port} | xargs kill -9 2>/dev/null", shell=True, check=False)
        time.sleep(1)
    except Exception:
        pass

# Start backend once
@st.cache_resource
def start_backend():
    port = 8000
    if is_port_in_use(port):
        try:
            import urllib.request
            req = urllib.request.Request(f"http://127.0.0.1:{port}/")
            with urllib.request.urlopen(req, timeout=1.5) as resp:
                data = json.loads(resp.read().decode())
                if data.get("version") == "v2.1-resilient":
                    return "Backend already running latest version"
        except Exception:
            pass
        kill_process_on_port(port)
        
    python_path = sys.executable
    cmd = [python_path, "-m", "uvicorn", "phase_6.src.api.main:app", "--host", "0.0.0.0", "--port", str(port)]
    env = os.environ.copy()
    env["PYTHONPATH"] = f".:{env.get('PYTHONPATH', '')}"
    
    # Forward all Streamlit secrets to environment variables for backend subprocess
    try:
        for k in st.secrets:
            val = st.secrets[k]
            if isinstance(val, str):
                env[k] = val
                os.environ[k] = val
            elif isinstance(val, dict):
                for sub_k, sub_v in val.items():
                    if isinstance(sub_v, str):
                        env[sub_k] = sub_v
                        os.environ[sub_k] = sub_v
    except Exception:
        pass
    
    process = subprocess.Popen(cmd, env=env)
    
    # Wait for the backend
    for _ in range(15):
        if is_port_in_use(port): return "Backend started"
        time.sleep(1)
    return "Backend failed to start"

def run_app():
    # 1. Sidebar selection at the TOP level
    with st.sidebar:
        st.image("https://cdn-icons-png.flaticon.com/512/2622/2622649.png", width=100)
        st.title("Market Analyst AI")
        st.markdown("---")
        analysis_mode = st.radio(
            "Navigation Mode",
            ["Market Analyst", "Stock Comparison", "Portfolio Analysis"],
            index=0
        )
        st.markdown("---")
        st.info(f"📍 Mode: **{analysis_mode}**")
        st.markdown("---")
        with st.expander("🛡️ About & Maintenance"):
            st.caption("Multi-agent Institutional Portfolio Intelligence.")
            if st.button("🧹 Clear Analysis Cache", use_container_width=True):
                try:
                    from phase_6.src.tools.cache_manager import CacheManager
                    CacheManager().clear_all()
                    st.success("Analysis cache purged!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

    # 2. Start backend
    _ = start_backend()
    
    # 3. Dynamic import and run
    try:
        from phase_6.src.ui.app import main
        main(analysis_mode)
    except Exception as e:
        st.error("### ❌ UI Rendering Error")
        st.exception(e)

if __name__ == "__main__":
    run_app()
