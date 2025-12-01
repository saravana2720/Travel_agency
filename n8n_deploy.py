import requests
import json
import os

class N8NIntegration:
    def __init__(self, n8n_webhook_url):
        self.n8n_webhook_url = n8n_webhook_url
    
    def trigger_travel_workflow(self, travel_data):
        """
        Trigger N8N workflow for additional processing
        """
        try:
            payload = {
                'action': 'travel_plan_created',
                'data': travel_data,
                'timestamp': datetime.now().isoformat()
            }
            
            response = requests.post(
                self.n8n_webhook_url,
                json=payload,
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 200:
                print("N8N workflow triggered successfully")
                return True
            else:
                print(f"N8N workflow failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"Error triggering N8N workflow: {str(e)}")
            return False

# Example usage
if __name__ == "__main__":
    n8n = N8NIntegration("https://your-n8n-instance.com/webhook/travel")
    
    sample_data = {
        'destination': 'Paris',
        'budget': 1500,
        'travelers': 2
    }
    
    n8n.trigger_travel_workflow(sample_data)