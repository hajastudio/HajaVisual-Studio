#!/usr/bin/env python3
"""Test script to create sample projects and test the /api/projects endpoint"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_projects_endpoint():
    print("🧪 Testing Projects API Endpoint\n")
    
    # Sample projects data
    sample_projects = [
        {
            "name": "Epic Fantasy Adventure",
            "description": "A magical journey through enchanted lands with mythical creatures and ancient secrets.",
            "thumbnail_url": "https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=400",
            "status": "active"
        },
        {
            "name": "Sci-Fi Space Opera",
            "description": "Intergalactic battles and exploration of distant worlds in the far future.",
            "thumbnail_url": "https://images.unsplash.com/photo-1446776877081-d282a0f896e2?w=400",
            "status": "active"
        },
        {
            "name": "Modern Drama Series",
            "description": "Contemporary storylines exploring human relationships and social issues.",
            "status": "completed"
        },
        {
            "name": "Animation Project",
            "description": "Colorful animated series for family entertainment with memorable characters.",
            "thumbnail_url": "https://images.unsplash.com/photo-1518709268805-4e9042af2176?w=400",
            "status": "active"
        }
    ]
    
    # Create projects
    created_projects = []
    for i, project_data in enumerate(sample_projects, 1):
        try:
            print(f"🎬 Creating project {i}: {project_data['name']}")
            response = requests.post(f"{BASE_URL}/api/projects", json=project_data)
            
            if response.status_code == 200:
                project = response.json()
                created_projects.append(project)
                print(f"   ✅ Created project ID: {project['id']}")
            else:
                print(f"   ❌ Failed to create project: {response.status_code}")
                print(f"      Response: {response.text}")
                
        except requests.exceptions.RequestException as e:
            print(f"   ❌ Network error: {e}")
    
    print(f"\n📊 Created {len(created_projects)} projects successfully")
    
    # Test fetching all projects
    try:
        print("\n🔍 Fetching all projects...")
        response = requests.get(f"{BASE_URL}/api/projects")
        
        if response.status_code == 200:
            projects = response.json()
            print(f"✅ Successfully fetched {len(projects)} projects:")
            
            for project in projects:
                status_emoji = "🟢" if project['status'] == 'active' else "🔵" if project['status'] == 'completed' else "⚪"
                print(f"   {status_emoji} [{project['id']}] {project['name']} - {project['status']}")
                if project.get('thumbnail_url'):
                    print(f"      🖼️  Thumbnail: {project['thumbnail_url']}")
                    
        else:
            print(f"❌ Failed to fetch projects: {response.status_code}")
            print(f"   Response: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
    
    print("\n🎯 Test completed!")
    print("✨ Your React ProjectGallery should now display these projects!")

if __name__ == "__main__":
    test_projects_endpoint()