from utils.core.config import DIR_PATH, DATA_PATH, SOURCE_PATH, UTILS_PATH
from utils.core.settings import PRODUCT_LIMITS, KEYWORD_AMOUNT
from utils.core.edit import open_ai_generation
from utils.media.product_model import ProductItem

import os
from dotenv import load_dotenv
import requests
import ast



load_dotenv()

class ProductFetcher():

    def __init__(self, pipeline):
        self.pipeline = pipeline

        self.SERPAPI_API_KEY = os.getenv("SERPAPI_API_KEY")

        with open(f'{UTILS_PATH}/prompts/create_topic.txt', 'r') as file:
            self.orignial_create_topic_prompt = file.read()

        with open(f'{UTILS_PATH}/prompts/shorten_title.txt', 'r') as file:
            self.orignial_shorten_title_prompt = file.read()

        with open(f'{UTILS_PATH}/prompts/keyword.txt', 'r') as file:
            self.orignial_keyword_prompt = file.read()

    def generate_affiliate_link(self, asin, affiliate_tag):
        return f"https://www.amazon.com/dp/{asin}?tag={affiliate_tag}"

    def search_amazon(self, product_name, serpapi_key, sort_limits):
        all_results = []
        seen_asins = set()
        seen_urls = set()
        seen_titles = set()

        def normalize_title(t):
            return t.lower().strip().replace("-", "").replace(",", "")

        for sort_mode, limit in sort_limits.items():
            if limit <= 0:
                continue

            params = {
                "engine": "amazon",
                "amazon_domain": "amazon.com",
                "k": product_name,
                "api_key": serpapi_key,
                "sort_by": sort_mode
            }

            try:
                response = requests.get(
                    "https://serpapi.com/search",
                    params=params,
                    timeout=10
                )
                data = response.json()
            except Exception as e:
                print(f"Request failed for sort '{sort_mode}': {e}")
                continue

            results = data.get("organic_results", [])
            count = 0

            for item in results:
                asin = item.get("asin")
                url = item.get("link")
                title = item.get("title")

                if not asin or not title:
                    continue

                normalized = normalize_title(title)

                # 🚫 Duplicate filters
                if asin in seen_asins:
                    continue
                if url in seen_urls:
                    continue
                if normalized in seen_titles:
                    continue

                # Mark as seen
                seen_asins.add(asin)
                seen_urls.add(url)
                seen_titles.add(normalized)

                short_title_prompt = (
                    self.orignial_shorten_title_prompt
                    .replace("{title}", title)
                    .replace("{product_name}", product_name)
                )

                short_title = open_ai_generation(
                    short_title_prompt,
                    model="gpt-5-mini",
                    temperature=0.2
                )

                all_results.append({
                    "sort_by": sort_mode,
                    "title": title,
                    "short_title": short_title,
                    "price": item.get("price"),
                    "asin": asin,
                    "url": url,
                    "affiliate_link": self.generate_affiliate_link(asin, "logostudios-20")
                })

                count += 1
                if count >= limit:
                    break

        return all_results
    
    def generate_keywords(self, topic):
        keyword_prompt = (self.orignial_keyword_prompt
            .replace("{product}", topic)
            .replace("{low}", KEYWORD_AMOUNT["low"])
            .replace("{high}", KEYWORD_AMOUNT["high"])
        )
        keyword_str = open_ai_generation(keyword_prompt, model="gpt-4.1", temperature=0.25)
        keyword_arr = ast.literal_eval(keyword_str)

        keyword_arr.insert(0, topic)

        self.pipeline.keywords = keyword_arr

    def GetProduct(self, topic):     
        raw_results = self.search_amazon(topic, self.SERPAPI_API_KEY, PRODUCT_LIMITS)
        print(raw_results)

        self.pipeline.products = [ProductItem(**item) for item in raw_results]
        

            










