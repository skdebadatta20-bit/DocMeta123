"""
Public tunnel setup for DocMetaAI - run this to get a public URL for your app.
"""
import subprocess
import time
from pyngrok import ngrok

print("Starting DocMetaAI web app...")
print("=" * 60)

try:
    ngrok.set_auth_token("")
    
    process = subprocess.Popen(
        ["C:/Users/DELL/AppData/Local/Programs/Python/Python311/python.exe", "-m", "streamlit", "run", "app.py", "--server.headless", "true", "--server.port", "8501"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    
    time.sleep(5)
    
    public_url = ngrok.connect(8501, "http")
    print(f"\n✅ PUBLIC URL (share with your friend):\n\n   {public_url}\n")
    print("=" * 60)
    print(f"Local URL: http://127.0.0.1:8501")
    print(f"Network URL: http://192.168.31.104:8501")
    print("=" * 60)
    print("\nPress Ctrl+C to stop the app.\n")
    
    process.wait()
    
except KeyboardInterrupt:
    print("\n\nStopping app...")
    ngrok.kill()
    process.terminate()
