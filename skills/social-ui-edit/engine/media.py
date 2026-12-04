# [Modified by Gemini - 2026-12-04] Packaged for Gainmotion Skill #05 (social-ui-edit)
"""Frame-addressed media sources. Each clip owns one decoder shared by every placement."""
from collections import OrderedDict
import math

import cv2


VIDEO_EXTENSIONS = {".mp4", ".webm"}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


class Clip:
    def __init__(self, path):
        self.path = path
        self.capture = cv2.VideoCapture(str(path))
        self.fps = self.capture.get(cv2.CAP_PROP_FPS)
        self.count = int(self.capture.get(cv2.CAP_PROP_FRAME_COUNT))
        self.size = tuple(int(self.capture.get(p)) for p in
                          (cv2.CAP_PROP_FRAME_WIDTH, cv2.CAP_PROP_FRAME_HEIGHT))
        if not self.capture.isOpened() or min(self.count, self.fps, *self.size) <= 0:
            raise ValueError(f"Cannot decode {path}")
        self.next_index = 0
        self.cache = OrderedDict()

    def indices(self, spec, elapsed):
        position = max(0, spec.get("start_sec", 0) + elapsed * spec.get("speed", 1)) * self.fps
        last = self.count - 1
        if spec.get("pingpong") and last:
            position = last - abs(position % (2 * last) - last)
        elif spec.get("loop"):
            position %= self.count
        else:
            position = min(last, position)
        lo = math.floor(position + 1e-8)
        hi = (lo + 1) % self.count if spec.get("loop") else min(last, lo + 1)
        return lo, hi, round(max(0, position - lo), 4)

    def frame(self, index):
        if index not in self.cache:
            if index != self.next_index:
                self.capture.set(cv2.CAP_PROP_POS_FRAMES, index)
            ok, bgr = self.capture.read()
            if not ok:
                raise ValueError(f"Cannot read frame {index} from {self.path}")
            self.next_index = index + 1
            self.cache[index] = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            if len(self.cache) > 8:
                self.cache.popitem(last=False)
        return self.cache[index]

    def sample(self, indices):
        lo, hi, weight = indices
        first = self.frame(lo)
        if not weight or lo == hi:
            return first
        return cv2.addWeighted(first, 1 - weight, self.frame(hi), weight, 0)
