#!/usr/bin/env python3
"""
Quick Performance Benchmark - Compare Baseline vs Optimized
"""

import requests
import time
import statistics
import json
from concurrent.futures import ThreadPoolExecutor
import sys

def run_concurrent_requests(url, num_requests=10, workers=5):
    """Run concurrent requests and measure performance"""
    def make_request():
        start = time.time()
        try:
            response = requests.get(url, timeout=30)
            duration = (time.time() - start) * 1000
            return {
                'success': response.status_code == 200,
                'duration_ms': duration,
                'status_code': response.status_code,
                'size': len(response.content)
            }
        except Exception as e:
            duration = (time.time() - start) * 1000
            return {
                'success': False,
                'duration_ms': duration,
                'error': str(e)
            }
    
    print(f"🔄 Running {num_requests} requests with {workers} workers")
    
    with ThreadPoolExecutor(max_workers=workers) as executor:
        futures = [executor.submit(make_request) for _ in range(num_requests)]
        results = [future.result() for future in futures]
    
    successful = [r for r in results if r['success']]
    if not successful:
        return {'error': 'All requests failed'}
    
    durations = [r['duration_ms'] for r in successful]
    
    return {
        'total_requests': num_requests,
        'successful': len(successful),
        'success_rate': len(successful) / num_requests * 100,
        'mean_ms': statistics.mean(durations),
        'median_ms': statistics.median(durations),
        'min_ms': min(durations),
        'max_ms': max(durations),
        'p95_ms': sorted(durations)[int(0.95 * len(durations))],
        'mean_size_bytes': statistics.mean([r['size'] for r in successful])
    }

def benchmark_endpoint(name, url, num_requests=20):
    """Benchmark a specific endpoint"""
    print(f"\n📊 {name}")
    print(f"   URL: {url}")
    
    result = run_concurrent_requests(url, num_requests)
    
    if 'error' in result:
        print(f"   ❌ {result['error']}")
        return result
    
    print(f"   ✅ Success Rate: {result['success_rate']:.1f}%")
    print(f"   ⚡ Mean: {result['mean_ms']:.1f}ms")
    print(f"   📈 P95: {result['p95_ms']:.1f}ms") 
    print(f"   📏 Size: {result['mean_size_bytes']:.0f} bytes")
    
    return result

def main():
    base_url = "http://localhost:8000"
    
    print("🚀 Quick Performance Benchmark")
    print("=" * 40)
    
    # Test API availability
    try:
        response = requests.get(f"{base_url}/", timeout=5)
        if response.status_code != 200:
            print(f"❌ API not available")
            return
        print("✅ API is available\n")
    except:
        print("❌ Cannot connect to API")
        return
    
    # Clear cache
    try:
        requests.post(f"{base_url}/api/v1/optimized/cache/clear", timeout=5)
        print("🗑️  Cache cleared\n")
    except:
        print("⚠️  Could not clear cache\n")
    
    results = {}
    
    # Benchmark baseline endpoints
    print("🐌 BASELINE (Slow) Endpoints")
    print("-" * 32)
    
    results['baseline_products_search'] = benchmark_endpoint(
        "Baseline Product Search", 
        f"{base_url}/api/v1/baseline/products/search?brand=Apple&limit=20"
    )
    
    results['baseline_user_orders'] = benchmark_endpoint(
        "Baseline User Orders", 
        f"{base_url}/api/v1/baseline/orders/user/1?limit=10"
    )
    
    # Benchmark optimized endpoints
    print("\n⚡ OPTIMIZED (Fast) Endpoints")
    print("-" * 32)
    
    results['optimized_products_search'] = benchmark_endpoint(
        "Optimized Product Search", 
        f"{base_url}/api/v1/optimized/products/search?brand=Apple&limit=20"
    )
    
    results['optimized_user_orders'] = benchmark_endpoint(
        "Optimized User Orders", 
        f"{base_url}/api/v1/optimized/orders/user/1?limit=10"
    )
    
    # Compare results
    print("\n📊 PERFORMANCE COMPARISON")
    print("=" * 28)
    
    comparisons = [
        ('Product Search', 'baseline_products_search', 'optimized_products_search'),
        ('User Orders', 'baseline_user_orders', 'optimized_user_orders')
    ]
    
    for name, baseline_key, optimized_key in comparisons:
        baseline = results.get(baseline_key)
        optimized = results.get(optimized_key)
        
        if baseline and optimized and 'mean_ms' in baseline and 'mean_ms' in optimized:
            speedup = baseline['mean_ms'] / optimized['mean_ms']
            reduction = ((baseline['mean_ms'] - optimized['mean_ms']) / baseline['mean_ms']) * 100
            
            print(f"\n🎯 {name}:")
            print(f"   Baseline:  {baseline['mean_ms']:.1f}ms")
            print(f"   Optimized: {optimized['mean_ms']:.1f}ms")
            print(f"   🚀 {speedup:.1f}x faster ({reduction:.1f}% reduction)")
    
    # Save results
    with open('quick_benchmark_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n💾 Results saved to quick_benchmark_results.json")
    print("\n🎉 Benchmark completed!")

if __name__ == "__main__":
    main()
