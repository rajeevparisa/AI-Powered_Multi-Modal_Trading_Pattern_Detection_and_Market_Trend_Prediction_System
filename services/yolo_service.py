from ultralytics import YOLO
from typing import List, Dict, Any

class YOLOService:
    # Map class IDs to pattern names
    # Update this mapping based on your YOLO model's class definitions
    CLASS_TO_LABEL = {
        0: "Bullish Flag",
        1: "Bearish Flag",
        2: "Inverse H&S",
        3: "H&S",
        4: "Breakout",
        5: "Breakdown"
    }
    
    def __init__(self, model_path="models/yolo/best.pt"):
        try:
            self.model = YOLO(model_path)
            # Get class names from model if available
            if hasattr(self.model, 'names') and self.model.names:
                # Try to map model names to our labels
                for idx, name in self.model.names.items():
                    # Common pattern name mappings
                    name_lower = name.lower()
                    if 'bullish' in name_lower and 'flag' in name_lower:
                        self.CLASS_TO_LABEL[int(idx)] = "Bullish Flag"
                    elif 'bearish' in name_lower and 'flag' in name_lower:
                        self.CLASS_TO_LABEL[int(idx)] = "Bearish Flag"
                    elif 'inverse' in name_lower and ('head' in name_lower or 'h&s' in name_lower):
                        self.CLASS_TO_LABEL[int(idx)] = "Inverse H&S"
                    elif 'head' in name_lower and 'shoulder' in name_lower and 'inverse' not in name_lower:
                        self.CLASS_TO_LABEL[int(idx)] = "H&S"
                    elif 'breakout' in name_lower:
                        self.CLASS_TO_LABEL[int(idx)] = "Breakout"
                    elif 'breakdown' in name_lower:
                        self.CLASS_TO_LABEL[int(idx)] = "Breakdown"
        except Exception as e:
            print(f"Warning: Error loading YOLO model: {e}")
            self.model = None

    def detect(self, image_path: str) -> List[Dict[str, Any]]:
        if self.model is None:
            return []
        
        try:
            results = self.model(image_path)[0]
            detections = []

            for box in results.boxes:
                class_id = int(box.cls)
                label = self.CLASS_TO_LABEL.get(class_id, f"Class_{class_id}")
                
                detections.append({
                    "class": class_id,
                    "label": label,
                    "confidence": float(box.conf),
                    "bbox": box.xyxy.tolist()
                })
            return detections
        except Exception as e:
            print(f"YOLO detection error: {e}")
            return []
