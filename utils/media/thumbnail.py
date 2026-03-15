from utils.core.config import DIR_PATH, DATA_PATH, SOURCE_PATH, UTILS_PATH
from utils.core.settings import THUMBNAIL_IMG_FETCH_MAP
from utils.thumbnail.design1 import create_design1
from utils.thumbnail.design2 import create_design2
from utils.thumbnail.design3 import create_design3
from utils.thumbnail.images import get_images
from utils.core.edit import google_shopping_images

from datetime import datetime
from PIL import Image
import requests
import gc






impact = f"{SOURCE_PATH}/font/Impact-Font/impact.ttf"
anton = f"{SOURCE_PATH}/font/Anton/Anton-Regular.ttf"  
all_font_path = [impact, anton]

now = datetime.now()
year = now.year

def choose_design(product_title, product_names=None):
    probe_paths = get_images(
        product_title,
        product_names=product_names,
        fetch_count=6,
        num_images=2,
        workers=3
    )
    print("Probe paths for design choice:", probe_paths)

    tall = 0
    wide = 0

    design_name = "design1"  # default design

    for path in probe_paths:
        try:
            with Image.open(path) as img:
                aspect_ratio = img.height / img.width

                if aspect_ratio > 1.15:
                    tall += 1
                elif aspect_ratio < 0.85:
                    wide += 1
        except Exception as e:
            print(f"⚠️ Skipping probe image {path} for design choice, error: {e}")

    if tall >= 1:
        design_name = "design3"

    # if wide == 2:
    #     design_name = "design2"

    return design_name

def design1(product_title):
    img_info = THUMBNAIL_IMG_FETCH_MAP['design1']
    all_img = get_images(product_title, fetch_count=img_info[0], num_images=img_info[1])

    create_design1(
        product_images=all_img,
        output_path=f"{DATA_PATH}/thumbnail.png"
    )

def design2(product_title, count):
    img_info = THUMBNAIL_IMG_FETCH_MAP['design2']
    all_img = get_images(product_title, fetch_count=img_info[0], num_images=img_info[1])

    create_design2(
        product_images=all_img,
        count=count,
        output_path=f"{DATA_PATH}/thumbnail.png"
    )

def design3(product_title, product_names, count):
    img_info = THUMBNAIL_IMG_FETCH_MAP['design3']

    all_img = get_images(product_title, product_names=product_names, fetch_count=img_info[0], num_images=img_info[1], workers=2)
    print("all_img", all_img)

    create_design3(
        product_images=all_img,
        output_path=f"{DATA_PATH}/thumbnail.png"
    )

def generate_thumbnail(product_title, product_names=None):  

    # count = len(products)
    # product_names = [p.short_title for p in products if hasattr(p, 'short_title')]

    # design_name = choose_design(product_title, product_names=product_names)
    design_name = "design1"
    # print(f"Chosen design: {design_name}")
 
    # design_map = {
    #     "design1": lambda: design1(product_title),
    #     "design2": lambda: design2(product_title, count),
    #     "design3": lambda: design3(product_title, product_names, count),
    # }

    # if design_name in design_map:
    #     design_map[design_name]()
    # else:
    #     print("⚠️ Unknown design, falling back to design1")
    #     design1(product_title)

    design1(product_title)
    # design2(product_title, count)
    # design3(product_title, product_names, count)

    gc.collect()    
    return design_name





        


