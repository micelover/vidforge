from utils.core.config import DIR_PATH, DATA_PATH, SOURCE_PATH, UTILS_PATH
from utils.visual.video_clip import choose_clip_intro, choose_clip_body, make_video_clip
from utils.visual.intro.info_overlay import create_overlay
from utils.visual.part.product_overlay import dual_slide_overlay
from utils.visual.part.specs_overlay import create_specs
from utils.core.edit import get_audio_duration, open_ai_generation, find_videos, find_images
from utils.core.settings import PART_DURATION

from moviepy import (
    CompositeVideoClip, ImageClip, CompositeVideoClip, ColorClip, concatenate_videoclips 
)
import concurrent.futures
import random
import os
import json
import re




class Visual():
    def __init__(self, pipeline):
        self.dosis = f"{SOURCE_PATH}/font/Dosis/Dosis-VariableFont_wght.ttf"
        self.futura_bold = f"{SOURCE_PATH}/font/Futura Bold/Futura Bold.otf"
        self.open_sans = f"{SOURCE_PATH}/font/Open_Sans/OpenSans-Bold.ttf"
        self.nunito_bold = f"{SOURCE_PATH}/font/Nunito/Nunito-Bold.ttf"

        self.pipeline = pipeline

        with open(f'{UTILS_PATH}/prompts/part_segment_length.txt', 'r') as file:
            self.orignial_part_segment_length_prompt = file.read()

        self.video_size = (1280, 720)

    def preload_assets(self, folder):
        with concurrent.futures.ThreadPoolExecutor() as ex:
            imgs_future = ex.submit(find_images, folder)
            vids_future = ex.submit(find_videos, folder)
            images = imgs_future.result()
            videos = vids_future.result()
        valid_videos = [v for v in videos if os.path.getsize(v) > 1000]
        return images, valid_videos
    
    def build_intro(self, proj_paths, part_paths):
        visual_path = part_paths["media_dir"]

        srt_path = proj_paths["intro_srt"]
        intro_out_path = proj_paths["intro_visual"]

        audio_duration = get_audio_duration(proj_paths["intro_audio"])

        images, valid_videos = self.preload_assets(visual_path)

        all_intro_clips = []
        current_time = 0.0

        background = ColorClip(size=self.video_size, color=(0, 0, 0)).with_duration(audio_duration)

        while current_time < audio_duration:
            est_time = min(random.uniform(1.5, 2), audio_duration - current_time)

            if not valid_videos and not images:
                break

            if valid_videos:
                clip_info = choose_clip_intro(valid_videos, est_time, self.pipeline.keywords)
                if clip_info:
                    path, start, end = clip_info
                    clip = make_video_clip(path, start, end, est_time, current_time, self.video_size)
            else:
                random_img = random.choice(images)
                clip = ImageClip(random_img).resized(height=self.video_size[1])
                pos = ((self.video_size[0]-clip.w)//2, 0)
                clip = clip.with_position(pos).with_duration(est_time).with_start(current_time)

            all_intro_clips.append(clip)
            current_time += est_time

        info_overlay = create_overlay(srt_path)

        intro_video = CompositeVideoClip([background, *all_intro_clips, *info_overlay], size=self.video_size)
        intro_video.write_videofile(intro_out_path, fps=32, codec="libx264", threads=2, preset="ultrafast")

        print(f"✅ Assembled intro visual with duration {intro_video.duration:.2f} seconds.")

        intro_video.close()

        for clip in all_intro_clips:
            clip.close()

        return intro_out_path
    
    def select_part_intro_clips(self, duration, images, valid_videos):
        intro_clips = []
        current_time = 0.0
        while current_time < duration:
            est_time = min(2.25, duration - current_time)

            if not valid_videos and not images:
                break

            if random.random() < 0.95 and valid_videos:  
                clip_info = choose_clip_intro(valid_videos, est_time, self.pipeline.keywords)
                if clip_info:
                    path, start, end = clip_info
                    clip = make_video_clip(path, start, end, est_time, current_time, self.video_size)
                else:
                    continue

            else:  
                random_img = random.choice(images)

                clip = ImageClip(random_img).resized(height=self.video_size[1])
                pos = ((self.video_size[0]-clip.w)//2, 0)
                clip = clip.with_position(pos).with_duration(est_time).with_start(current_time)

            intro_clips.append(clip)
            current_time += est_time

        return intro_clips

    def select_part_body_clips(self, duration, part_plan, images, valid_videos):
        all_body_clips = []
        last_img = None

        USED_WINDOWS = {}  
        for i, segment in enumerate(part_plan):
            is_last = (i == len(part_plan) - 1)
                            
            sentence = segment["sentence"]
            clip_targets = [sentence]

            start_time = segment["start"]
            end_time = segment["end"]
            if is_last:
                end_time = duration

            est_time = end_time - start_time

            if not valid_videos and not images:
                break

            if random.random() < 0.95 and valid_videos:  
                clip_info = choose_clip_body(valid_videos, est_time, self.pipeline.keywords, USED_WINDOWS)
                if clip_info:
                    path, start, end = clip_info
                    clip = make_video_clip(path, start, end, est_time, start_time, self.video_size)
                else:
                    continue

            else:  
                random_img = random.choice(images)

                # 🔑 prevent same image twice in a row
                if random_img == last_img and len(images) > 1:
                    random_img = random.choice(
                        [img for img in images if img != last_img]
                    )

                last_img = random_img

                clip = ImageClip(random_img).resized(height=self.video_size[1])
                pos = ((self.video_size[0]-clip.w)//2, 0)
                clip = clip.with_position(pos).with_duration(est_time).with_start(start_time)

            all_body_clips.append(clip)

        return all_body_clips


    def build_visual_part(self, rank, product, paths):
        title, short_title = product.title, product.short_title

        base_path = paths["base"]
        visual_path = paths["media_dir"]

        intro_path = paths["intro_audio"]
        body_path = paths["body_audio"]
        words_srt_path = paths["body_words_srt"]
        sentences_srt_path = paths["body_sentences_srt"]

        intro_save_path = paths["intro_visual"]
        body_save_path = paths["body_visual"]

        intro_duration = get_audio_duration(intro_path)
        body_duration = get_audio_duration(body_path)

        images, valid_videos = self.preload_assets(visual_path)

        with open(sentences_srt_path, "r", encoding="utf-8") as f:
            sentences_srt_text = f.read().strip()

        segment_length_prompt = (self.orignial_part_segment_length_prompt
            .replace("{srt}", str(sentences_srt_text))
            .replace("{length_high}", PART_DURATION["high"])
        )
        response_data = open_ai_generation(segment_length_prompt, model="gpt-5-mini", temperature=0.25)
        if response_data:
            response_data = re.sub(r"^```(?:json)?|```$", "", response_data.strip(), flags=re.MULTILINE).strip()
            try:
                segment_data = json.loads(response_data)
            except Exception as e:
                print("[visual] ❌ JSON parse failed for visual planner:", response_data)

        print("SEGMENT DATA MADE:", segment_data)

        intro_background = ColorClip(size=self.video_size, color=(0, 0, 0)).with_duration(intro_duration)

        intro_clips = self.select_part_intro_clips(intro_duration, images, valid_videos)
        product_overlay = dual_slide_overlay(
            f"#{rank}",
            short_title,
            duration=intro_duration      
            )
        
        intro = CompositeVideoClip([intro_background, *intro_clips, product_overlay])

        body_background = ColorClip(size=self.video_size, color=(0, 0, 0)).with_duration(body_duration)

        body_clips = self.select_part_body_clips(body_duration, segment_data, images, valid_videos)
        spec_overlays, sound_effects = create_specs(words_srt_path, start=0) 

        body = CompositeVideoClip([body_background, *body_clips, *spec_overlays], size=self.video_size)
        intro.write_videofile(intro_save_path, fps=32, codec="libx264", threads=2, preset="ultrafast")

        body.write_videofile(body_save_path, fps=32, codec="libx264", threads=2, preset="ultrafast")

        # part_video.close()
        product_overlay.close()

        for clip in intro_clips:
            clip.close()

        for clip in body_clips:
            clip.close()

        return sound_effects


