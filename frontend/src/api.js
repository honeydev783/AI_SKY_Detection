export async function processImage(imageFile, skyFile) {
  const formData = new FormData();
  formData.append("image", imageFile);
  formData.append("sky", skyFile);

  const res = await fetch("http://localhost:8000/process", {
    method: "POST",
    body: formData,
  });

  if (!res.ok) throw new Error("Processing failed");
  const blob = await res.blob();
  return URL.createObjectURL(blob);
}
