"""Run with backend/venv after installing httpx and caching the U2-Net weights."""
from io import BytesIO

import fitz
import numpy as np
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw
from psd_tools import PSDImage

from app.storage.local_storage import TEMP_DIR
from main import app


def verify_dark_gradient(client):
    navy = (6, 15, 38)
    y, x = np.ogrid[-90:90, -120:120]
    glow = np.clip(1 - np.hypot(x, y) / 78, 0, 1)
    rgb = np.array(navy) + glow[..., None] * (60, 130, 185)
    image = Image.fromarray(rgb.astype("uint8")).convert("RGBA")
    for opaque in (True, False):
        if not opaque:
            image.putalpha(Image.fromarray(np.where(glow > 0, 255, 0).astype("uint8")))
        buffer = BytesIO()
        image.save(buffer, "PNG")
        files = {"file": ("glow.png", buffer.getvalue(), "image/png")}

        def export(tool):
            response = client.post(f"/api/v1/process/{tool}", files=files)
            response.raise_for_status()
            return response.content

        svg = export("vectorize")
        assert (b'<rect ' in svg) == opaque
        if opaque:
            psd = PSDImage.open(BytesIO(export("export-psd")))
            assert len(psd) == 2
            assert psd[0].topil().convert("RGBA").tobytes() == image.tobytes()

        with fitz.open(stream=export("export-ai"), filetype="pdf") as doc:
            page = doc[0]
            paths = page.get_drawings()
            assert any(item[0] == "c" for path in paths for item in path["items"])
            assert not page.get_images()
            pix = page.get_pixmap(alpha=True)
            pixels = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, 4)
            assert pixels[pix.height // 2, pix.width // 2, 2] > 160
            if opaque:
                assert pixels[:, :, 3].min() == 255
                corners = pixels[::pix.height - 1, ::pix.width - 1, :3]
                assert np.abs(corners - navy).max() <= 6
                print(f"Navy gradient: {len(paths)} paths, fully opaque, corner {pix.pixel(0, 0)}")
            else:
                assert pix.pixel(0, 0)[3] == 0
                print("Transparent gradient: clear corner preserved")


def verify_presets(client, files):
    for tool in ("vectorize", "export-ai"):
        url = f"/api/v1/process/{tool}"
        assert client.post(url, files=files, params={"preset": "invalid"}).status_code == 422
        results = {}
        for preset in ("logo", "detailed", None):
            params = {"preset": preset} if preset else {}
            response = client.post(url, files=files, params=params)
            response.raise_for_status()
            if tool == "vectorize":
                assert b"<path" in response.content
                results[preset] = response.content
            else:
                with fitz.open(stream=response.content, filetype="pdf") as doc:
                    assert doc[0].get_drawings() and not doc[0].get_images()
                    results[preset] = doc[0].read_contents()
        assert results[None] == results["detailed"] != results["logo"]
        print(f"{tool}: logo and detailed passed, default matches detailed")


def verify_psd_layers(client):
    url = "/api/v1/process/export-psd"
    image = Image.new("RGBA", (180, 120))
    draw = ImageDraw.Draw(image)
    draw.ellipse((20, 10, 160, 95), fill=(10, 180, 140, 190))
    for has_text in (False, True):
        if has_text:
            for x in (48, 78, 108):
                draw.rectangle((x, 75, x + 15, 104), fill="yellow")
                draw.rectangle((x, 105, x + 15, 106), fill="red")
        buffer = BytesIO()
        image.save(buffer, "PNG")
        files = {"file": ("badge.png", buffer.getvalue(), "image/png")}
        response = client.post(url, params={"mode": "layers"}, files=files)
        response.raise_for_status()
        psd = PSDImage.open(BytesIO(response.content))
        names = ["Original (reference)", "Main artwork"]
        if has_text:
            names.append("Lettering")
        assert [layer.name for layer in psd] == names
        assert not psd[0].visible and all(layer.visible for layer in list(psd)[1:])
        assert all(layer.bbox == (0, 0, *image.size) for layer in psd)
        assert psd[0].topil().tobytes() == image.tobytes()
        if has_text:
            assert psd[1].topil().getpixel((50, 80))[3] == 0
            assert psd[2].topil().getpixel((50, 105)) == (255, 0, 0, 255)
            assert psd[2].topil().getpixel((90, 40))[3] == 0
        composite = np.array(psd.composite(force=True).convert("RGBA"))
        original = np.array(image)
        assert np.array_equal(composite[:, :, 3], original[:, :, 3])
        opaque = original[:, :, 3] == 255
        assert np.array_equal(composite[opaque], original[opaque])
    invalid = client.post(url, params={"mode": "invalid"}, files=files)
    assert invalid.status_code == 400 and "layers" in invalid.json()["detail"]
    print("PSD layers: lettering, no-lettering fallback and invalid mode passed")


def verify():
    image = Image.new("RGB", (240, 180), "white")
    ImageDraw.Draw(image).ellipse((55, 25, 185, 155), fill="red")
    buffer = BytesIO()
    image.save(buffer, "PNG")
    files = {"file": ("sample.png", buffer.getvalue(), "image/png")}
    before = set(TEMP_DIR.iterdir())
    with TestClient(app) as client:
        assert client.get("/health").json() == {"status": "healthy"}
        for ext, mime in (("psd", "image/vnd.adobe.photoshop"), ("ai", "application/postscript")):
            url = f"/api/v1/process/export-{ext}"
            response = client.post(url, files=files)
            response.raise_for_status()
            assert response.headers["content-type"] == mime
            assert f".{ext}" in response.headers["content-disposition"]
            data = response.content
            if ext == "psd":
                psd = PSDImage.open(BytesIO(data))
                assert [layer.name for layer in psd] == ["Background", "Foreground"]
                assert psd.size == image.size
                assert all(layer.bbox == (0, 0, *image.size) for layer in psd)
                assert psd[0].topil().convert("RGB").tobytes() == image.tobytes()
                low, high = psd[1].topil().getchannel("A").getextrema()
                assert low < high
                print(f"PSD: {len(data)} bytes, two aligned layers, alpha {low}-{high}")
            else:
                assert data.startswith(b"%PDF-")
                with fitz.open(stream=data, filetype="pdf") as doc:
                    assert len(doc) == 1 and not doc.is_repaired
                    paths = doc[0].get_drawings()
                    assert paths and not doc[0].get_images()
                    print(f"AI: {len(data)} bytes, {len(paths)} vector paths")
            assert client.post(url, files={"file": ("bad", b"x", "image/png")}).status_code == 400
            assert not set(TEMP_DIR.iterdir()) - before
        verify_psd_layers(client)
        verify_presets(client, files)
        verify_dark_gradient(client)
        assert not set(TEMP_DIR.iterdir()) - before


if __name__ == "__main__":
    verify()
