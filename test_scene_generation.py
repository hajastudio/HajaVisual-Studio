#!/usr/bin/env python3
"""
Complete test of the scene generation endpoint
This test creates all necessary entities, phases, and assets, then tests scene generation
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

def create_test_data():
    """Create all test data needed for scene generation"""
    BASE_URL = "http://localhost:8000"
    
    print("🎬 Creating Test Data for Scene Generation")
    print("=" * 50)
    
    # 1. Create Character Entity
    print("\n👤 Creating Character Entity...")
    character_data = {
        "name": "José",
        "entity_type": "character",
        "description": "Jovem desenvolvedor de 25 anos, criativo e determinado"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/entities", json=character_data)
        if response.status_code == 200:
            character = response.json()
            character_id = character['id']
            print(f"   ✅ Created character: {character['name']} (ID: {character_id})")
        else:
            print(f"   ❌ Character creation failed: {response.text}")
            return None
    except Exception as e:
        print(f"   ❌ Character creation error: {e}")
        return None
    
    # 2. Create Phase for Character
    print("\n📋 Creating Character Phase...")
    phase_data = {
        "name": "Jovem",
        "description": "José em sua fase jovem como desenvolvedor iniciante",
        "entity_id": character_id,
        "order_index": 1
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/phases", json=phase_data)
        if response.status_code == 200:
            phase = response.json()
            phase_id = phase['id']
            print(f"   ✅ Created phase: {phase['name']} (ID: {phase_id})")
        else:
            print(f"   ❌ Phase creation failed: {response.text}")
            return None
    except Exception as e:
        print(f"   ❌ Phase creation error: {e}")
        return None
    
    # 3. Create Scenario Entity
    print("\n🏞️ Creating Scenario Entity...")
    scenario_data = {
        "name": "Escritório Moderno",
        "entity_type": "environment",
        "description": "Escritório de desenvolvimento de software moderno e minimalista"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/entities", json=scenario_data)
        if response.status_code == 200:
            scenario = response.json()
            scenario_id = scenario['id']
            print(f"   ✅ Created scenario: {scenario['name']} (ID: {scenario_id})")
        else:
            print(f"   ❌ Scenario creation failed: {response.text}")
            return None
    except Exception as e:
        print(f"   ❌ Scenario creation error: {e}")
        return None
    
    # 4. Create Style Entity
    print("\n🎨 Creating Style Entity...")
    style_data = {
        "name": "Cinematográfico Realista",
        "entity_type": "style",
        "description": "Estilo visual cinematográfico com realismo e profundidade"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/entities", json=style_data)
        if response.status_code == 200:
            style = response.json()
            style_id = style['id']
            print(f"   ✅ Created style: {style['name']} (ID: {style_id})")
        else:
            print(f"   ❌ Style creation failed: {response.text}")
            return None
    except Exception as e:
        print(f"   ❌ Style creation error: {e}")
        return None
    
    # 5. Create Assets for each entity
    print("\n📝 Creating Assets...")
    
    # Character asset
    character_asset = {
        "name": "José - Descrição Visual",
        "asset_type": "prompt",
        "content": "Jovem desenvolvedor brasileiro, 25 anos, cabelo castanho desarrumado, óculos modernos, expressão concentrada mas otimista, usando hoodie casual, postura relaxada mas atenta",
        "entity_id": character_id,
        "phase_id": phase_id
    }
    
    # Scenario asset
    scenario_asset = {
        "name": "Escritório - Ambiente",
        "asset_type": "prompt",
        "content": "Escritório moderno com múltiplos monitores, teclado mecânico, plantas pequenas, iluminação natural suave da janela, paredes brancas, decoração minimalista, atmosfera produtiva e inspiradora",
        "entity_id": scenario_id
    }
    
    # Style asset
    style_asset = {
        "name": "Estilo Cinematográfico",
        "asset_type": "prompt",
        "content": "Iluminação cinematográfica suave, composição em regra dos terços, profundidade de campo shallow, cores naturais com leve grading warm, atmosfera profissional e inspiradora",
        "entity_id": style_id
    }
    
    asset_ids = []
    for asset_data in [character_asset, scenario_asset, style_asset]:
        try:
            response = requests.post(f"{BASE_URL}/api/assets", json=asset_data)
            if response.status_code == 200:
                asset = response.json()
                asset_ids.append(asset['id'])
                print(f"   ✅ Created asset: {asset['name']} (ID: {asset['id']})")
            else:
                print(f"   ❌ Asset creation failed: {response.text}")
        except Exception as e:
            print(f"   ❌ Asset creation error: {e}")
    
    if len(asset_ids) < 3:
        print("   ❌ Not all assets created successfully")
        return None
    
    return {
        "character_id": character_id,
        "phase_id": phase_id,
        "scenario_id": scenario_id,
        "style_id": style_id
    }

def test_scene_generation(test_data):
    """Test the scene generation endpoint"""
    BASE_URL = "http://localhost:8000"
    
    print("\n🎬 Testing Scene Generation")
    print("=" * 40)
    
    scene_request = {
        "entity_id": test_data["character_id"],
        "phase_id": test_data["phase_id"],
        "scenario_entity_id": test_data["scenario_id"],
        "style_entity_id": test_data["style_id"]
    }
    
    try:
        print("🤖 Generating scene description... (may take 10-30 seconds)")
        response = requests.post(f"{BASE_URL}/api/generate/scene", json=scene_request, timeout=60)
        
        if response.status_code == 200:
            result = response.json()
            
            print("✅ Scene Generation Successful!")
            print(f"📅 Generated at: {result['timestamp']}")
            print(f"\n🎭 Scene Components:")
            print(f"   • Character: {result['entity_name']}")
            print(f"   • Phase: {result['phase_name']}")
            print(f"   • Scenario: {result['scenario_name']}")
            print(f"   • Style: {result['style_name']}")
            
            print(f"\n📋 Combined Prompt:")
            print("-" * 50)
            print(result['combined_prompt'])
            print("-" * 50)
            
            print(f"\n🎬 Generated Scene Description:")
            print("=" * 60)
            print(result['generated_description'])
            print("=" * 60)
            
            return True
        else:
            print(f"❌ Scene generation failed: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Scene generation error: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 Starting Scene Generation Test")
    print("=" * 60)
    
    # Start backend server
    print("⏳ Starting backend server...")
    server_thread = threading.Thread(target=start_backend_server, daemon=True)
    server_thread.start()
    
    # Wait for server
    if not wait_for_server():
        print("❌ Backend server failed to start")
        return
    
    print("✅ Backend ready!")
    
    # Create test data
    test_data = create_test_data()
    if not test_data:
        print("❌ Failed to create test data")
        return
    
    # Test scene generation
    success = test_scene_generation(test_data)
    
    if success:
        print(f"\n🎉 Scene Generation Test PASSED!")
        print(f"\n🚀 New Endpoint Available:")
        print(f"  • POST /api/generate/scene - Combines asset prompts and generates scene descriptions")
        print(f"  • Requires: entity_id, phase_id, scenario_entity_id, style_entity_id")
        print(f"  • Returns: Combined prompt + AI-generated scene description")
    else:
        print(f"\n❌ Scene Generation Test FAILED")

if __name__ == "__main__":
    main()