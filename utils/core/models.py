import torch
from ultralytics import YOLO
from transformers import CLIPModel, CLIPProcessor
from utils.core.config import DEVICE






_yolo = None
_clip_model = None
_clip_processor = None

def get_yolo():
    global _yolo
    if _yolo is None:
        _yolo = YOLO("yolov8n.pt")
    return _yolo

def get_clip():
    global _clip_model, _clip_processor
    if _clip_model is None:
        _clip_model = (
            CLIPModel
            .from_pretrained("openai/clip-vit-base-patch32")
            .to(DEVICE)
            .eval()
        )
        for p in _clip_model.parameters():
            p.requires_grad = False

        _clip_processor = CLIPProcessor.from_pretrained(
            "openai/clip-vit-base-patch32"
        )

    return _clip_model, _clip_processor

