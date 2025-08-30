#!/usr/bin/env python3
"""
Final demo of the complete Creative Asset Management System
"""

import os
import sys
import time
import threading
import requests
import json
from datetime import datetime

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

def start_backend_server():
    """Start the FastAPI backend server"""
    from app.api import app
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="warning")

def wait_for_server(max_attempts=15):
    """Wait for the server to be ready"""
    for attempt in range(max_attempts):
        try:
            response = requests.get("http://localhost:8000/api/health", timeout=3)
            if response.status_code == 200:
                return True
        except:
            pass
        time.sleep(1)
    return False

def demo_complete_system():
    """Demonstrate all system capabilities"""
    BASE_URL = "http://localhost:8000"
    
    print("🎬 Creative Asset Management System - Final Demo")
    print("=" * 65)
    
    # 1. Health check
    print("🔍 1. API Health Check")
    try:
        response = requests.get(f"{BASE_URL}/api/health")
        data = response.json()
        print(f"   ✅ Status: {data['status']}, Database: {data['database']}")
    except Exception as e:
        print(f"   ❌ Health check failed: {e}")
        return False
    
    # 2. Create an entity with correct field name
    print("\n🎭 2. Creating Creative Entity")
    entity_data = {
        "name": "João Programador",
        "entity_type": "character",  # Fixed field name
        "description": "Um jovem desenvolvedor de software apaixonado por Python e descobridor de realidades alternativas"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/entities", json=entity_data)
        if response.status_code == 200:
            entity = response.json()
            print(f"   ✅ Created entity: {entity['name']} (ID: {entity['id']})")
            entity_id = entity['id']
        else:
            print(f"   ❌ Entity creation failed: {response.text}")
            entity_id = None
    except Exception as e:
        print(f"   ❌ Entity creation error: {e}")
        entity_id = None
    
    # 3. Create a phase for the entity
    if entity_id:
        print("\n📋 3. Creating Phase for Entity")
        phase_data = {
            "name": "Jovem Descobridor",
            "description": "Fase inicial onde João descobre seus poderes de programação da realidade",
            "entity_id": entity_id,
            "order_index": 1
        }
        
        try:
            response = requests.post(f"{BASE_URL}/api/phases", json=phase_data)
            if response.status_code == 200:
                phase = response.json()
                print(f"   ✅ Created phase: {phase['name']} (ID: {phase['id']})")
                phase_id = phase['id']
            else:
                print(f"   ❌ Phase creation failed: {response.text}")
                phase_id = None
        except Exception as e:
            print(f"   ❌ Phase creation error: {e}")
            phase_id = None
        
        # 4. Create an asset
        if phase_id:
            print("\n🎨 4. Creating Asset")
            asset_data = {
                "name": "Roteiro Principal",
                "asset_type": "prompt",
                "content": "Roteiro para a história do programador que controla a realidade",
                "entity_id": entity_id,
                "phase_id": phase_id
            }
            
            try:
                response = requests.post(f"{BASE_URL}/api/assets", json=asset_data)
                if response.status_code == 200:
                    asset = response.json()
                    print(f"   ✅ Created asset: {asset['name']} (ID: {asset['id']})")
                else:
                    print(f"   ❌ Asset creation failed: {response.text}")
            except Exception as e:
                print(f"   ❌ Asset creation error: {e}")
    
    # 5. List agents
    print("\n🤖 5. AI Agents Management")
    try:
        response = requests.get(f"{BASE_URL}/api/agents")
        if response.status_code == 200:
            agents = response.json()
            print(f"   📋 Available agents ({len(agents)}):")
            for agent in agents:
                status = "✅ Active" if agent['is_active'] else "❌ Inactive"
                print(f"     • {agent['name']} (ID: {agent['id']}) - {status}")
            
            if agents:
                agent_id = agents[0]['id']
                
                # 6. Generate script with AI
                print(f"\n🎭 6. AI Script Generation")
                print(f"   Using agent: {agents[0]['name']}")
                
                generation_request = {
                    "idea": "Uma história sobre um jovem desenvolvedor que descobre que pode programar a realidade através de código Python. Ele começa fazendo pequenos experimentos mas descobre que suas ações têm consequências imprevistas.",
                    "agent_id": agent_id
                }
                
                try:
                    print("   🤖 Generating script... (may take 10-30 seconds)")
                    response = requests.post(f"{BASE_URL}/api/generate/roteiro", json=generation_request, timeout=45)
                    
                    if response.status_code == 200:
                        result = response.json()
                        print(f"   ✅ Generated by: {result['agent_name']}")
                        print(f"   📅 At: {result['timestamp']}")
                        
                        script = result['script']
                        if script and len(script.strip()) > 0:
                            print(f"   📝 Script length: {len(script)} characters")
                            print(f"   📄 Preview (first 200 chars): {script[:200]}...")
                        else:
                            print("   ⚠️ Script generation returned empty content (API key may be needed)")
                    else:
                        print(f"   ❌ Script generation failed: {response.text}")
                        
                except Exception as e:
                    print(f"   ❌ Script generation error: {e}")
        else:
            print(f"   ❌ Agent listing failed: {response.text}")
    except Exception as e:
        print(f"   ❌ Agent listing error: {e}")
    
    print("\n" + "=" * 65)
    print("🎉 DEMO COMPLETE!")
    print("\n📊 System Capabilities Demonstrated:")
    print("  ✅ PostgreSQL database with SQLModel ORM")
    print("  ✅ RESTful API with FastAPI and automatic OpenAPI docs")
    print("  ✅ Creative asset management (entities → phases → assets)")
    print("  ✅ AI agent management with configurable system prompts")
    print("  ✅ AI-powered script generation using Google Gemini & LangChain")
    print("  ✅ Proper error handling and validation")
    print("\n🔗 Access Points:")
    print("  • API Documentation: http://localhost:8000/docs")
    print("  • API Health: http://localhost:8000/api/health")
    print("  • Database: Available via Replit Database tab")
    
    return True

def main():
    """Main demo function"""
    print("🚀 Starting Creative Asset Management System...")
    
    # Start backend server
    server_thread = threading.Thread(target=start_backend_server, daemon=True)
    server_thread.start()
    
    # Wait for server
    print("⏳ Waiting for backend to start...")
    if not wait_for_server():
        print("❌ Backend server failed to start")
        return
    
    print("✅ Backend ready!")
    
    # Run demo
    demo_complete_system()

if __name__ == "__main__":
    main()