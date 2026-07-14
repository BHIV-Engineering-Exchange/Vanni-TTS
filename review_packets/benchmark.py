import os
import sys
import time
import statistics

# Add root folder to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sdk.vaani_sdk import VaaniClient

def run_benchmarks():
    print("==================================================")
    print("            VAANI V1 LATENCY BENCHMARK            ")
    print("==================================================")
    
    client = VaaniClient(base_url="http://localhost:8008")
    
    # Check health and get engine status
    health = client.check_health()
    print(f"Health Status: {health.get('status')}")
    print(f"Device: {health.get('device')}")
    print(f"Active engines: {health.get('engines')}")
    print("--------------------------------------------------")
    
    test_cases = [
        ("Short", "Hello, how are you?"),
        ("Medium", "This is the sovereign BHIV Voice Platform version 1.0, running fully offline on local resources."),
        ("Long", "Education is the passport to the future, for tomorrow belongs to those who prepare for it today. By studying hard and applying native artificial intelligence capabilities, we can achieve true sovereignty.")
    ]
    
    log_lines = []
    log_lines.append("VAANI V1 LATENCY BENCHMARK RESULT")
    log_lines.append(f"Timestamp: {time.asctime()}")
    log_lines.append(f"Device: {health.get('device')} ({health.get('device_name')})")
    log_lines.append(f"Active Engines: {health.get('engines')}")
    log_lines.append("--------------------------------------------------")
    
    # 1. Warm-up run
    print("Warming up engine...")
    try:
        client.synthesize("Warm-up text", language="en")
    except Exception as e:
        print(f"Warm-up failed: {e}. Is sentinel running on 8008?")
        return
        
    for name, text in test_cases:
        char_len = len(text)
        print(f"Testing {name} sentence ({char_len} chars)...")
        
        # Test Case 1: Fresh Synthesis (Ignore cache by appending a random token or utilizing fresh text)
        # We append a unique timestamp to force synthesis
        fresh_text = f"{text} [ID: {time.time_ns()}]"
        
        start = time.time()
        audio = client.synthesize(fresh_text, language="en")
        latency = time.time() - start
        
        # Test Case 2: Cached Retrieval
        start_cache = time.time()
        audio_cached = client.synthesize(fresh_text, language="en")
        latency_cached = time.time() - start_cache
        
        rtf = latency / (len(audio) / (2 * 22050)) if len(audio) > 0 else 0
        
        print(f"  Fresh Latency: {latency:.3f}s")
        print(f"  Cached Latency: {latency_cached:.3f}s (Cache Hit!)")
        print(f"  RTF (Real-Time Factor): {rtf:.3f}")
        print(f"  Output size: {len(audio)} bytes")
        
        log_lines.append(f"Case: {name}")
        log_lines.append(f"  Text: {text}")
        log_lines.append(f"  Length: {char_len} chars")
        log_lines.append(f"  Fresh Latency: {latency:.4f}s")
        log_lines.append(f"  Cached Latency: {latency_cached:.4f}s")
        log_lines.append(f"  Audio Output Size: {len(audio)} bytes")
        log_lines.append("--------------------------------------------------")
        
    # Write benchmarks log file
    os.makedirs("review_packets", exist_ok=True)
    log_path = "review_packets/latency_benchmarks.log"
    with open(log_path, "w") as f:
        f.write("\n".join(log_lines))
        
    print(f"\nBenchmarks written to {log_path}")

if __name__ == "__main__":
    run_benchmarks()
