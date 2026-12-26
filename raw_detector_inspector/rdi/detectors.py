"""The two released detectors, loaded and normalized as in the study."""
import runpy

from . import assets

THREADS = 2
INFO = {
    "UFD": dict(name="UniversalFakeDetect", architecture="CLIP ViT-L/14 image encoder + linear head",
                mean=[.48145466, .4578275, .40821073], std=[.26862954, .26130258, .27577711],
                files=["clip.pt", "head.pth", "model.py"], commit=assets.UFD_COMMIT),
    "CNN": dict(name="CNNDetection", architecture="ResNet-50, Blur+JPEG(0.5)",
                mean=[.485, .456, .406], std=[.229, .224, .225],
                files=["cnn.pth"], commit=assets.CNN_COMMIT),
}


def _load(key, directory):
    import torch
    paths = {n: str(assets.check(n, directory)) for n in INFO[key]["files"]}
    if key == "CNN":
        from torchvision.models import resnet50
        model = resnet50(weights=None, num_classes=1)
        model.load_state_dict(torch.load(paths["cnn.pth"], map_location="cpu", weights_only=True)["model"], strict=True)
        return model.eval()
    vision = runpy.run_path(paths["model.py"])["VisionTransformer"](224, 14, 1024, 24, 16, 768)
    state = torch.jit.load(paths["clip.pt"], map_location="cpu").state_dict()
    vision.load_state_dict({k[7:]: v for k, v in state.items() if k.startswith("visual.")})
    head = torch.nn.Linear(768, 1)
    head.load_state_dict(torch.load(paths["head.pth"], weights_only=True, map_location="cpu"))
    return torch.nn.Sequential(vision, head).eval()


class Detectors:
    """Call every method from one thread: torch thread settings are per thread."""

    def __init__(self, directory):
        self.directory = directory
        self.models, self.errors = {}, {}

    def load(self):
        import torch
        torch.set_num_threads(THREADS)
        for key in INFO:
            if key in self.models:
                continue
            try:
                self.models[key] = _load(key, self.directory)
                self.errors.pop(key, None)
            except Exception as e:
                self.errors[key] = str(e) if isinstance(e, assets.AssetError) else f"Could not load: {type(e).__name__}: {e}"

    def score(self, key, crop):
        """Return the float32 logit and sigmoid for a 224 x 224 uint8 RGB crop."""
        import torch
        from PIL import Image
        from torchvision import transforms as T
        prep = T.Compose([T.CenterCrop(224), T.ToTensor(), T.Normalize(INFO[key]["mean"], INFO[key]["std"])])
        x = prep(Image.fromarray(crop))[None]
        with torch.inference_mode():
            z = self.models[key](x)
            return dict(logit=z.item(), sigmoid=z.sigmoid().item())
