"""Decoding, RAW development and crops, using the study's settings."""
import hashlib
import io
import math

import numpy as np
from PIL import Image, UnidentifiedImageError

SIZE = 224
SHIFT = (1, 0)  # manuscript control: one column to the right, no padding
ARMS = {"AHD": 3, "VNG": 1}
RAW_SETTINGS = dict(use_camera_wb=True, use_auto_wb=False, no_auto_bright=True, output_bps=8,
                    output_color="sRGB", gamma=(2.4, 12.92), highlight_mode="Clip",
                    median_filter_passes=0, half_size=False, bright=1.0, user_flip=None)
PINNED = dict(rawpy="0.25.1", libraw="0.21.4")


class InputError(Exception):
    """The file cannot be analysed. The message is shown to the user."""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def crop_origin(width, height):
    """Python rounding (half to even), as in the study and torchvision CenterCrop."""
    return round((width - SIZE) / 2), round((height - SIZE) / 2)


def take_crop(rgb, x, y):
    height, width, _ = rgb.shape
    if not (0 <= x <= width - SIZE and 0 <= y <= height - SIZE):
        raise InputError(f"The {SIZE} x {SIZE} window at ({x}, {y}) leaves the {width} x {height} frame.")
    return np.ascontiguousarray(rgb[y:y + SIZE, x:x + SIZE])


def _require_size(width, height):
    if min(width, height) < SIZE:
        raise InputError(f"Image is {width} x {height}. The research preprocessing needs at least "
                         f"{SIZE} x {SIZE} pixels and never enlarges an image.")


def decode_standard(data):
    """Return (uint8 RGB array, notes). Matches PIL convert('RGB') as used upstream."""
    try:
        image = Image.open(io.BytesIO(data), formats=("JPEG", "PNG"))
        fmt, mode = image.format, image.mode
        _require_size(*image.size)
        if mode.startswith(("I", "F")):
            raise InputError(f"This {fmt} stores high-bit-depth data (mode {mode}). Only 8-bit images are supported, "
                             "because conversion would need an extra tone-mapping choice.")
        orientation = image.getexif().get(274, 1)
        notes = []
        if mode != "RGB":
            notes.append(f"Converted from {mode} to RGB" + (". Transparency was discarded." if "A" in mode or
                         "transparency" in image.info else "."))
        if orientation not in (0, 1):
            notes.append(f"EXIF orientation {orientation} was not applied, matching the upstream loaders.")
        if image.info.get("icc_profile"):
            notes.append("The embedded colour profile was not applied, matching the upstream loaders.")
        if getattr(image, "n_frames", 1) > 1:
            notes.append("Only the first frame was analysed.")
        rgb = np.asarray(image.convert("RGB"))
    except InputError:
        raise
    except UnidentifiedImageError:
        raise InputError("Not a readable JPEG or PNG file.") from None
    except Image.DecompressionBombError:
        raise InputError("The image has too many pixels to decode safely.") from None
    except Exception as e:
        raise InputError(f"The image is damaged or could not be decoded ({type(e).__name__}).") from None
    return rgb, dict(format=fmt, mode=mode), notes


def develop(data):
    """Develop one Bayer RAW file with AHD and VNG. Everything else is held fixed."""
    import rawpy
    libraw = ".".join(map(str, rawpy.libraw_version))
    if (rawpy.__version__, libraw) != (PINNED["rawpy"], PINNED["libraw"]):
        raise InputError(f"RAW mode needs rawpy {PINNED['rawpy']} with LibRaw {PINNED['libraw']}. "
                         f"Found rawpy {rawpy.__version__} with LibRaw {libraw}.")
    settings = dict(RAW_SETTINGS, output_color=rawpy.ColorSpace.sRGB, highlight_mode=rawpy.HighlightMode.Clip)
    frames = {}
    try:
        for arm, code in ARMS.items():
            algorithm = rawpy.DemosaicAlgorithm[arm]
            if algorithm.value != code or not algorithm.isSupported:
                raise InputError(f"This LibRaw build does not provide {arm}.")
            with rawpy.imread(io.BytesIO(data)) as raw:
                if arm == "AHD":
                    info = _require_bayer(raw)
                frames[arm] = raw.postprocess(demosaic_algorithm=algorithm, **settings)
    except (rawpy.LibRawError, rawpy.NotSupportedError) as e:
        detail = e.args[0].decode(errors="replace") if e.args and isinstance(e.args[0], bytes) else e
        raise InputError(f"LibRaw could not open or develop this file as RAW ({detail}).") from None
    a, v = frames["AHD"], frames["VNG"]
    if a.shape != v.shape or a.dtype != np.uint8 or a.ndim != 3 or a.shape[2] != 3:
        raise InputError("The two renders do not share an 8-bit RGB shape.")
    _require_size(a.shape[1], a.shape[0])
    return frames, info


def _require_bayer(raw):
    pattern = raw.raw_pattern
    if raw.num_colors != 3 or pattern is None or pattern.shape != (2, 2):
        raise InputError("Unsupported RAW: this study workflow needs a three-colour 2 x 2 Bayer sensor. "
                         "X-Trans, monochrome, linear and layered sensors are not supported.")
    cfa = "".join(chr(raw.color_desc[i]) for i in pattern.flat)
    if sorted(cfa) != list("BGGR"):
        raise InputError(f"Unsupported colour-filter pattern {cfa}.")
    wb = list(raw.camera_whitebalance)
    if min(wb[:3]) <= 0:
        raise InputError("The file has no usable camera white balance, which the pinned settings require.")
    return dict(cfa=cfa, camera_whitebalance=wb, flip=raw.sizes.flip)


def pixel_difference(a, b):
    """RGB RMSE in 8-bit code values and PSNR in dB with a peak of 255."""
    rmse = math.sqrt(np.mean((a.astype(np.float64) - b) ** 2))
    return dict(rmse=rmse, psnr_db=20 * math.log10(255 / rmse) if rmse else None,
                unit="8-bit code values, range 0-255, all pixels and channels pooled")


def png(array):
    out = io.BytesIO()
    Image.fromarray(array).save(out, "PNG")
    return out.getvalue()


def preview(rgb, box=640):
    image = Image.fromarray(rgb)
    image.thumbnail((box, box))
    out = io.BytesIO()
    image.save(out, "JPEG", quality=85)
    return out.getvalue()
