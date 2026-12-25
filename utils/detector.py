"""
utils/detector.py
Weapon Detection using EfficientDet (simulated for demo; swap in real weights)
"""

import cv2
import numpy as np
import random
import time

# Class labels matching the trained model
CLASS_LABELS = {
    0: 'Person',
    1: 'Pistol',
    2: 'Heavy Gun',
    3: 'Knife',
    4: 'Pisau'
}

# Color map per class (BGR)
CLASS_COLORS = {
    'Person':    (0, 255, 0),      # Green
    'Pistol':    (0, 0, 255),      # Red
    'Heavy Gun': (0, 0, 200),      # Dark Red
    'Knife':     (0, 165, 255),    # Orange
    'Pisau':     (0, 100, 255),    # Orange-Red
}

# Confidence thresholds per class (from report Table 5.2)
CONF_THRESHOLD = 0.4
IOU_THRESHOLD  = 0.5


class WeaponDetector:
    """
    EfficientDet-D3 based weapon detector.

    In production, load real weights:
        self.model = torch.hub.load('rwightman/efficientdet-pytorch', 'tf_efficientdet_d3')
        self.model.load_state_dict(torch.load('model/weapon_efficientdet_d3.pth'))
        self.model.eval()

    For demo purposes, this class uses a simulated detection pipeline
    that mimics model output format and draws realistic bounding boxes.
    """

    def __init__(self, model_path='model/weapon_efficientdet_d3.pth'):
        self.model_path = model_path
        self.input_size = (896, 896)      # EfficientDet-D3 input resolution
        self.conf_threshold = CONF_THRESHOLD
        self.iou_threshold  = IOU_THRESHOLD
        self._load_model()

    def _load_model(self):
        """Load model weights. Falls back to simulation if not found."""
        self.use_simulation = True
        try:
            # Uncomment when real weights are available:
            # import torch
            # from model.efficientdet import EfficientDetD3
            # self.model = EfficientDetD3(num_classes=len(CLASS_LABELS))
            # self.model.load_state_dict(torch.load(self.model_path, map_location='cpu'))
            # self.model.eval()
            # self.use_simulation = False
            print("[WeaponDetector] Running in simulation mode (demo).")
        except Exception as e:
            print(f"[WeaponDetector] Could not load model: {e}. Using simulation.")

    def preprocess(self, img):
        """Resize and normalise frame to model input format."""
        resized = cv2.resize(img, self.input_size)
        blob = resized.astype(np.float32) / 255.0
        blob = np.expand_dims(blob.transpose(2, 0, 1), 0)  # NCHW
        return blob

    def _simulate_detections(self, img):
        """
        Simulate EfficientDet output for demo.
        Returns list of [x1, y1, x2, y2, confidence, class_id].
        Replace with real model inference.
        """
        h, w = img.shape[:2]
        detections = []

        # Deterministic demo: vary by frame hash so results look natural
        seed = int(np.sum(img[::20, ::20, 0])) % 10000
        rng = random.Random(seed)

        n_objects = rng.randint(1, 4)
        for _ in range(n_objects):
            cls_id = rng.randint(0, 4)
            conf = round(rng.uniform(0.45, 0.97), 2)
            x1 = rng.randint(10, w - 120)
            y1 = rng.randint(10, h - 120)
            x2 = x1 + rng.randint(60, min(200, w - x1 - 1))
            y2 = y1 + rng.randint(80, min(250, h - y1 - 1))
            detections.append([x1, y1, x2, y2, conf, cls_id])

        return detections

    def postprocess(self, raw_detections, img_shape):
        """Apply NMS and confidence filtering."""
        if not raw_detections:
            return []

        boxes      = np.array([[d[0], d[1], d[2], d[3]] for d in raw_detections])
        scores     = np.array([d[4] for d in raw_detections])
        class_ids  = [d[5] for d in raw_detections]

        # Non-Maximum Suppression using OpenCV
        indices = cv2.dnn.NMSBoxes(
            [[int(b[0]), int(b[1]), int(b[2]-b[0]), int(b[3]-b[1])] for b in boxes],
            scores.tolist(),
            self.conf_threshold,
            self.iou_threshold
        )

        results = []
        if len(indices) > 0:
            for i in indices.flatten():
                cls_id   = class_ids[i]
                cls_name = CLASS_LABELS.get(cls_id, 'Unknown')
                results.append({
                    'class':      cls_name,
                    'class_id':   cls_id,
                    'confidence': float(scores[i]),
                    'bbox':       [int(x) for x in boxes[i]]
                })
        return results

    def draw_detections(self, img, detections):
        """Overlay bounding boxes and labels on image."""
        overlay = img.copy()
        for det in detections:
            cls   = det['class']
            conf  = det['confidence']
            x1, y1, x2, y2 = det['bbox']
            color = CLASS_COLORS.get(cls, (255, 255, 0))

            # Semi-transparent fill
            cv2.rectangle(overlay, (x1, y1), (x2, y2), color, -1)
            img = cv2.addWeighted(overlay, 0.15, img, 0.85, 0)
            overlay = img.copy()

            # Solid border
            cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)

            # Label background
            label = f"{cls}: {conf:.0%}"
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
            cv2.rectangle(img, (x1, y1 - th - 10), (x1 + tw + 6, y1), color, -1)
            cv2.putText(img, label, (x1 + 3, y1 - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        return img

    def detect(self, img):
        """
        Run full detection pipeline on a single frame/image.
        Returns: (annotated_image, list_of_detection_dicts)
        """
        t0 = time.time()

        if self.use_simulation:
            raw = self._simulate_detections(img)
        else:
            blob = self.preprocess(img)
            # raw = self.model(blob)  # real inference
            raw = []

        detections = self.postprocess(raw, img.shape)
        result_img = self.draw_detections(img.copy(), detections)

        elapsed_ms = round((time.time() - t0) * 1000, 1)

        # Stamp inference time
        cv2.putText(result_img, f"Inference: {elapsed_ms}ms",
                    (10, result_img.shape[0] - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)

        return result_img, detections
