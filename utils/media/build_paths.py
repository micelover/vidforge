from utils.core.config import DATA_PATH
import os






def build_proj_paths():
    return {
        "intro_audio": os.path.join(DATA_PATH, "intro.wav"),
        "intro_srt": os.path.join(DATA_PATH, "intro.srt"),
        "intro_visual": os.path.join(DATA_PATH, "intro_visual.mp4"),

        "intro_video": os.path.join(DATA_PATH, "intro.mp4"),

        "final_video": os.path.join(DATA_PATH, "final.mp4")
    }

def build_part_paths(base_dir, rank):
    base = os.path.join(base_dir, f"product_{rank}")

    return {
        "base": base,
        "audio_dir": os.path.join(base, "audio"),
        "visual_dir": os.path.join(base, "visual"),
        "media_dir": os.path.join(base, "visual", "media"),

        "intro_audio": os.path.join(base, "audio", "intro.wav"),
        "body_audio": os.path.join(base, "audio", "body.wav"),
        "body_audio_sfx": os.path.join(base, "audio", "body_sfx.wav"),

        "body_words_srt": os.path.join(base, "audio", "body_words.srt"),
        "body_sentences_srt": os.path.join(base, "audio", "body_sentences.srt"),

        "intro_visual": os.path.join(base, "visual", "intro.mp4"),
        "body_visual": os.path.join(base, "visual", "body.mp4"),

        "intro_video": os.path.join(base, "intro.mp4"),
        "body_video": os.path.join(base, "body.mp4"),

        "video": os.path.join(base, "video.mp4"),
        "final_video": os.path.join(DATA_PATH, f"product_{rank}.mp4")
    }