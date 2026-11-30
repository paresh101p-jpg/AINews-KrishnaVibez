"""Ping IndexNow with clean canonical URLs (never .html variants)."""
import json
import urllib.error
import urllib.request

HOST = "ainews.krishnavibez.in"
KEY = "e4c8b21a97d54930ba81f182c6de3421"

URLS = [
    f"https://{HOST}/",
    f"https://{HOST}/about",
    f"https://{HOST}/authors/paresh-padsala",
    "https://ainews.krishnavibez.in/articles/ai-datacenter-gigawatt-energy-crisis-smr-nuclear-reactors",
    "https://ainews.krishnavibez.in/articles/anthropic-claude-3-7-sonnet-hybrid-reasoning-architecture",
    "https://ainews.krishnavibez.in/articles/boston-dynamics-electric-atlas-commercial-warehouse-swivel",
    "https://ainews.krishnavibez.in/articles/cerebras-cs-3-wafer-scale-clusters-100x-gpu-training",
    "https://ainews.krishnavibez.in/articles/cognition-ai-devin-2-swe-bench-verified-engineering",
    "https://ainews.krishnavibez.in/articles/google-gemini-2-flash-thinking-realtime-multimodal-reasoning",
    "https://ainews.krishnavibez.in/articles/gta-6-ai-revolution-rockstar-rage-9-neural-patents-npc-simulation",
    "https://ainews.krishnavibez.in/articles/mechanistic-interpretability-frontier-ai-safety-alignment",
    "https://ainews.krishnavibez.in/articles/neuromorphic-event-silicon-microwatt-edge-intelligence",
    "https://ainews.krishnavibez.in/articles/nvidia-blackwell-b200-scale-deployment-us-data-centers",
    "https://ainews.krishnavibez.in/articles/nvidia-blackwell-b300-massive-scale-deployment",
    "https://ainews.krishnavibez.in/articles/nvidia-blackwell-b300-superchip-architecture-unveiled",
    "https://ainews.krishnavibez.in/articles/openai-o3-reasoning-breakthrough-system-2-thinking",
    "https://ainews.krishnavibez.in/articles/photonic-optical-computing-light-speed-neural-accelerators",
    "https://ainews.krishnavibez.in/articles/tesla-optimus-gen-3-industrial-trials-automotive-assembly",
]

payload = {
    "host": HOST,
    "key": KEY,
    "keyLocation": f"https://{HOST}/{KEY}.txt",
    "urlList": URLS,
}
data = json.dumps(payload).encode("utf-8")
headers = {"Content-Type": "application/json; charset=utf-8", "User-Agent": "Mozilla/5.0"}

for endpoint in ["https://api.indexnow.org/indexnow", "https://www.bing.com/indexnow"]:
    req = urllib.request.Request(endpoint, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            print(f"{endpoint} -> Status: {resp.status} ({len(URLS)} URLs)")
    except urllib.error.HTTPError as e:
        print(f"{endpoint} -> HTTP {e.code}: {e.read().decode('utf-8', errors='ignore')}")
    except Exception as e:
        print(f"{endpoint} -> Error: {e}")
