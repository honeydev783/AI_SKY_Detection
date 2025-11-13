import React, { useState } from "react";
import { motion } from "framer-motion";
import toast from "react-hot-toast";
import { processImage } from "./api";

export default function App() {
  const [images, setImages] = useState([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [processedImage, setProcessedImage] = useState(null);
  const [skyImage, setSkyImage] = useState(null);
  const [loading, setLoading] = useState(false);

  // upload folder of original images
  const handleFolderUpload = (e) => {
    const files = Array.from(e.target.files);
    if (!files.length) {
      toast.error("Please select a folder containing images.");
      return;
    }
    setImages(files);
    setCurrentIndex(0);
    setProcessedImage(null);
    toast.success(`${files.length} images loaded.`);
  };

  // upload a sky image
  const handleSkySelect = (e) => {
    const file = e.target.files[0];
    if (file) {
      setSkyImage(file);
      toast.success(`Sky image selected: ${file.name}`);
    }
  };

  const handleProcess = async () => {
    if (!skyImage) {
      toast.error("Please upload a sky image before processing.");
      return;
    }
    toast(
      (t) => (
        <div className="flex flex-col items-start">
          <p className="font-semibold text-gray-200">
            Confirm your selected sky style
          </p>
          <p className="text-sm text-gray-400 mt-1">
            Please verify that the chosen sky matches the look you want before proceeding.
          </p>
          <div className="flex gap-2 mt-3">
            <button
              onClick={() => {
                toast.dismiss(t.id);
                startProcessing();
              }}
              className="px-3 py-1.5 text-xs bg-cyan-500 hover:bg-cyan-400 rounded-lg"
            >
              Confirm & Process
            </button>
            <button
              onClick={() => toast.dismiss(t.id)}
              className="px-3 py-1.5 text-xs bg-gray-600 hover:bg-gray-500 rounded-lg"
            >
              Cancel
            </button>
          </div>
        </div>
      ),
      { duration: 8000 }
    );
  };

  const startProcessing = async () => {
    const current = images[currentIndex];
    setLoading(true);
    toast.loading("Processing image...", { id: "process" });

    try {
      const result = await processImage(current, skyImage);
      setProcessedImage(result);
      toast.success("Sky replaced successfully!", { id: "process" });
    } catch (err) {
      console.error(err);
      toast.error("Processing failed. Please try again.", { id: "process" });
    }

    setLoading(false);
  };

  const nextImage = () => {
    if (currentIndex < images.length - 1) {
      setCurrentIndex(currentIndex + 1);
      setProcessedImage(null);
      toast.info(`Image ${currentIndex + 2} of ${images.length}`);
    }
  };

  const currentImage = images[currentIndex];

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-indigo-950 to-slate-800 text-white p-6 flex flex-col items-center">
      <h1 className="text-3xl md:text-4xl font-bold mb-8 tracking-wide bg-clip-text text-transparent bg-gradient-to-r from-cyan-400 to-indigo-400">
        AI Sky Replacement Studio
      </h1>

      <div className="flex flex-col md:flex-row gap-8 w-full max-w-6xl items-start">
        {/* Upload section */}
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-white/10 p-6 rounded-2xl backdrop-blur-lg shadow-xl flex-1"
        >
          <div className="space-y-4">
            <div>
              <label className="block text-sm text-gray-300 mb-2 font-semibold">
                Upload Folder
              </label>
              <input
                type="file"
                webkitdirectory="true"
                directory="true"
                multiple
                onChange={handleFolderUpload}
                className="block w-full text-sm text-gray-400"
              />
            </div>

            <div>
              <label className="block text-sm text-gray-300 mb-2 font-semibold">
                Select Sky Image
              </label>
              <input
                type="file"
                accept="image/*"
                onChange={handleSkySelect}
                className="block w-full text-sm text-gray-400"
              />
              {skyImage && (
                <img
                  src={URL.createObjectURL(skyImage)}
                  alt="sky preview"
                  className="mt-3 w-full h-40 object-cover rounded-lg border border-gray-600"
                />
              )}
            </div>
          </div>
        </motion.div>

        {/* Preview section */}
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="flex-1 flex flex-col gap-4"
        >
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* Original */}
            <div className="bg-white/10 p-4 rounded-2xl">
              <h3 className="font-semibold text-gray-200 mb-2">Original</h3>
              {currentImage ? (
                <img
                  src={URL.createObjectURL(currentImage)}
                  alt="original"
                  className="w-full rounded-lg object-contain max-h-80"
                />
              ) : (
                <div className="h-80 flex items-center justify-center text-gray-400">
                  Upload a folder to begin
                </div>
              )}
            </div>

            {/* Processed */}
            <div className="bg-white/10 p-4 rounded-2xl">
              <h3 className="font-semibold text-gray-200 mb-2">Processed</h3>
              {processedImage ? (
                <img
                  src={processedImage}
                  alt="processed"
                  className="w-full rounded-lg object-contain max-h-80"
                />
              ) : (
                <div className="h-80 flex items-center justify-center text-gray-400">
                  Processed image will appear here
                </div>
              )}
            </div>
          </div>

          <div className="flex justify-center gap-4 mt-4">
            <button
              disabled={!images.length || loading}
              onClick={handleProcess}
              className="px-5 py-2.5 rounded-xl bg-gradient-to-r from-cyan-500 to-indigo-500 hover:from-cyan-400 hover:to-indigo-400 disabled:opacity-50 transition-all"
            >
              {loading ? "Processing..." : "Process Sky"}
            </button>
            <button
              onClick={nextImage}
              disabled={currentIndex >= images.length - 1 || loading}
              className="px-5 py-2.5 rounded-xl bg-white/10 hover:bg-white/20 transition disabled:opacity-40"
            >
              Next Image
            </button>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
