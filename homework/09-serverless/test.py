## {{{ loading 
import os
from pathlib import Path
import onnxruntime as ort

model_path = Path("hair_classifier_v1.onnx")
session = ort.InferenceSession(
  str(model_path),
  providers=["CPUExecutionProvider"],
)

input_name = session.get_inputs()[0].name
output_name = session.get_outputs()[0].name
print(input_name)
print(output_name)
## }}}

## {{{ transforming
from io import BytesIO
from urllib import request

import numpy as np
from PIL import Image

def download_image(url):
  with request.urlopen(url, timeout=30) as response:
    return Image.open(BytesIO(response.read())).convert("RGB")

def prepare_image(image):
  image = image.resize((200, 200), Image.Resampling.BILINEAR)
  array = np.asarray(image, dtype=np.float32) / 255.0
  array = (array - np.array([0.485, 0.456, 0.406], dtype=np.float32)) / np.array(
    [0.229, 0.224, 0.225], dtype=np.float32
  )
  return np.transpose(array, (2, 0, 1))[None, ...]
## }}}

## {{{ testing image normalizing
image_path = Path("sample.jpeg")
with Image.open(image_path) as img:
  image = prepare_image(img)
print(image[0, 0, 0, 0].round(3))
## }}}

## {{{ some more probability testing
SAMPLE_URL = "https://habrastorage.org/webt/yf/_d/ok/yf_dokzqy3vcritme8ggnzqlvwa.jpeg"
output = session.run(
  ["output"],
  {"input": prepare_image(download_image(SAMPLE_URL))},
)[0]
print(output[0, 0].round(3))
## }}}

## {{{ lambda functions
from __future__ import annotations
import json

def predict_image_url(image_url: str) -> dict[str, object]:
  image = download_image(image_url)
  tensor = prepare_image(image)
  output = session.run(
    [output_name], 
    {input_name: tensor}
  )[0]
  probability = float(output.reshape(-1)[0])
  return {
    "straight_probability": round(probability, 6),
    "straight": probability >= 0.5,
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
## }}}

## {{{ smoke test
result = predict_image_url(SAMPLE_URL)
assert(0 <= result["straight_probability"] <= 1)
assert(isinstance(result["straight"], bool))
print(result)
## }}}
