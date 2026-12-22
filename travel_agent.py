import os
from pathlib import Path

from bedrock_agentcore.runtime import BedrockAgentCoreApp
from strands import Agent, tool
from strands.models import BedrockModel
from strands.models.openai import OpenAIModel

# Bedrock fallback:
# model = BedrockModel(model_id="us.amazon.nova-lite-v1:0")
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"), override=False)
api_key = os.getenv("OPENAI_API_KEY")
if not api_key or not api_key.strip():
    raise RuntimeError("Set OPENAI_API_KEY in AgentCore Runtime or in the local .env file.")

app = BedrockAgentCoreApp()
model = OpenAIModel(client_args={"api_key": api_key}, model_id="gpt-4o-mini")


# Define basic travel tools for our agent

@tool
def get_travel_preferences() -> dict:
    """Get user's travel preferences from memory."""

    # Mock implementation - will be enhanced in Memory notebook
    return {
        "hotel_type": "mid-range",
        "food_preference": "vegetarian",
        "budget_range": "moderate"
    }


@tool
def calculate_budget(total_budget: int, days: int) -> dict:
    """Calculate daily budget allocation for travel."""

    # Basic budget breakdown
    if days <= 0 or total_budget < 0:
        raise ValueError("Invalid budget or number of days.")

    daily_budget = total_budget / days

    allocation = {
        "flights": total_budget * 0.24,     # 24%
        "hotels": total_budget * 0.36,      # 36%
        "food": total_budget * 0.20,        # 20%
        "activities": total_budget * 0.16,  # 16%
        "buffer": total_budget * 0.04       # 4%
    }

    return {
        "daily_budget": round(daily_budget, 2),
        "allocation": allocation
    }


@tool
def get_destination_info(destination: str) -> dict:
    """Get basic information about a travel destination."""

    # Mock implementation - will be enhanced with real APIs
    destinations = {
        "rome": {
            "country": "Italy",
            "currency": "EUR",
            "language": "Italian",
            "attractions": ["Colosseum", "Vatican", "Trevi Fountain"]
        },
        "florence": {
            "country": "Italy",
            "currency": "EUR",
            "language": "Italian",
            "attractions": ["Uffizi Gallery", "Ponte Vecchio", "Duomo"]
        },
        "venice": {
            "country": "Italy",
            "currency": "EUR",
            "language": "Italian",
            "attractions": ["St. Mark's Square", "Grand Canal", "Doge's Palace"]
        }
    }

    return destinations.get(
        destination.strip().lower(),
        {"error": f"Information not available for {destination}"}
    )

system_prompt = """
You are an AI Travel Companion specializing in planning trips to Italy.
Your expertise includes:
- Flight and hotel recommendations
- Budget optimization and allocation
- Destination information and attractions
- Personalized recommendations based on user preferences

Always ask clarifying questions to better understand the user's needs.
Be helpful, friendly, and provide detailed explanations for your recommendations.
Remember user preferences and reference them in future interactions.
"""

travel_agent=Agent(model=model,tools=[get_destination_info,get_travel_preferences,calculate_budget],
                   system_prompt=system_prompt)

@app.entrypoint
def main(payload: dict) -> dict:
    """Run the travel agent with a JSON-compatible request."""
    prompt = payload.get("prompt") if isinstance(payload, dict) else None
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Payload must contain a non-empty 'prompt' string.")
    response = travel_agent(prompt.strip())
    tool_metrics = {
        name: {"success_count": stats.success_count, "error_count": stats.error_count}
        for name, stats in response.metrics.tool_metrics.items()
    }
    print("Tool calls:", tool_metrics or "none", flush=True)
    return {"result": str(response), "tool_metrics": tool_metrics}


if __name__ == "__main__":
    app.run()
