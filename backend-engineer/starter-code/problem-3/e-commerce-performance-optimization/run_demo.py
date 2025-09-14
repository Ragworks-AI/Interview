#!/usr/bin/env python3
"""
Quick Demo Script for E-Commerce Performance Optimization

This script helps you quickly test the performance optimization project
without Docker (using a simulated dataset).

Usage: python run_demo.py
"""

import os
import sys
import time
import requests
import threading
from datetime import datetime

def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import fastapi
        import uvicorn
        import sqlalchemy
        import psutil
        print("✅ Dependencies are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Run: pip install -r requirements.txt")
        return False

def start_api_server():
    """Start the FastAPI server in a separate thread"""
    def run_server():
        os.system("python main.py")
    
    thread = threading.Thread(target=run_server, daemon=True)
    thread.start()
    return thread

def wait_for_api(max_attempts=30):
    """Wait for API to be ready"""
    for attempt in range(max_attempts):
        try:
            response = requests.get("http://localhost:8000/", timeout=2)
            if response.status_code == 200:
                print("✅ API is ready!")
                return True
        except requests.RequestException:
            pass
        
        print(f"⏳ Waiting for API... (attempt {attempt + 1}/{max_attempts})")
        time.sleep(2)
    
    return False

def run_sample_tests():
    """Run sample API tests"""
    base_url = "http://localhost:8000"
    
    print("\n🧪 Running Sample API Tests")
    print("=" * 40)
    
    # Test endpoints
    endpoints = [
        {
            "name": "API Root", 
            "url": f"{base_url}/",
            "expected_time": "< 100ms"
        },
        {
            "name": "System Stats",
            "url": f"{base_url}/system/stats", 
            "expected_time": "< 500ms"
        },
        {
            "name": "Health Check",
            "url": f"{base_url}/system/health",
            "expected_time": "< 200ms"
        }
    ]
    
    for endpoint in endpoints:
        print(f"\n📡 Testing: {endpoint['name']}")
        print(f"   URL: {endpoint['url']}")
        print(f"   Expected: {endpoint['expected_time']}")
        
        try:
            start_time = time.time()
            response = requests.get(endpoint['url'], timeout=10)
            end_time = time.time()
            
            duration_ms = (end_time - start_time) * 1000
            
            if response.status_code == 200:
                print(f"   ✅ Success: {duration_ms:.2f}ms")
                
                # Show sample response for root endpoint
                if endpoint['name'] == "API Root":
                    data = response.json()
                    print(f"   📄 Service: {data.get('service', 'Unknown')}")
                    print(f"   🎯 Endpoints: {len(data.get('endpoints', {}))}")
                
            else:
                print(f"   ❌ Failed: HTTP {response.status_code}")
                
        except requests.RequestException as e:
            print(f"   ❌ Error: {e}")

def show_demo_info():
    """Show information about the demo"""
    print("\n📋 Demo Information")
    print("=" * 20)
    print("🎯 Purpose: Demonstrate API performance optimization techniques")
    print("🐌 Current State: Baseline (slow) endpoints are implemented")
    print("⚡ Next Phase: Implement optimized endpoints with:")
    print("   - Database indexes and query optimization")
    print("   - Redis caching strategies")
    print("   - Async/await patterns")
    print("   - Connection pooling")
    print("")
    print("🔗 Available URLs:")
    print("   • API Docs: http://localhost:8000/docs")
    print("   • System Stats: http://localhost:8000/system/stats")
    print("   • Health Check: http://localhost:8000/system/health")
    print("")
    print("🧪 To test slow endpoints (once database is set up):")
    print("   • Product Search: http://localhost:8000/api/v1/baseline/products/search")
    print("   • Dashboard: http://localhost:8000/api/v1/baseline/dashboard/summary")
    print("")
    print("📊 Performance Targets:")
    print("   - 90%+ reduction in response times")
    print("   - 95%+ reduction in database query time") 
    print("   - 5x+ increase in throughput")

def main():
    """Main demo function"""
    print("🚀 E-Commerce Performance Optimization Demo")
    print("=" * 50)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("")
    
    # Check dependencies
    if not check_dependencies():
        return
    
    # Show project info
    show_demo_info()
    
    print("\n⚠️  Note: This demo runs without Docker/Database for quick testing")
    print("   For full performance testing, use the Docker setup:")
    print("   1. docker-compose up -d")
    print("   2. python main.py")
    print("   3. python benchmarks/run_baseline_benchmarks.py")
    
    # Ask user if they want to continue
    try:
        user_input = input("\n🤔 Start API server and run basic tests? (y/n): ").lower().strip()
        if user_input not in ['y', 'yes']:
            print("Demo cancelled.")
            return
    except KeyboardInterrupt:
        print("\nDemo cancelled.")
        return
    
    print("\n🔄 Starting API server...")
    
    # Start server
    server_thread = start_api_server()
    
    # Wait for API to be ready
    if not wait_for_api():
        print("❌ API failed to start. Check the console for errors.")
        return
    
    # Run tests
    run_sample_tests()
    
    print("\n🎉 Demo completed successfully!")
    print("\n📚 Next Steps:")
    print("   1. Review the TESTING_GUIDE.md for full setup instructions")
    print("   2. Start Docker infrastructure: docker-compose up -d") 
    print("   3. Run performance benchmarks: python benchmarks/run_baseline_benchmarks.py")
    print("   4. Implement optimized endpoints with caching and database optimizations")
    print("   5. Compare before/after performance metrics")
    
    print(f"\n🔚 Demo finished at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("Press Ctrl+C to stop the API server.")
    
    try:
        # Keep the demo running
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n👋 Demo stopped. Thank you!")

if __name__ == "__main__":
    main()
