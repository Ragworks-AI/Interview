#!/usr/bin/env python3
"""
Performance Benchmarking Script for E-Commerce API

This script runs performance tests against the baseline (slow) endpoints 
to establish performance baselines before optimization.

Usage:
    python benchmarks/run_baseline_benchmarks.py
"""

import asyncio
import time
import statistics
import json
from datetime import datetime
from typing import List, Dict, Any
import aiohttp
import requests
from concurrent.futures import ThreadPoolExecutor
import argparse
import sys
import os

# Add the app directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

class PerformanceBenchmark:
    """Performance benchmarking utility"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.results = []
        
    def time_request(self, method: str, url: str, **kwargs) -> Dict[str, Any]:
        """Time a single HTTP request"""
        start_time = time.time()
        
        try:
            if method.upper() == "GET":
                response = requests.get(url, **kwargs)
            elif method.upper() == "POST":
                response = requests.post(url, **kwargs)
            else:
                raise ValueError(f"Unsupported method: {method}")
                
            end_time = time.time()
            duration_ms = (end_time - start_time) * 1000
            
            return {
                "success": True,
                "status_code": response.status_code,
                "duration_ms": duration_ms,
                "response_size": len(response.content),
                "headers": dict(response.headers)
            }
            
        except Exception as e:
            end_time = time.time()
            duration_ms = (end_time - start_time) * 1000
            
            return {
                "success": False,
                "error": str(e),
                "duration_ms": duration_ms
            }
    
    def run_concurrent_requests(self, url: str, num_requests: int = 10, num_workers: int = 5) -> List[Dict[str, Any]]:
        """Run multiple concurrent requests"""
        print(f"🔄 Running {num_requests} concurrent requests to {url} with {num_workers} workers")
        
        with ThreadPoolExecutor(max_workers=num_workers) as executor:
            futures = [executor.submit(self.time_request, "GET", url) for _ in range(num_requests)]
            results = [future.result() for future in futures]
        
        return results
    
    def calculate_stats(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate performance statistics"""
        successful_requests = [r for r in results if r.get("success")]
        failed_requests = [r for r in results if not r.get("success")]
        
        if not successful_requests:
            return {
                "success_rate": 0.0,
                "total_requests": len(results),
                "failed_requests": len(failed_requests),
                "error": "All requests failed"
            }
        
        durations = [r["duration_ms"] for r in successful_requests]
        response_sizes = [r.get("response_size", 0) for r in successful_requests]
        
        return {
            "success_rate": len(successful_requests) / len(results) * 100,
            "total_requests": len(results),
            "successful_requests": len(successful_requests),
            "failed_requests": len(failed_requests),
            "performance": {
                "min_ms": min(durations),
                "max_ms": max(durations),
                "mean_ms": statistics.mean(durations),
                "median_ms": statistics.median(durations),
                "p95_ms": self.percentile(durations, 95),
                "p99_ms": self.percentile(durations, 99),
                "std_dev_ms": statistics.stdev(durations) if len(durations) > 1 else 0
            },
            "response_size": {
                "min_bytes": min(response_sizes) if response_sizes else 0,
                "max_bytes": max(response_sizes) if response_sizes else 0,
                "mean_bytes": statistics.mean(response_sizes) if response_sizes else 0
            }
        }
    
    @staticmethod
    def percentile(data: List[float], p: int) -> float:
        """Calculate percentile"""
        if not data:
            return 0.0
        sorted_data = sorted(data)
        k = (len(sorted_data) - 1) * p / 100
        f = int(k)
        c = k - f
        if f == len(sorted_data) - 1:
            return sorted_data[f]
        return sorted_data[f] * (1 - c) + sorted_data[f + 1] * c
    
    def benchmark_endpoint(self, endpoint: str, params: Dict = None, 
                          num_requests: int = 20, num_workers: int = 5) -> Dict[str, Any]:
        """Benchmark a specific endpoint"""
        url = f"{self.base_url}{endpoint}"
        if params:
            param_str = "&".join([f"{k}={v}" for k, v in params.items()])
            url = f"{url}?{param_str}"
        
        print(f"\n📊 Benchmarking: {endpoint}")
        print(f"   URL: {url}")
        print(f"   Requests: {num_requests}, Workers: {num_workers}")
        
        results = self.run_concurrent_requests(url, num_requests, num_workers)
        stats = self.calculate_stats(results)
        
        # Display results
        if stats.get("performance"):
            perf = stats["performance"]
            print(f"   ✅ Success Rate: {stats['success_rate']:.1f}%")
            print(f"   ⏱️  Mean Response Time: {perf['mean_ms']:.2f}ms")
            print(f"   📈 P95 Response Time: {perf['p95_ms']:.2f}ms")
            print(f"   📏 Mean Response Size: {stats['response_size']['mean_bytes']:.0f} bytes")
        else:
            print(f"   ❌ Failed: {stats.get('error', 'Unknown error')}")
        
        benchmark_result = {
            "endpoint": endpoint,
            "url": url,
            "timestamp": datetime.now().isoformat(),
            "configuration": {
                "num_requests": num_requests,
                "num_workers": num_workers
            },
            "results": stats
        }
        
        self.results.append(benchmark_result)
        return benchmark_result

