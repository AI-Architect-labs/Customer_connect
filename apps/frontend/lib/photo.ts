/** The API stores photos at this size, so shrinking first loses nothing and uploads faster. */
const MAX_SIDE = 1920;
const MAX_BYTES = 5 * 1024 * 1024;

function encode(canvas: HTMLCanvasElement, type: string) {
  return new Promise<Blob | null>(resolve => canvas.toBlob(resolve, type, 0.9));
}

/** Shrinks phone photos below the API's size and megapixel limits, keeping their rotation. */
export async function preparePhoto(file: File): Promise<Blob> {
  let bitmap: ImageBitmap;
  try {
    bitmap = await createImageBitmap(file, { imageOrientation: "from-image" });
  } catch {
    throw new Error("This photo could not be opened. Choose a JPEG, PNG or WebP image.");
  }
  try {
    const scale = Math.min(1, MAX_SIDE / Math.max(bitmap.width, bitmap.height));
    if (scale === 1 && file.size <= MAX_BYTES) return file;
    const canvas = document.createElement("canvas");
    canvas.width = Math.max(1, Math.round(bitmap.width * scale));
    canvas.height = Math.max(1, Math.round(bitmap.height * scale));
    const context = canvas.getContext("2d");
    if (!context) throw new Error("This browser could not prepare the photo. Try a smaller image.");
    context.imageSmoothingQuality = "high";
    context.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
    // PNG and WebP can be transparent. Browsers that cannot write WebP return PNG instead.
    let photo = await encode(canvas, file.type === "image/jpeg" ? "image/jpeg" : "image/webp");
    if (!photo || photo.size > MAX_BYTES) {
      context.globalCompositeOperation = "destination-over";
      context.fillStyle = "white";
      context.fillRect(0, 0, canvas.width, canvas.height);
      photo = await encode(canvas, "image/jpeg");
    }
    if (!photo || photo.size > MAX_BYTES) throw new Error("This photo is too large. Choose a smaller image.");
    return photo;
  } finally {
    bitmap.close();
  }
}
