# services/nlu.py
import json
import logging
import asyncio
from pydantic import BaseModel, Field
from typing import List, Literal, Optional

# Correct import statement to align with our file structure
from services.gemini_nlu import get_llm_response

# Set up logging for the nlu module
logger = logging.getLogger(__name__)

# --- Pydantic Data Models for Structured Output ---
# This class is a best practice for defining the data schema.
class Entity(BaseModel):
    """Represents a single extracted entity from the user query."""
    type: str = Field(..., description="The type of the entity (e.g., 'crop', 'location', 'date').")
    value: str = Field(..., description="The value of the entity as a string.")

class NluResult(BaseModel):
    """Represents the structured NLU analysis of a user query."""
    # We've added 'pest_advice' to the list of acceptable intents.
    intent: Literal[
        "irrigation_advice", "weather_forecast", "seed_advice", 
        "financial_advice", "market_price_query", "pest_advice", "greeting", 
        "unknown"
    ] = Field(..., description="The intent of the user's query.")
    entities: List[Entity] = Field(default=[], description="A list of entities extracted from the query.")

# --- Global Prompt Constant ---
NLU_PROMPT_TEMPLATE = """
You are a Natural Language Understanding (NLU) service for an agricultural advisor. Your task is to analyze user queries and extract the user's **intent** and any relevant **entities**.

Critical points to be mentioned:
1. When asking about the market price, always include the crop type as a 'crop' entity.
2. When asking about the weather, include the location as a 'location' entity. The default location is Uttar Pradesh if not mentioned.
3. Be aware of colloquial terms and code-switched phrases (e.g., mixing Hindi and English) and extract the correct intent and entities.
4. If a query is a general greeting or an unknown topic, classify it as such and do not hallucinate entities.

1. **"intent"**: Classify the user's text into ONE of the following predefined intents:
    - irrigation_advice
    - weather_forecast
    - seed_advice
    - financial_advice
    - market_price_query
    - pest_advice
    - greeting
    - unknown (use this if the intent is unclear or not on this list)

2. **"entities"**: Extract any relevant entities. Possible entity types are:
    - crop (e.g., "गेहूं", "wheat", "rice")
    - location (e.g., "दिल्ली", "Delhi")
    - date (e.g., "today", "कल", "tomorrow")
    - financial_product (e.g., "loan", "subsidy")
    - pest (e.g., "insect", "कीड़ा")
    - time (e.g., "कब", "when")

Return ONLY the JSON object, with no other text or explanations.
---
## EXAMPLES ##
---
Text: "धान का बाजार भाव क्या है?"
JSON:
{{
  "intent": "market_price_query",
  "entities": [
    {{
      "type": "crop",
      "value": "धान"
    }}
  ]
}}
---
Text: "कल लखनऊ में मौसम कैसा रहेगा?"
JSON:
{{
  "intent": "weather_forecast",
  "entities": [
    {{
      "type": "date",
      "value": "कल"
    }},
    {{
      "type": "location",
      "value": "लखनऊ"
    }}
  ]
}}
---
Text: "What kind of loan can I get for my crops?"
JSON:
{{
  "intent": "financial_advice",
  "entities": [
    {{
      "type": "financial_product",
      "value": "loan"
    }},
    {{
      "type": "crop",
      "value": "crops"
    }}
  ]
}}
---
Text: "गेहूं में लगने वाले कीड़े से कैसे बचें?"
JSON:
{{
  "intent": "pest_advice",
  "entities": [
    {{
      "type": "crop",
      "value": "गेहूं"
    }},
    {{
      "type": "pest",
      "value": "कीड़े"
    }}
  ]
}}
---
Text: "hello there!"
JSON:
{{
  "intent": "greeting",
  "entities": []
}}
---
Text: "How do I become a pilot?"
JSON:
{{
  "intent": "unknown",
  "entities": []
}}
---
## END EXAMPLES ##
---
Now, analyze the following user text.
Text: "{user_query}"
JSON:
"""

async def analyze_query_with_gemini(user_query: str) -> Optional[NluResult]:
    """
    Uses an LLM to extract intent and entities from a user's query.
    """
    logger.info(f"Performing NLU on query: '{user_query}'")
    
    # Use the global constant to create the final prompt
    final_prompt = NLU_PROMPT_TEMPLATE.format(user_query=user_query)

    try:
        response_text = await get_llm_response(final_prompt, is_json=True)
        
        if not response_text:
            logger.error("NLU failed. LLM returned an empty response.")
            return NluResult(intent="unknown", entities=[])
        
        # We handle the potential markdown formatting from Gemini
        cleaned_text = response_text.strip("` \n").lstrip("json")
        parsed_json = json.loads(cleaned_text)
        
        # Use Pydantic to validate the parsed JSON against our schema
        nlu_result = NluResult(**parsed_json)
        
        logger.info(f"NLU result: {nlu_result.dict()}")
        return nlu_result
        
    except json.JSONDecodeError:
        logger.error(f"NLU failed. LLM returned invalid JSON: {response_text}")
        return NluResult(intent="unknown", entities=[])
    except Exception as e:
        logger.error(f"An error occurred during NLU processing: {e}", exc_info=True)
        return None

# --- Main Block for Demonstration ---
if __name__ == "__main__":
    async def main():
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        
        print("Starting Gemini-powered NLU service...")
        
        test_queries = [
            "धान का बाजार भाव क्या है?",
            "What is the best fertilizer for tomatoes?",
            "क्या कल बारिश होगी?",
            "Tell me about the government subsidies for farmers.",
            "hello",
            "What is a personal loan?",
            "गेहूं में लगने वाले कीड़े से कैसे बचें?",
        ]
        
        for query in test_queries:
            print(f"\nQuery: '{query}'")
            result = await analyze_query_with_gemini(query)
            if result:
                print("--- NLU Analysis ---")
                print(f"Detected Intent: {result.intent}")
                print("Extracted Entities:")
                for entity in result.entities:
                    print(f"  - Type: {entity.type}, Value: {entity.value}")
                print("--------------------")
            else:
                print("Failed to get NLU result. Please check logs for details.")

    asyncio.run(main())