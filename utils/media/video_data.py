from utils.core.config import DIR_PATH, DATA_PATH, SOURCE_PATH, UTILS_PATH
from utils.core.edit import open_ai_generation

import os
import json
import random
from datetime import datetime
import os





with open(f'{UTILS_PATH}/prompts/title.txt', 'r') as file:
    orignial_title_prompt = file.read()

with open(f'{UTILS_PATH}/prompts/description.txt', 'r') as file:
    orignial_description_prompt = file.read()

with open(f'{UTILS_PATH}/prompts/tags.txt', 'r') as file:
    orignial_tags_prompt = file.read()

def _format_timestamp(seconds: float) -> str:
    total_seconds = int(seconds)

    hours = total_seconds // 3600
    total_seconds %= 3600

    minutes = total_seconds // 60
    seconds = total_seconds % 60

    if hours > 0:
        return f"{hours}:{minutes:02d}:{seconds:02d}"
    else:
        return f"{minutes}:{seconds:02d}"
    
def _sanitize_text(text, max_len=95):
    return text.strip().replace("\n", " ")[:max_len]

def _generate_title(num, topic, year, design=None):
    title = f"[TOP {str(num)}] Best {topic}s  {str(year)}"

    title_prompt = (
        orignial_title_prompt
        .replace("{product}", topic)
        .replace("{year}", str(year))
        .replace("{number}", str(num))
    )
    title_response = open_ai_generation(title_prompt, model="gpt-5-mini", temperature=0.35)
    if title_response:
        title = title_response.strip().replace("\n", " ")[:65]

    if design == "design1":
        title += " - These Surprised Me"
    elif design == "design3":
        title += " - Experts Tested"


    return _sanitize_text(title, max_len=95)

def _generate_description(topic, year, products, timestamps):
    count = len(products)

    description_parts = []

    # Prepare prompt
    prompt = (
        orignial_description_prompt
        .replace("{product}", topic)
        .replace("{year}", str(year))
        .replace("{count}", str(count))
    )

    # AI-generated text
    description_response = open_ai_generation(
        prompt,
        model="gpt-5-mini",
        temperature=0.4
    )

    if description_response and isinstance(description_response, str):
        description_parts.append(description_response.strip()[:1250])

    description_parts.append("")  # blank line

    # Add product section
    for product in products:
        short_title = product.short_title
        affiliate_link = product.affiliate_link
        description_parts.append(f"✅ {short_title}\n{affiliate_link}\n")

    description_parts.append("")  # blank line

    # Add timestamps
    num_emoji_map = {
        "0": "0️⃣",
        "1": "1️⃣",
        "2": "2️⃣",
        "3": "3️⃣",
        "4": "4️⃣",
        "5": "5️⃣",
        "6": "6️⃣",
        "7": "7️⃣",
        "8": "8️⃣",
        "9": "9️⃣",
    }

    for idx, (title, timestamp) in enumerate(timestamps):
        number = len(timestamps) - idx 
        num_digits = [d for d in str(number)]

        emoji_num = ""
        for digit in num_digits:
            emoji_num += num_emoji_map[digit]

        formatted_timestamp = _format_timestamp(timestamp)

        display = f"{formatted_timestamp} → {title}"
        if title != "Intro":
            display = f"{formatted_timestamp} → {emoji_num} {title}"

        description_parts.append(display)

    disclaimer = '''
► Disclaimer ◄  
PrimeChoice Picks is a participant in the Amazon Services LLC Associates Program.  
As an Amazon Associate, I earn from qualifying purchases at no additional cost to you.
    '''
    
    description_parts.append(disclaimer.strip())  

    return "\n".join(description_parts)

def _generate_tags(topic, title):
    tags = ["best products", topic.lower()]

    tags_prompt = orignial_tags_prompt.replace("{title}", title).replace("{topic}", topic)
    try:
        tags_response = open_ai_generation(
            tags_prompt,
            model="gpt-5-mini",
            temperature=0.7,
        )
        tags_json = json.loads(tags_response)
        if isinstance(tags_json, dict) and "tags" in tags_json:
            tags = tags_json["tags"]
        elif isinstance(tags_json, list):
            tags = tags_json
        random.shuffle(tags)
    except Exception as e:
        print(f"[WARN] Failed to generate tags: {e}")

    return [t.strip().lower() for t in tags if 1 < len(t) < 50][:10]

def _create_pinned_comment():
    return "🔗 Product links: All items featured in this video are listed in the description."

def generate_data(topic, products, timestamps, design=None):
    current_date = datetime.now()
    year = current_date.year
    month = current_date.month
    day = current_date.day

    title = _generate_title(len(products), topic, year, design=design)

    description = _generate_description(topic, year, products, timestamps)

    tags = _generate_tags(topic, title)

    # print(f"Generated title: {title}")
    # print(f"Generated description: {description}")

    # pinned_comment = _create_pinned_comment()

    video_data = {
        "file": f"{DATA_PATH}/final.mp4",
        "title": title,
        "description": description,
        # "pinned_comment": pinned_comment,
        "tags": tags,
        "privacy_status": "unlisted"
    }

    return video_data
    # return 






