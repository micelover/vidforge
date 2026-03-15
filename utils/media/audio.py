from utils.core.config import DIR_PATH, DATA_PATH, SOURCE_PATH, UTILS_PATH
from utils.core.settings import INTRO_LENGTH, BODY_LENGTH
from utils.core.edit import open_ai_generation, open_ai_tts, create_srt_from_transcription, transcribe_audio

import os
from dotenv import load_dotenv
from datetime import datetime


load_dotenv()

class Audio():

    def __init__(self, pipeline):
        self.pipeline = pipeline

        now = datetime.now()
        self.year = now.year

        with open(f'{UTILS_PATH}/prompts/intro.txt', 'r') as file:
            self.orignial_intro_prompt = file.read()

        with open(f'{UTILS_PATH}/prompts/script.txt', 'r') as file:
            self.orignial_script_prompt = file.read()

        with open(f'{UTILS_PATH}/prompts/instructions/intro_instructions.txt', 'r') as file:
            self.intro_instructions = file.read()

        with open(f'{UTILS_PATH}/prompts/instructions/part_intro_instructions.txt', 'r') as file:
            self.part_intro_instructions = file.read()

        with open(f'{UTILS_PATH}/prompts/instructions/body_instructions.txt', 'r') as file:
            self.body_instructions = file.read()

    def generate_intro(self, product, count, paths):
        intro_prompt = (self.orignial_intro_prompt
            .replace("{product}", product)
            .replace("{count}", str(count))
            .replace("{year}", str(self.year))
            .replace("{intro_low}", INTRO_LENGTH["low"])
            .replace("{intro_high}", INTRO_LENGTH["high"])
        )
        intro_script = open_ai_generation(intro_prompt, model="gpt-4.1", temperature=0.5)

        intro_audio_path = paths["intro_audio"]
        intro_subtitles_path = paths["intro_srt"]
        open_ai_tts(script=intro_script, save_path=intro_audio_path, instructions=self.intro_instructions)

        self._generate_subtitles(intro_audio_path, word_save_path=intro_subtitles_path, sentence_save_path=None)

    def _generate_part_intro(self, save_path, rank, product):
        open_ai_tts(script=f"Number {rank}, {product.short_title}", save_path=save_path, instructions=self.part_intro_instructions)

    def _create_script(self, product, topic):
        script_prompt = (self.orignial_script_prompt
            .replace("{product}", topic)
            .replace("{price}", str(product.price))
            .replace("{low}", BODY_LENGTH["low"])
            .replace("{high}", BODY_LENGTH["high"])
        )
        script = open_ai_generation(script_prompt, model="gpt-4.1", temperature=0.5)

        product.script = script

    def _generate_body(self, script, save_path):
        open_ai_tts(script=script, save_path=save_path, instructions=self.body_instructions)

    def _generate_subtitles(self, audio_path, *, word_save_path=None, sentence_save_path=None):
        if not word_save_path and not sentence_save_path:
            return None
        
        return_words = word_save_path is not None
        return_sentences = sentence_save_path is not None

        transcription = transcribe_audio(audio_path)
 
        srt_dict = create_srt_from_transcription(transcription, return_words=return_words, return_sentences=return_sentences)
        if return_words:
            srt_dict["words"].save(word_save_path)

        if return_sentences:
            srt_dict["sentences"].save(sentence_save_path)

            print("Subtitles created successfully.")

    

    def generate_audio_part(self, product, rank, paths, topic):
        self._generate_part_intro(paths['intro_audio'], rank, product)

        self._create_script(product, topic)

        self._generate_body(product.script, paths['body_audio'])

        self._generate_subtitles(paths['body_audio'], word_save_path=paths['body_words_srt'], sentence_save_path=paths['body_sentences_srt'])




