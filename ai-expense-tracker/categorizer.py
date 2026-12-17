import os
import json
import re
from dotenv import load_dotenv

load_dotenv()

CATEGORIES = [
    "Food",
    "Travel",
    "Bills",
    "Fun",
    "Health",
    "Shopping",
    "Other",
]

CATEGORY_RULES = {
    "Food": ["swiggy", "zomato", "lunch", "dinner", "breakfast", "coffee", "tea", "cafe", "restaurant", "biryani", "pizza", "groceries", "blinkit", "zepto", "bigbasket", "milk", "vegetables", "fruits"],
    "Travel": ["uber", "ola", "rapido", "metro", "bus", "train", "petrol", "fuel", "auto", "cab", "ticket", "airport"],
    "Shopping": ["amazon", "flipkart", "myntra", "shoes", "clothes", "shirt", "phone", "laptop", "earbuds", "headphones"],
    "Bills": ["electricity", "wifi", "internet", "recharge", "mobile", "rent", "water", "gas", "fiber"],
    "Fun": ["movie", "netflix", "spotify", "prime", "game", "concert", "bookmyshow"],
    "Health": ["pharmacy", "medicine", "doctor", "hospital", "gym", "clinic", "checkup"],
}


def _keyword_fallback(raw_text: str):
    match = re.search(r"(\d+(?:\.\d{1,2})?)", raw_text)
    if not match:
        return None, None, None

    amount = float(match.group(1))
    description = re.sub(r"\s+", " ", raw_text.replace(match.group(1), "")).strip(" -,:.")
    description = re.sub(r"^(?:paid|spent|bought|for|\s)+", "", description, flags=re.IGNORECASE).strip()
    if not description:
        description = "Expense"

    text = description.lower()
    category = "Other"
    for cat, keywords in CATEGORY_RULES.items():
        if any(kw in text for kw in keywords):
            category = cat
            break
    return description, amount, category


def parse_expense_text(raw_text: str):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_api_key_here":
        return _keyword_fallback(raw_text)

    try:
        from google import genai
        client = genai.Client(api_key=api_key)
        prompt = (
            f"Extract the expense details from this text: '{raw_text}'.\n"
            f"Choose the single best category from: {', '.join(CATEGORIES)}.\n"
            'Return ONLY valid JSON with keys: "description" (string), "amount" (number or null), "category" (string).'
        )
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        cleaned = response.text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        data = json.loads(cleaned)
        amount = data.get("amount")
        if amount is None:
            return None, None, None
        return str(data.get("description", "Expense")), float(amount), str(data.get("category", "Other"))
    except Exception:
        return _keyword_fallback(raw_text)