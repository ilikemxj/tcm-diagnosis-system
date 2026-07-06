import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision import transforms, models
from PIL import Image
import os
import numpy as np

class TongueAnalysisService:
    def __init__(self, model_dir):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model_dir = model_dir

        self._models = {}

        self.model_configs = {
            'fissure': ('best_fissure_model.pth', 2, False),
            'tooth_mark': ('best_toothmark_model.pth', 2, False),
            'tongue_color': ('best_tongue_color_model.pth', 3, False),
            'coating': ('best_tongue_coating_model.pth', 3, False),
            'multilabel': ('best_tongue_multilabel.pth', 20, True),
        }

        self.fissure_labels = {0: "轻度裂纹", 1: "重度裂纹"}
        self.tooth_labels = {0: "轻度齿痕", 1: "重度齿痕"}
        self.color_labels = {0: "红舌", 1: "淡红舌", 2: "淡白舌"}
        self.coating_labels = {0: "薄黄苔", 1: "薄白苔", 2: "黄厚苔"}

        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])

        self.multilabel_names = [
            "健康舌", "薄苔舌", "红舌", "紫舌", "胖大舌", "瘦舌", "红点舌",
            "裂纹舌", "齿痕舌", "白苔舌", "黄苔舌", "黑苔舌", "滑苔舌",
            "肾区凹", "肾区凸", "肝区凹", "肝区凸", "脾胃凹", "心肺凸", "心肺凹"
        ]

    def _get_model(self, name):
        if name not in self._models:
            filename, num_classes, is_multilabel = self.model_configs[name]
            if is_multilabel:
                model = models.resnet50(pretrained=False)
                model.fc = nn.Linear(model.fc.in_features, num_classes)
            else:
                model = models.resnet18(pretrained=False)
                model.fc = nn.Linear(model.fc.in_features, num_classes)
            path = os.path.join(self.model_dir, filename)
            model.load_state_dict(torch.load(path, map_location=self.device))
            model.to(self.device)
            model.eval()
            self._models[name] = model
        return self._models[name]

    def _predict_with_probs(self, model_name, image):
        model = self._get_model(model_name)
        with torch.no_grad():
            tensor = self.transform(image).unsqueeze(0).to(self.device)
            output = model(tensor)
            probs = F.softmax(output, dim=1).squeeze().cpu().numpy()
            pred = int(np.argmax(probs))
            entropy = float(-np.sum(probs * np.log(probs + 1e-10)))
            max_prob = float(probs[pred])
        return pred, probs, entropy, max_prob

    def _predict_multilabel(self, image):
        model = self._get_model('multilabel')
        with torch.no_grad():
            tensor = self.transform(image).unsqueeze(0).to(self.device)
            output = model(tensor)
            probs = torch.sigmoid(output).squeeze().cpu().numpy()
        return probs

    def analyze(self, image_path):
        image = Image.open(image_path).convert('RGB')

        fissure_pred, fissure_probs, fissure_entropy, fissure_conf = self._predict_with_probs('fissure', image)
        tooth_pred, tooth_probs, tooth_entropy, tooth_conf = self._predict_with_probs('tooth_mark', image)
        color_pred, color_probs, color_entropy, color_conf = self._predict_with_probs('tongue_color', image)
        coating_pred, coating_probs, coating_entropy, coating_conf = self._predict_with_probs('coating', image)

        result = {
            "fissure": self.fissure_labels[fissure_pred],
            "tooth_mark": self.tooth_labels[tooth_pred],
            "tongue_color": self.color_labels[color_pred],
            "coating": self.coating_labels[coating_pred],
            "confidence": {
                "fissure": {
                    "label": self.fissure_labels[fissure_pred],
                    "probability": round(fissure_conf, 4),
                    "entropy": round(fissure_entropy, 4),
                    "all_probs": {self.fissure_labels[i]: round(float(fissure_probs[i]), 4)
                                  for i in range(len(self.fissure_labels))}
                },
                "tooth_mark": {
                    "label": self.tooth_labels[tooth_pred],
                    "probability": round(tooth_conf, 4),
                    "entropy": round(tooth_entropy, 4),
                    "all_probs": {self.tooth_labels[i]: round(float(tooth_probs[i]), 4)
                                  for i in range(len(self.tooth_labels))}
                },
                "tongue_color": {
                    "label": self.color_labels[color_pred],
                    "probability": round(color_conf, 4),
                    "entropy": round(color_entropy, 4),
                    "all_probs": {self.color_labels[i]: round(float(color_probs[i]), 4)
                                  for i in range(len(self.color_labels))}
                },
                "coating": {
                    "label": self.coating_labels[coating_pred],
                    "probability": round(coating_conf, 4),
                    "entropy": round(coating_entropy, 4),
                    "all_probs": {self.coating_labels[i]: round(float(coating_probs[i]), 4)
                                  for i in range(len(self.coating_labels))}
                }
            }
        }

        multilabel_probs = self._predict_multilabel(image)
        threshold = 0.5
        active_indices = [i for i, p in enumerate(multilabel_probs) if p > threshold]
        result['advanced'] = [self.multilabel_names[i] for i in active_indices]
        result['multilabel_probs'] = {
            self.multilabel_names[i]: round(float(multilabel_probs[i]), 4)
            for i in range(len(self.multilabel_names))
        }

        return result