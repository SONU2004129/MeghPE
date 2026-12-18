from collections import Counter
from pathlib import Path
from typing import Literal

from PIL import Image
from reportlab.graphics import renderPDF
from svglib.svglib import svg2rlg
import vtracer
from app.ai_models.base_model import BaseAIModel
from app.storage.local_storage import LocalStorage

VectorPreset = Literal["logo", "detailed"]


class VectorizeModel(BaseAIModel):
    """Trace images into editable SVG and PDF paths with VTracer."""

    def __init__(self):
        super().__init__()
        self.is_loaded = True

    def load_model(self) -> None:
        pass

    def process_image(self, image: Image.Image, preset: VectorPreset = "detailed", **kwargs) -> str:
        # Only opaque canvases need a backing fill. Never flatten transparent artwork.
        if image.mode == "RGBA" and image.getextrema()[3][0] == 255:
            image = image.convert("RGB")
        detailed = preset == "detailed"
        width, height = image.size
        if width * height < 4_000_000:
            # Reserve 3x tracing for small artwork to bound path counts and memory.
            scale = 3 if detailed and width * height <= 512 * 512 else 2
            image = image.resize((width * scale, height * scale), Image.Resampling.LANCZOS)

        # Tiny adjacent color changes can merge an entire gradient into one
        # VTracer region. Group nearby shades first, keeping alpha untouched.
        background = self._border_color(image) if image.mode == "RGB" else None
        anchor = background or (0, 0, 0)
        step = 4 if detailed else 16
        palette = [
            max(0, min(255, base + step * round((value - base) / step)))
            for base in anchor for value in range(256)
        ]
        if image.mode == "RGBA":
            palette.extend(range(256))
        image = image.point(palette)

        temp_in = LocalStorage.get_temp_path(prefix="vt_in_", ext=".png")

        temp_out = LocalStorage.get_temp_path(prefix="vt_out_", ext=".svg")

        try:
            image.save(temp_in, format="PNG")
            vtracer.convert_image_to_svg_py(
                temp_in,
                temp_out,
                colormode="color",
                hierarchical="stacked" if detailed else "cutout",
                mode="spline",
                filter_speckle=2 if detailed else 4,
                color_precision=7 if detailed else 5,
                layer_difference=8 if detailed else 24,
                corner_threshold=60,
                length_threshold=4.0,
                max_iterations=10,
                splice_threshold=45,
                path_precision=4,
            )
            if background is not None:
                self._add_background(Path(temp_out), image.size, background)
            return temp_out
        except Exception:
            LocalStorage.delete_file(temp_out)
            raise
        finally:
            # Clean up the intermediate input file
            LocalStorage.delete_file(temp_in)

    @staticmethod
    def _border_color(image: Image.Image) -> tuple[int, int, int]:
        # Cutout paths can expose the page between curves. Paint the most
        # frequent border color underneath them in both the SVG and the PDF.
        w, h = image.size
        border = Counter()
        for box in ((0, 0, w, 1), (0, h - 1, w, h), (0, 0, 1, h), (w - 1, 0, w, h)):
            border.update(image.crop(box).get_flattened_data())
        return border.most_common(1)[0][0]

    @staticmethod
    def _add_background(svg_path: Path, size: tuple[int, int], rgb: tuple[int, int, int]) -> None:
        w, h = size
        color = "#%02x%02x%02x" % rgb
        rect = f'<rect width="{w}" height="{h}" fill="{color}"/>'
        # Insert into VTracer's SVG without parsing or rewriting the path data.
        svg = svg_path.read_bytes()
        start = svg.index(b">", svg.index(b"<svg")) + 1
        with svg_path.open("wb") as output:
            output.write(svg[:start])
            output.write(b"\n" + rect.encode("ascii"))
            output.write(memoryview(svg)[start:])

    def export_ai(self, image: Image.Image, output_path: str, preset: VectorPreset = "detailed") -> None:
        """Write traced paths as a PDF-compatible Illustrator download."""
        svg_path = self.process_image(image, preset=preset)
        try:
            drawing = svg2rlg(svg_path)
            if drawing is None or not drawing.contents:
                raise ValueError("No vector drawing was generated")
            renderPDF.drawToFile(drawing, output_path)
        finally:
            LocalStorage.delete_file(svg_path)

    def unload_model(self) -> None:
        pass
