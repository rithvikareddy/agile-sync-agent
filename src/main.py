import os
from dotenv import load_dotenv
from services.agility_service import AgilityService
from templates.prompts import SYSTEM_PROMPT
import anthropic

load_dotenv()

api_key = os.getenv("ANTHROPIC_API_KEY")
if not api_key:
    raise ValueError("Missing ANTHROPIC_API_KEY in environment variables.")

anthropic_client = anthropic.Anthropic(api_key=api_key)
agility = AgilityService()

def execute_agent_sync_cycle():
    print("🤖 Starting Claude-powered AgileSync Agent...")
    
    current_scope = os.getenv("DIGITAL_AI_SCOPE_ID", "Scope:1001")
    features = agility.get_pi_features(scope_id=current_scope)
    
    # Mocking a developer sticky note dropped during visual planning session
    mocked_mural_stickies = [
        {
            "associated_feature_name": "User Profile Optimization",
            "raw_text": "implement jwt token validation on gateway to block unauthorized profile updates",
            "target_sprint": "Timebox:Sprint1"
        }
    ]
    
    for sticky in mocked_mural_stickies:
        # FIX: Correctly iterate through the list of mock features
        matched_feature = next((f for f in features if f["name"] == sticky["associated_feature_name"]), None)
        
        if not matched_feature:
            print(f"⚠️ Feature mismatch for: {sticky['associated_feature_name']}")
            continue
            
        print(f"🔄 Processing technical note for parent Feature: {matched_feature['name']}")
        
        formatted_user_content = f"""
        Please process the following assets:
        
        FEATURE NAME: {matched_feature['name']}
        FEATURE DESCRIPTION: {matched_feature['description']}
        BUSINESS VALUE: {matched_feature['business_value']}
        
        DEVELOPER STICKY NOTE: {sticky['raw_text']}
        """
        
        # If using a mock API key, we wrap the Claude call in a try/except to simulate success
        if "mock" in api_key:
            print("[MOCK WORKFLOW] Simulating Claude AI processing due to mock/placeholder API Key...")
            story_content_markdown = f"""
## Mural Sync: Dev Capability for {matched_feature['name']}
**Story:** 
- **As a** API Gateway Service
- **I want to** validate incoming JWT tokens on user profile endpoints
- **So that** unauthorized profile updates are rejected at the perimeter.

### Acceptance Criteria
- **Given** an unauthenticated request hits the gateway
- **When** a profile patch is attempted
- **Then** return a 401 Unauthorized status.
"""
        else:
            response = anthropic_client.messages.create(
                model="claude-3-5-sonnet-20240620", 
                max_tokens=1500,
                temperature=0.1,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": formatted_user_content}]
            )
            story_content_markdown = response.content.text
        
        story_title = f"Mural Sync: Dev Capability for {matched_feature['name']}"
        
        story_id = agility.create_user_story(
            parent_feature_id=matched_feature["id"],
            sprint_id=sticky["target_sprint"],
            title=story_title,
            description=story_content_markdown
        )
        print(f"✅ User Story fully mapped! Assigned Asset ID: {story_id}")
        print(f"\n--- Output Content ---\n{story_content_markdown}\n-----------------------------")


if __name__ == "__main__":
    execute_agent_sync_cycle()
