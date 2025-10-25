import { useState } from "react";

export default function Upload() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [prediction, setPrediction] = useState("");
  const [loading, setLoading] = useState(false);

  const handleFileChange = (e) => {
    const selected = e.target.files[0];
    if (!selected) return;
    setFile(selected);
    setPreview(URL.createObjectURL(selected));
    setPrediction("");
  };

  const handlePredict = async () => {
    if (!file) return alert("Please upload a file first!");
    setLoading(true);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await fetch("http://localhost:8000/predict/", {
        method: "POST",
        body: formData,
      });

      const data = await res.json();

      if (res.ok && data.result) {
        setPrediction(`Prediction: ${data.result}`);
      } else if (data.error) {
        setPrediction(`Error: ${data.error}`);
      } else {
        setPrediction("Prediction failed!");
      }
    } catch (err) {
      console.error("Upload failed:", err);
      setPrediction("Upload failed!");
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setFile(null);
    setPreview(null);
    setPrediction("");
    setLoading(false);
  };

  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-gray-50 p-4">
      <h1 className="text-3xl font-bold mb-6 text-gray-800">
        Upload Image / Video
      </h1>

      <label className="w-full max-w-lg p-10 border-4 border-dashed border-gray-300 rounded-xl flex flex-col items-center justify-center cursor-pointer bg-white hover:border-blue-500 transition relative">
        {preview ? (
          file.type.startsWith("video") ? (
            <video src={preview} controls className="max-h-64 rounded-lg shadow" />
          ) : (
            <img src={preview} alt="preview" className="max-h-64 rounded-lg shadow" />
          )
        ) : (
          <>
            <p className="text-gray-400 mb-2">Drag & drop your file here</p>
            <p className="text-gray-400 text-sm">(or click to select)</p>
          </>
        )}
        <input
          type="file"
          accept="image/*,video/*"
          className="hidden"
          onChange={handleFileChange}
        />
      </label>

      <div className="flex space-x-4 mt-6">
        <button
          onClick={handlePredict}
          className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 transition flex items-center"
          disabled={loading}
        >
          {loading ? "Predicting..." : "Predict"}
        </button>
        <button
          onClick={handleReset}
          className="bg-gray-300 text-gray-700 px-6 py-2 rounded-lg hover:bg-gray-400 transition"
        >
          Reset
        </button>
      </div>

      {prediction && (
        <div className="mt-6 p-4 bg-white shadow rounded-lg w-full max-w-lg text-center text-gray-800 font-semibold">
          {prediction}
        </div>
      )}
    </div>
  );
}
