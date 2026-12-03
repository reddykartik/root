from __future__ import annotations
import os
from pathlib import Path
import onnxruntime as ort
from io import BytesIO
from urllib import request
import numpy as np
from PIL import Image
import json

model_path = Path("hair_classifier_v1.onnx")
session = ort.InferenceSession(
  str(model_path),
  providers=["CPUExecutionProvider"],
)

in_name = session.get_inputs()[0].name
out_name = session.get_outputs()[0].name

def download_image(image_url: str) -> Image.Image:
  with request.urlopen(image_url, timeout=30) as response:
    return Image.open(BytesIO(response.read())).convert("RGB")

def prepare_image(image: Image.Image) -> np.ndarray:
  image = image.resize((200, 200), Image.Resampling.BILINEAR)
  array = np.asarray(image, dtype=np.float32) / 255.0
  array = (array - np.array([0.485, 0.456, 0.406], dtype=np.float32)) \
    / np.array([0.229, 0.224, 0.225], dtype=np.float32)
  return np.transpose(array, (2, 0, 1))[None, ...]

def predict_image_url(image_url: str) -> dict[str, object]:
  image = download_image(image_url)
  tensor = prepare_image(image)
  output = session.run(
    [out_name],
    {in_name: tensor},
  )[0]
  prob = float(output.reshape(-1)[0])
  return {
    "prob": round(prob, 6),
    "straight": prob >= 0.5,
  }

def lambda_handler(event: dict, context: object) -> dict[str, object]:
  del context
  payload = event
  if isinstance(event.get("body"), str):
    payload = json.loads(event["body"])
  result = predict_image_url(payload["image_url"])
  return {
    "statusCode": 200,
    "headers": {"Content-Type": "application/json"},
    "body": json.dumps(result),
  }


