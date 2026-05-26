const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface ConvertOptions {
  targetFormat: string;
  quality?: number;
  resolution?: string;
  bitrate?: string;
}

export async function convertFile(
  file: File,
  options: ConvertOptions,
  onProgress?: (percent: number) => void
): Promise<Blob> {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("target_format", options.targetFormat);
  if (options.quality) formData.append("quality", String(options.quality));
  if (options.resolution) formData.append("resolution", options.resolution);
  if (options.bitrate) formData.append("bitrate", options.bitrate);

  const xhr = new XMLHttpRequest();
  return new Promise((resolve, reject) => {
    xhr.open("POST", `${API_BASE}/api/convert/`);
    xhr.responseType = "blob";

    xhr.upload.onprogress = (e) => {
      if (e.lengthComputable && onProgress) {
        onProgress(Math.round((e.loaded / e.total) * 100));
      }
    };

    xhr.onload = () => {
      if (xhr.status >= 200 && xhr.status < 300) {
        resolve(xhr.response);
      } else {
        reject(new Error(`Conversion failed: ${xhr.status}`));
      }
    };

    xhr.onerror = () => reject(new Error("Network error"));
    xhr.send(formData);
  });
}

export async function convertBatch(
  files: File[],
  options: ConvertOptions
): Promise<{ results: Array<{ filename: string; path: string }>; errors: Array<{ filename: string; error: string }> }> {
  const formData = new FormData();
  files.forEach((f) => formData.append("files", f));
  formData.append("target_format", options.targetFormat);
  if (options.quality) formData.append("quality", String(options.quality));
  if (options.resolution) formData.append("resolution", options.resolution);
  if (options.bitrate) formData.append("bitrate", options.bitrate);

  const resp = await fetch(`${API_BASE}/api/convert/batch`, {
    method: "POST",
    body: formData,
  });

  if (!resp.ok) throw new Error(`Batch conversion failed: ${resp.status}`);
  return resp.json();
}

export const FORMAT_CATEGORIES = {
  image: {
    label: "Image",
    formats: ["jpg", "png", "webp", "gif", "bmp", "tiff", "svg", "ico", "avif"],
  },
  video: {
    label: "Video",
    formats: ["mp4", "mov", "avi", "mkv", "webm", "flv", "wmv"],
  },
  audio: {
    label: "Audio",
    formats: ["mp3", "wav", "aac", "flac", "ogg", "wma", "m4a"],
  },
  document: {
    label: "Document",
    formats: ["docx", "pdf"],
  },
} as const;

export function getCategoryForFormat(ext: string): string | null {
  const e = ext.toLowerCase();
  for (const [cat, { formats }] of Object.entries(FORMAT_CATEGORIES)) {
    if ((formats as readonly string[]).includes(e)) return cat;
  }
  return null;
}

export function getFileExtension(filename: string): string {
  return filename.split(".").pop()?.toLowerCase() || "";
}
