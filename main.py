from utils.core.config import DIR_PATH, DATA_PATH, SOURCE_PATH, UTILS_PATH
from utils.core.pipeline_data import PipelineData

from utils.media.build_paths import build_proj_paths, build_part_paths
from utils.media.product_fetcher import ProductFetcher
from utils.media.audio import Audio
from utils.media.media_fetcher import MediaFetcher
from utils.media.visual import Visual
from utils.media.assemble import assemble_intro, add_audio_to_visual, add_part_sfx, concat_part, concat_video
from utils.media.thumbnail import generate_thumbnail
from utils.media.video_data import generate_data
from utils.media.upload_video import get_authenticated_service, upload_video, set_thumbnail
from utils.media.category_picker import pick_topic

from concurrent.futures import ThreadPoolExecutor, as_completed
import random
import os
import shutil
import time

random.seed(time.time())
os.environ["TOKENIZERS_PARALLELISM"] = "false"


def run_audio_and_media(audio, media_fetcher, product, rank, part_paths, topic):
    with ThreadPoolExecutor(max_workers=2) as executor:
        audio_future = executor.submit(audio.generate_audio_part, product, rank, part_paths, topic)
        media_future = executor.submit(media_fetcher.fetch_for_product, product, media_dir=part_paths['media_dir'])

        audio_future.result()
        media_future.result()


def run_concat_and_thumbnail(pipeline, all_part_paths, final_video_path, topic, products):
    with ThreadPoolExecutor(max_workers=2) as executor:
        concat_future = executor.submit(
            concat_video,
            pipeline,
            all_part_paths,
            final_video_path,
        )
        thumbnail_future = executor.submit(generate_thumbnail, topic, products)

        concat_future.result()
        return thumbnail_future.result()

def generate_audio_worker(product, idx, total_products, pipeline):
    rank = total_products - idx
    part_paths = build_part_paths(base_dir=DATA_PATH, rank=rank)

    os.makedirs(part_paths['audio_dir'], exist_ok=True)

    local_audio = Audio(pipeline)
    local_audio.generate_audio_part(product, rank, part_paths)

    return rank

