"use client";

import { useState, useCallback } from "react";
import FileUploader from "@/components/FileUploader";
import FormatSelector from "@/components/FormatSelector";
import Header from "@/components/Header";
import Footer from "@/components/Footer";
import { convertFile, getCategoryForFormat, getFileExtension } from "@/lib/api";

type Status = "idle" | "uploading" | "converting" | "done" | "error";

export default function Home() {
  const [files, setFiles] = useState<File[]>([]);
  const [targetFormat, setTargetFormat] = useState("");
  const [status, setStatus] = useState<Status>("idle");
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [resultBlob, setResultBlob] = useState<Blob | null>(null);
  const [resultFilename, setResultFilename] = useState("");

  const sourceCategory = files.length > 0 ? getCategoryForFormat(getFileExtension(files[0].name)) : null;

  const handleFilesSelected = useCallback((newFiles: File[]) => {
    setFiles(newFiles);
    setTargetFormat("");
    setResultBlob(null);
    setStatus("idle");
    setError(null);
  }, []);

  const handleConvert = useCallback(async () => {
    if (!files.length || !targetFormat) return;

    setStatus("uploading");
    setProgress(0);
    setError(null);

    try {
      const blob = await convertFile(files[0], { targetFormat }, (p) => {
        setProgress(p);
        if (p >= 100) setStatus("converting");
      });

      const baseName = files[0].name.replace(/\.[^.]+$/, "");
      setResultBlob(blob);
      setResultFilename(`${baseName}.${targetFormat}`);
      setStatus("done");
    } catch (e) {
      setError(e instanceof Error ? e.message : "Conversion failed");
      setStatus("error");
    }
  }, [files, targetFormat]);

  const handleDownload = useCallback(() => {
    if (!resultBlob) return;
    const url = URL.createObjectURL(resultBlob);
    const a = document.createElement("a");
    a.href = url;
    a.download = resultFilename;
    a.click();
    URL.revokeObjectURL(url);
  }, [resultBlob, resultFilename]);

  const handleReset = useCallback(() => {
    setFiles([]);
    setTargetFormat("");
    setStatus("idle");
    setProgress(0);
    setError(null);
    setResultBlob(null);
  }, []);

  return (
    <>
      <Header />
      <main className="flex-1 max-w-3xl mx-auto w-full px-4 py-12">
        <h1 className="text-3xl font-bold text-center mb-2">
          Free Online File Converter
        </h1>
        <p className="text-center text-gray-500 mb-8">
          Convert images, videos, audio, and documents — fast and free.
        </p>

        {status === "idle" && (
          <div className="space-y-6">
            <FileUploader
              onFilesSelected={handleFilesSelected}
              multiple={false}
            />

            {files.length > 0 && (
              <div className="space-y-4">
                <div className="flex items-center gap-3 p-3 bg-gray-50 rounded-lg">
                  <span className="text-sm font-medium text-gray-700 truncate flex-1">
                    {files[0].name}
                  </span>
                  <span className="text-xs text-gray-400">
                    {(files[0].size / 1024 / 1024).toFixed(1)} MB
                  </span>
                  <button
                    onClick={handleReset}
                    className="text-gray-400 hover:text-gray-600"
                  >
                    &times;
                  </button>
                </div>

                <FormatSelector
                  selectedFormat={targetFormat}
                  onFormatChange={setTargetFormat}
                  sourceCategory={sourceCategory}
                />

                <button
                  onClick={handleConvert}
                  disabled={!targetFormat}
                  className="w-full py-3 px-6 rounded-lg text-white font-medium bg-blue-600 hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors"
                >
                  Convert
                </button>
              </div>
            )}
          </div>
        )}

        {(status === "uploading" || status === "converting") && (
          <div className="text-center space-y-4 py-12">
            <div className="w-full bg-gray-200 rounded-full h-3">
              <div
                className="bg-blue-600 h-3 rounded-full transition-all duration-300"
                style={{ width: `${status === "converting" ? 100 : progress}%` }}
              />
            </div>
            <p className="text-gray-600">
              {status === "uploading"
                ? `Uploading... ${progress}%`
                : "Converting..."}
            </p>
          </div>
        )}

        {status === "done" && (
          <div className="text-center space-y-6 py-12">
            <div className="text-green-600 text-5xl">&#10003;</div>
            <p className="text-lg font-medium">Conversion complete!</p>
            <button
              onClick={handleDownload}
              className="py-3 px-8 rounded-lg text-white font-medium bg-green-600 hover:bg-green-700 transition-colors"
            >
              Download {resultFilename}
            </button>
            <button
              onClick={handleReset}
              className="block mx-auto text-sm text-gray-500 hover:text-gray-700 mt-2"
            >
              Convert another file
            </button>
          </div>
        )}

        {status === "error" && (
          <div className="text-center space-y-4 py-12">
            <p className="text-red-600">{error}</p>
            <button
              onClick={handleReset}
              className="text-sm text-gray-500 hover:text-gray-700"
            >
              Try again
            </button>
          </div>
        )}
      </main>
      <Footer />
    </>
  );
}
