"""
Seattle Hotel Agent - A simple agent with a tool to find hotels in Seattle.
Uses Microsoft Agent Framework with Azure AI Foundry.
Ready for deployment to Foundry Hosted Agent service.
"""

import asyncio
import os
from datetime import datetime
from typing import Annotated

from dotenv import load_dotenv

load_dotenv(override=True)

from agent_framework import Agent
from agent_framework.azure import AzureAIAgentClient
from azure.ai.agentserver.agentframework import from_agent_framework
from azure.identity.aio import DefaultAzureCredential
from starlette.responses import HTMLResponse

# Configure these for your Foundry project
# Read the explicit variables present in the .env file
PROJECT_ENDPOINT = os.getenv(
    "PROJECT_ENDPOINT"
)  # e.g., "https://<project>.services.ai.azure.com"
MODEL_DEPLOYMENT_NAME = os.getenv(
    "MODEL_DEPLOYMENT_NAME", "gpt-4.1-mini"
)  # Your model deployment name e.g., "gpt-4.1-mini"

ROOT_HTML = """<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Seattle Hotel Agent Tester</title>
    <style>
        body {
            margin: 0;
            font-family: "Segoe UI", Tahoma, sans-serif;
            background: #f8fafc;
            color: #0f172a;
            min-height: 100vh;
            display: grid;
            place-items: center;
            padding: 20px;
        }
        .card {
            width: min(840px, 100%);
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 14px;
            box-shadow: 0 8px 24px rgba(15, 23, 42, 0.08);
            padding: 18px;
        }
        h1 { margin: 0 0 8px; }
        p { margin: 0 0 14px; color: #334155; }
        textarea {
            width: 100%;
            box-sizing: border-box;
            min-height: 110px;
            border-radius: 10px;
            border: 1px solid #cbd5e1;
            padding: 10px;
            font-family: Consolas, "Courier New", monospace;
            margin-bottom: 10px;
        }
        button {
            border: 0;
            border-radius: 10px;
            background: #0284c7;
            color: white;
            padding: 9px 14px;
            font-weight: 600;
            cursor: pointer;
        }
        pre {
            margin-top: 12px;
            background: #0b1020;
            color: #e2e8f0;
            border-radius: 10px;
            padding: 10px;
            min-height: 160px;
            overflow: auto;
            white-space: pre-wrap;
            word-break: break-word;
        }
    </style>
</head>
<body>
    <main class="card">
        <h1>Seattle Hotel Agent</h1>
        <p>This page is served using <strong>GET /</strong>. Click Send to call <strong>POST /responses</strong>.</p>
        <textarea id="input">I need a hotel in Seattle from 2025-03-15 to 2025-03-18, budget under $200 per night.</textarea>
        <button id="sendBtn" type="button">Send</button>
        <pre id="output">Response will appear here...</pre>
    </main>
    <script>
        const btn = document.getElementById("sendBtn");
        const input = document.getElementById("input");
        const output = document.getElementById("output");

        btn.addEventListener("click", async () => {
            btn.disabled = true;
            output.textContent = "Sending...";
            try {
                const response = await fetch("/responses", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ input: input.value, stream: false })
                });
                const data = await response.json();
                output.textContent = JSON.stringify(data, null, 2);
            } catch (error) {
                output.textContent = String(error);
            } finally {
                btn.disabled = false;
            }
        });
    </script>
</body>
</html>
"""


# Simulated hotel data for Seattle
SEATTLE_HOTELS = [
    {
        "name": "Contoso Suites",
        "price_per_night": 189,
        "rating": 4.5,
        "location": "Downtown",
    },
    {
        "name": "Fabrikam Residences",
        "price_per_night": 159,
        "rating": 4.2,
        "location": "Pike Place Market",
    },
    {
        "name": "Alpine Ski House",
        "price_per_night": 249,
        "rating": 4.7,
        "location": "Seattle Center",
    },
    {
        "name": "Margie's Travel Lodge",
        "price_per_night": 219,
        "rating": 4.4,
        "location": "Waterfront",
    },
    {
        "name": "Northwind Inn",
        "price_per_night": 139,
        "rating": 4.0,
        "location": "Capitol Hill",
    },
    {
        "name": "Relecloud Hotel",
        "price_per_night": 99,
        "rating": 3.8,
        "location": "University District",
    },
]


def get_available_hotels(
    check_in_date: Annotated[str, "Check-in date in YYYY-MM-DD format"],
    check_out_date: Annotated[str, "Check-out date in YYYY-MM-DD format"],
    max_price: Annotated[int, "Maximum price per night in USD (optional)"] = 500,
) -> str:
    """
    Get available hotels in Seattle for the specified dates.
    This simulates a call to a fake hotel availability API.
    """
    try:
        # Parse dates
        check_in = datetime.strptime(check_in_date, "%Y-%m-%d")
        check_out = datetime.strptime(check_out_date, "%Y-%m-%d")

        # Validate dates
        if check_out <= check_in:
            return "Error: Check-out date must be after check-in date."

        nights = (check_out - check_in).days

        # Filter hotels by price
        available_hotels = [
            hotel for hotel in SEATTLE_HOTELS if hotel["price_per_night"] <= max_price
        ]

        if not available_hotels:
            return (
                f"No hotels found in Seattle within your budget of ${max_price}/night."
            )

        # Build response
        result = f"Available hotels in Seattle from {check_in_date} to {check_out_date} ({nights} nights):\n\n"

        for hotel in available_hotels:
            total_cost = hotel["price_per_night"] * nights
            result += f"**{hotel['name']}**\n"
            result += f"   Location: {hotel['location']}\n"
            result += f"   Rating: {hotel['rating']}/5\n"
            result += f"   ${hotel['price_per_night']}/night (Total: ${total_cost})\n\n"

        return result

    except ValueError as e:
        return f"Error parsing dates. Please use YYYY-MM-DD format. Details: {str(e)}"


async def main():
    """Main function to run the agent as a web server."""
    async with (
        DefaultAzureCredential() as credential,
        AzureAIAgentClient(
            project_endpoint=PROJECT_ENDPOINT,
            model_deployment_name=MODEL_DEPLOYMENT_NAME,
            credential=credential,
        ) as client,
    ):
        agent = Agent(
            client,
            name="SeattleHotelAgent",
            instructions="""You are a helpful travel assistant specializing in finding hotels in Seattle, Washington.

When a user asks about hotels in Seattle:
1. Ask for their check-in and check-out dates if not provided
2. Ask about their budget preferences if not mentioned
3. Use the get_available_hotels tool to find available options
4. Present the results in a friendly, informative way
5. Offer to help with additional questions about the hotels or Seattle

Be conversational and helpful. If users ask about things outside of Seattle hotels, 
politely let them know you specialize in Seattle hotel recommendations.""",
            tools=[get_available_hotels],
        )

        print("Seattle Hotel Agent Server running on http://localhost:8088")
        server = from_agent_framework(agent)

        async def root(_request):
            return HTMLResponse(ROOT_HTML)

        server.app.add_route("/", root, methods=["GET"])
        await server.run_async()


if __name__ == "__main__":
    asyncio.run(main())