def main():
    if os.path.isdir(DATA_PATH): 
        shutil.rmtree(DATA_PATH)

    os.makedirs(DATA_PATH)
    os.makedirs(f"{DATA_PATH}/thumbnail/process")

    proj_paths = build_proj_paths()

    pipeline = PipelineData()
    topic = pick_topic()
    print(f"✅ Selected topic: {topic}")

    product_fetcher = ProductFetcher(pipeline)
    product_fetcher.GetProduct(topic)
    print("✅ Products fetched:", pipeline.products)

    product_fetcher.generate_keywords(topic)
    print("✅ Keywords Created:", pipeline.keywords)

    audio = Audio(pipeline)
    media_fetcher = MediaFetcher()
    visual = Visual(pipeline)

    all_part_paths = []

    audio.generate_intro(topic, len(pipeline.products), proj_paths)
    
    for idx, product in enumerate(pipeline.products):
        print("literation:", idx)
        rank = len(pipeline.products) - idx
        part_paths = build_part_paths(base_dir=DATA_PATH, rank=rank)

        os.makedirs(part_paths['audio_dir'], exist_ok=True)
        os.makedirs(part_paths['media_dir'], exist_ok=True)

        run_audio_and_media(audio, media_fetcher, product, rank, part_paths, topic)

        sound_effects = visual.build_visual_part(rank, product, part_paths)

        add_part_sfx(part_paths['body_audio'], sound_effects, part_paths['body_audio_sfx'])

        add_audio_to_visual(
            audio_path=part_paths['intro_audio'], 
            visual_path=part_paths['intro_visual'], 
            output_path=part_paths['intro_video']
        )
        add_audio_to_visual(
            audio_path=part_paths['body_audio_sfx'], 
            visual_path=part_paths['body_visual'], 
            output_path=part_paths['body_video']
        )

        concat_part([part_paths['intro_video'], part_paths['body_video']], part_paths['final_video'])

        all_part_paths.append((product.title, part_paths['final_video']))

        if rank == 1:
            visual.build_intro(proj_paths, part_paths)
            assemble_intro(proj_paths['intro_audio'], proj_paths['intro_visual'], proj_paths['intro_video'])

            all_part_paths.insert(0, ("Intro", proj_paths['intro_video']))

            os.remove(proj_paths['intro_audio'])
            os.remove(proj_paths['intro_srt'])
            os.remove(proj_paths['intro_visual'])

        shutil.rmtree(part_paths['base'])

    design = run_concat_and_thumbnail(
        pipeline,
        all_part_paths,
        proj_paths["final_video"],
        topic,
        pipeline.products,
    )

    for part in all_part_paths:
        os.remove(part[1])

    # design = generate_thumbnail(topic)
    print(f"[Main] ✅ Thumbnail made!")

    data = generate_data(topic, pipeline.products, pipeline.timestamps, design=design)
    print(f"[Main] ✅ Data made: {data}")

    # time.sleep(60)
    # data = {'file': '/Users/gladwynli/Documents/bots/fufuv2/data/final.mp4', 'title': '[TOP 3] Best Audio DACs 2026 - These Surprised Me', 'description': "We compared the leading audio DACs of 2026 to determine which one offers the best overall value. We tested them hands-on, focusing on sound performance, connectivity, and build quality. If you're shopping for an audio DAC, you're in the right place.\n\n✅ EPZ TP35\nhttps://www.amazon.com/dp/B0GDFYQG7Z?tag=logostudios-20\n\n✅ Fosi Audio ZD3\nhttps://www.amazon.com/dp/B0DHXH9RLZ?tag=logostudios-20\n\n✅ Fosi K5 Pro\nhttps://www.amazon.com/dp/B0BFHFSX4C?tag=logostudios-20\n\n\n0:00 → Intro\n0:12 → 3️⃣ EPZ TP35 PRO Mini Portable IEM DAC Hi-Fi Decoder Headphone Amplifier Dongle USB-C to 3.5/4.4mm Output with Dual CS43198 Chips, Supports High-Resolution 32bit/384khz Audio, EQ Adjustment and Mic Calls\n1:20 → 2️⃣ Fosi Audio ZD3 Desktop DAC Preamp, Fully Balanced Digital to Analog Audio Converter with ES9039Q2M for Home Stereo Amplifier, Bluetooth/USB/Optical/Coax/TV HDMI ARC Input, XLR/RCA Output with Remote\n2:30 → 1️⃣ Fosi Audio K5 Pro Gaming DAC Headphone Amplifier Mini Hi-Fi Stereo Digital-to-Analog Audio Converter USB Type C/Optical/Coaxial to RCA/3.5MM AUX for PS5/PC/MAC/Computer\n► Disclaimer ◄  \nPrimeChoice Picks is a participant in the Amazon Services LLC Associates Program.  \nAs an Amazon Associate, I earn from qualifying purchases at no additional cost to you.", 'tags': ['top audio gear', 'chord mojo 2 review', 'audio reviews', 'audiophile gear', 'topping d90se review', 'ifi hip dac 2 test', 'best dacs 2026', 'mqa dac review', 'schiit modius worth it', 'headphone setup'], 'privacy_status': 'unlisted'}

    youtube = get_authenticated_service()

    video_id = upload_video(youtube, data)
    print(f"[Main] ✅ Upload complete! Video ID: {video_id}")

    thumbnail_path = f"{DATA_PATH}/thumbnail.png"
    if os.path.exists(thumbnail_path):
        set_thumbnail(youtube, video_id, thumbnail_path)
    else:
        print("[Main] Skipping: file not found.", flush=True)
    print(f"[Main] ✅ Thumbnail uploaded!")

    # comment_id = add_pinned_comment(
    #     youtube,
    #     video_id,
    #     data.get("pinned_comment", "Links to products are in the description!")
    # )

if __name__ == "__main__":
    main()