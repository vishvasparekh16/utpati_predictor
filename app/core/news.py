import requests
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
NEWS_API_KEY = os.getenv("NEWS_API_KEY")


class NewsIngestor:
    def __init__(self):
        self.url = f"https://newsapi.org/v2/top-headlines?country=us&apiKey={NEWS_API_KEY}"

    def fetch_news(self):
        try:
            res = requests.get(self.url)
            data = res.json()
            return [a["title"] for a in data.get("articles", []) if a.get("title")]
        except:
            return []

    def extract_scenarios_llm(self, headlines):
        if not headlines:
            return []

        prompt = f"""
        Extract economic or geopolitical scenarios from these headlines.
        Return ONLY a JSON list.

        Possible outputs:
        ["war", "inflation_up", "market_down", "market_up", "interest_rate_up"]

        Headlines:
        {headlines[:10]}
        """

        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}]
            )

            content = response.choices[0].message.content.strip()

            import json
            return json.loads(content)

        except:
            return []