def main():
    """Main benchmarking function"""
    parser = argparse.ArgumentParser(description="Run performance benchmarks")
    parser.add_argument("--base-url", default="http://localhost:8000", 
                       help="Base URL of the API")
    parser.add_argument("--requests", type=int, default=20,
                       help="Number of requests per endpoint")
    parser.add_argument("--workers", type=int, default=5,
                       help="Number of concurrent workers")
    parser.add_argument("--output", default="benchmark_results.json",
                       help="Output file for results")
    
    args = parser.parse_args()
    
    print("🚀 E-Commerce API Performance Benchmarking")
    print("=" * 50)
    print(f"Base URL: {args.base_url}")
    print(f"Requests per endpoint: {args.requests}")
    print(f"Concurrent workers: {args.workers}")
    print()
    
    # Initialize benchmarker
    benchmark = PerformanceBenchmark(args.base_url)
    
    # Test API availability
    try:
        response = requests.get(f"{args.base_url}/", timeout=10)
        if response.status_code != 200:
            print(f"❌ API not available at {args.base_url}")
            print("   Make sure the FastAPI server is running:")
            print("   python main.py")
            return
        print("✅ API is available")
    except Exception as e:
        print(f"❌ Cannot connect to API: {e}")
        print("   Make sure the FastAPI server is running:")
        print("   python main.py")
        return
    
    # Benchmark baseline endpoints
    print("\n🐌 Benchmarking BASELINE (Slow) Endpoints")
    print("-" * 40)
    
    # Product search (various scenarios)
    benchmark.benchmark_endpoint(
        "/api/v1/baseline/products/search",
        params={"query": "laptop", "sort_by": "price"},
        num_requests=args.requests,
        num_workers=args.workers
    )
    
    benchmark.benchmark_endpoint(
        "/api/v1/baseline/products/search",
        params={"brand": "Apple", "category": "Electronics"},
        num_requests=args.requests,
        num_workers=args.workers
    )
    
    # Product analytics
    benchmark.benchmark_endpoint(
        "/api/v1/baseline/products/1/analytics",
        params={"days": 30},
        num_requests=args.requests // 2,  # Fewer requests for heavy endpoint
        num_workers=args.workers
    )
    
    # User orders
    benchmark.benchmark_endpoint(
        "/api/v1/baseline/orders/user/1",
        num_requests=args.requests,
        num_workers=args.workers
    )
    
    # Dashboard summary  
    benchmark.benchmark_endpoint(
        "/api/v1/baseline/dashboard/summary",
        params={"days": 7},
        num_requests=args.requests // 4,  # Even fewer for very heavy endpoint
        num_workers=args.workers
    )
    
    # System endpoints for comparison
    print("\n📊 System Monitoring Endpoints")
    print("-" * 30)
    
    benchmark.benchmark_endpoint("/system/stats", num_requests=10, num_workers=2)
    benchmark.benchmark_endpoint("/system/health", num_requests=10, num_workers=2)
    
    # Generate summary
    print("\n📋 Performance Summary")
    print("=" * 25)
    
    total_endpoints = len(benchmark.results)
    successful_benchmarks = [r for r in benchmark.results if r["results"].get("performance")]
    
    if successful_benchmarks:
        all_mean_times = [r["results"]["performance"]["mean_ms"] for r in successful_benchmarks]
        all_p95_times = [r["results"]["performance"]["p95_ms"] for r in successful_benchmarks]
        
        print(f"Total endpoints benchmarked: {total_endpoints}")
        print(f"Successful benchmarks: {len(successful_benchmarks)}")
        print(f"Overall mean response time: {statistics.mean(all_mean_times):.2f}ms")
        print(f"Overall P95 response time: {statistics.mean(all_p95_times):.2f}ms")
        
        # Identify slowest endpoints
        slowest = sorted(successful_benchmarks, 
                        key=lambda x: x["results"]["performance"]["mean_ms"], 
                        reverse=True)
        
        print("\n🐌 Slowest Endpoints:")
        for i, result in enumerate(slowest[:3], 1):
            endpoint = result["endpoint"]
            mean_time = result["results"]["performance"]["mean_ms"]
            print(f"   {i}. {endpoint}: {mean_time:.2f}ms")
    
    # Save results
    with open(args.output, 'w') as f:
        json.dump({
            "benchmark_info": {
                "timestamp": datetime.now().isoformat(),
                "base_url": args.base_url,
                "configuration": {
                    "requests_per_endpoint": args.requests,
                    "concurrent_workers": args.workers
                }
            },
            "results": benchmark.results
        }, f, indent=2)
    
    print(f"\n💾 Results saved to: {args.output}")
    print("\n🎯 Next Steps:")
    print("   1. Analyze slow endpoints and identify optimization opportunities")
    print("   2. Implement database indexes and query optimizations") 
    print("   3. Add Redis caching for frequently accessed data")
    print("   4. Optimize connection pooling and async operations")
    print("   5. Re-run benchmarks to measure improvements")
