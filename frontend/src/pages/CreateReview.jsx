
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import api from "../services/api";

// Create Review functional component
function CreateReview() {

  // Used to navigate programmatically after review submission
  const navigate = useNavigate();

  // Stores the selected input method: text or pdf
  const [inputMode, setInputMode] = useState("text");

  // Stores disease, medicine and patient review details
  const [formData, setFormData] = useState({
    disease: "",
    medicine: "",
    review: "",
  });

  // Stores the selected PDF file
  const [file, setFile] = useState(null);

  // Tracks whether PDF extraction is in progress
  const [extracting, setExtracting] = useState(false);

  // Tracks whether PDF text has been successfully extracted
  const [extracted, setExtracted] = useState(false);

  // Tracks whether review submission is in progress
  const [loading, setLoading] = useState(false);

  // Stores error and success messages
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");


  // -----------------------------------------
  // 1. HANDLE INPUT CHANGES
  // -----------------------------------------

  // Called whenever the user types in an input field
  const handleChange = (e) => {

    // Extract input field name and its current value
    const { name, value } = e.target;

    // Update only the changed field
    // Spread operator preserves the other existing values
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
  };


  // -----------------------------------------
  // 2. SWITCH INPUT MODE
  // -----------------------------------------

  // Switch between Manual Text and PDF Upload
  const handleModeChange = (mode) => {

    // Update selected input mode
    setInputMode(mode);

    // Clear previous messages
    setError("");
    setSuccess("");

    // Clear previously selected PDF
    setFile(null);

    // Reset PDF extraction status
    setExtracted(false);

    // Clear previous review text
    setFormData((prev) => ({
      ...prev,
      review: "",
    }));
  };


  // -----------------------------------------
  // 3. HANDLE PDF FILE SELECTION
  // -----------------------------------------

  const handleFileChange = (e) => {

    // Get the first selected file
    // Optional chaining safely handles an empty file selection
    const selectedFile = e.target.files?.[0];

    // Clear previous messages and extraction status
    setError("");
    setSuccess("");
    setExtracted(false);

    // Clear previously extracted review text
    setFormData((prev) => ({
      ...prev,
      review: "",
    }));

    // If no file is selected, clear file state
    if (!selectedFile) {
      setFile(null);
      return;
    }

    // Validate file extension
    if (!selectedFile.name.toLowerCase().endsWith(".pdf")) {
      setFile(null);
      setError("Please select a PDF file.");

      // Reset the file input
      e.target.value = "";
      return;
    }

    // Validate PDF size (maximum 5 MB)
    if (selectedFile.size > 5 * 1024 * 1024) {
      setFile(null);
      setError("PDF size cannot exceed 5 MB.");

      // Reset the file input
      e.target.value = "";
      return;
    }

    // Store valid selected PDF in state
    setFile(selectedFile);
  };


  // -----------------------------------------
  // 4. EXTRACT TEXT FROM PDF
  // -----------------------------------------

  const handleExtractPdf = async () => {

    // Check whether a PDF file is selected
    if (!file) {
      setError("Please select a PDF file first.");
      return;
    }

    // Clear previous messages
    setError("");
    setSuccess("");

    try {

      // Show extraction loading status
      setExtracting(true);

      // Create FormData to send file as multipart data
      const pdfFormData = new FormData();

      // Append selected PDF using the field name expected by FastAPI
      pdfFormData.append("file", file);

      // Send PDF to FastAPI extraction endpoint
      const response = await api.post(
        "/extract-pdf",
        pdfFormData
      );

      // Get extracted text from API response
      const extractedText = response.data?.extracted_text;

      // Validate extracted response
      if (
        typeof extractedText !== "string" ||
        !extractedText.trim()
      ) {
        setError("No readable text was extracted from this PDF.");
        return;
      }

      // Store extracted text in review state
      // trim() removes unnecessary spaces at the beginning and end
      setFormData((prev) => ({
        ...prev,
        review: extractedText.trim(),
      }));

      // Mark PDF extraction as successful
      setExtracted(true);

      // Display success message
      setSuccess(
        "PDF text extracted successfully. Please review the text below."
      );

    } catch (err) {

      // Log error details for debugging
      console.error("PDF extraction error:", err);
      console.error("Server response:", err.response?.data);

      // Get error details returned by FastAPI
      const detail = err.response?.data?.detail;

      // Handle normal string error
      if (typeof detail === "string") {
        setError(detail);

      // Handle validation errors returned as an array
      } else if (Array.isArray(detail)) {
        setError(
          detail.map((item) => item.msg || "Invalid request").join(", ")
        );

      // Handle server connection errors
      } else if (!err.response) {
        setError(
          "Unable to connect to the server. Check whether FastAPI is running."
        );

      // Handle other server errors
      } else {
        setError(
          err.response?.data?.message ||
          "PDF extraction failed. Please try another PDF."
        );
      }

    } finally {

      // Stop extraction loading status
      // Runs whether extraction succeeds or fails
      setExtracting(false);
    }
  };


  // -----------------------------------------
  // 5. SUBMIT REVIEW FOR ANALYSIS
  // -----------------------------------------

  const handleSubmit = async (e) => {

    // Prevent default HTML form submission and page reload
    e.preventDefault();

    // Clear previous messages
    setError("");
    setSuccess("");

    // Remove unnecessary spaces from form values
    const reviewText = formData.review.trim();
    const diseaseText = formData.disease.trim();
    const medicineText = formData.medicine.trim();

    // PDF mode requires successful text extraction first
    if (inputMode === "pdf" && !extracted) {
      setError("Please extract PDF text before submitting.");
      return;
    }

    // Validate minimum review length
    if (reviewText.length < 10) {
      setError("Review must contain at least 10 characters.");
      return;
    }

    // Validate maximum review length
    if (reviewText.length > 10000) {
      setError("Review cannot exceed 10000 characters.");
      return;
    }

    // Validate disease and medicine field lengths
    if (
      diseaseText.length > 255 ||
      medicineText.length > 255
    ) {
      setError("Disease and medicine cannot exceed 255 characters.");
      return;
    }

    try {

      // Show submission loading status
      setLoading(true);

      // Send review details to FastAPI using POST request
      const response = await api.post("/", {

        // Send null if optional disease field is empty
        disease: diseaseText || null,

        // Send null if optional medicine field is empty
        medicine: medicineText || null,

        // Send validated patient review text
        review: reviewText,
      });

      // Get newly created review ID from FastAPI response
      const newReviewId = response.data?.review_id;

      // Check whether the backend returned a review ID
      if (!newReviewId) {
        setError(
          "Review submitted, but the server did not return a review ID."
        );
        return;
      }

      // Navigate to the newly created review details page
      // replace: true prevents returning to this form using Back
      navigate(`/reviews/${newReviewId}`, {
        replace: true,
      });

    } catch (err) {

      // Log submission error for debugging
      console.error("Review submission error:", err);

      // Get backend error details
      const detail = err.response?.data?.detail;

      // Display backend error or fallback message
      setError(
        typeof detail === "string"
          ? detail
          : "Unable to submit review. Please try again."
      );

    } finally {

      // Stop submission loading status
      setLoading(false);
    }
  };


  // -----------------------------------------
  // 6. RETURN CREATE REVIEW UI
  // -----------------------------------------

  return (
    <div className="create-review-layout">

      {/* Header section */}
      <header className="create-review-header">

        <div>
          <h2>MediReview</h2>
          <p>Medicine Safety Intelligence Platform</p>
        </div>

        {/* React Router Link navigates without page reload */}
        <Link to="/dashboard">
          Back to Dashboard
        </Link>

      </header>


      {/* Main content section */}
      <main className="create-review-container">

        <h1>Create New Review</h1>

        <p className="page-description">
          Submit a patient's medicine experience for automated safety analysis.
        </p>


        {/* Form submission handled by handleSubmit */}
        <form
          onSubmit={handleSubmit}
          className="review-form"
        >


          {/* Disease input field */}
          <div className="form-group">

            <label htmlFor="disease">
              Disease / Medical Condition
            </label>

            <input
              id="disease"
              type="text"
              name="disease"
              value={formData.disease}
              onChange={handleChange}
              maxLength={255}
              placeholder="Enter disease (optional)"
            />

          </div>


          {/* Medicine input field */}
          <div className="form-group">

            <label htmlFor="medicine">
              Medicine Name
            </label>

            <input
              id="medicine"
              type="text"
              name="medicine"
              value={formData.medicine}
              onChange={handleChange}
              maxLength={255}
              placeholder="Enter medicine (optional)"
            />

          </div>


          {/* --------------------------------- */}
          {/* INPUT METHOD SELECTION            */}
          {/* --------------------------------- */}

          <div className="input-method-section">

            <h3>Patient Review Input</h3>

            <p className="input-method-description">
              Choose how you want to provide the patient review.
            </p>

            <div className="input-mode-options">


              {/* Select manual text input mode */}
              <button
                type="button"
                className={`input-mode-card ${
                  inputMode === "text" ? "selected" : ""
                }`}
                onClick={() => handleModeChange("text")}
              >

                <span className="mode-icon">✍️</span>
                <strong>Manual Text</strong>
                <small>Enter patient review manually</small>

              </button>


              {/* Select PDF upload mode */}
              <button
                type="button"
                className={`input-mode-card ${
                  inputMode === "pdf" ? "selected" : ""
                }`}
                onClick={() => handleModeChange("pdf")}
              >

                <span className="mode-icon">📄</span>
                <strong>Upload PDF</strong>
                <small>Extract review from PDF document</small>

              </button>

            </div>
          </div>


          {/* --------------------------------- */}
          {/* MANUAL TEXT INPUT SECTION         */}
          {/* --------------------------------- */}

          {/* Render this section only in text mode */}
          {inputMode === "text" && (

            <div className="form-group">

              <label htmlFor="review">
                Patient Review *
              </label>

              <textarea
                id="review"
                name="review"
                value={formData.review}
                onChange={handleChange}
                rows={8}
                maxLength={10000}
                placeholder="Enter patient's medicine experience..."
                required
              />

              {/* Display current review character count */}
              <small>
                {formData.review.length}/10000 characters
              </small>

            </div>
          )}


          {/* --------------------------------- */}
          {/* PDF UPLOAD SECTION                */}
          {/* --------------------------------- */}

          {/* Render this section only in PDF mode */}
          {inputMode === "pdf" && (

            <div className="pdf-upload-section">

              <div className="form-group">

                <label htmlFor="pdfFile">
                  Upload Patient Review PDF *
                </label>

                {/* File input restricted to PDF selection */}
                <input
                  id="pdfFile"
                  type="file"
                  accept=".pdf,application/pdf"
                  onChange={handleFileChange}
                />

                <small>
                  Text-based PDFs only. Maximum size: 5 MB.
                  Scanned PDFs are not supported.
                </small>

              </div>


              {/* Display selected PDF information */}
              {file && (

                <div className="selected-file">

                  <span>📄 {file.name}</span>

                  {/* Convert file size from bytes to MB */}
                  <small>
                    {(file.size / (1024 * 1024)).toFixed(2)} MB
                  </small>

                </div>
              )}


              {/* Extract text from selected PDF */}
              <button
                type="button"
                className="extract-button"
                onClick={handleExtractPdf}
                disabled={!file || extracting || loading}
              >

                {/* Change button text while extracting */}
                {extracting
                  ? "Extracting Text..."
                  : "Extract PDF Text"}

              </button>


              {/* Show extracted text preview after successful extraction */}
              {extracted && (

                <div className="extracted-preview">

                  <h4>Extracted Patient Review</h4>

                  <p>
                    Review the extracted text before submitting.
                    You can edit it if necessary.
                  </p>

                  {/* Controlled textarea for extracted text */}
                  <textarea
                    name="review"
                    value={formData.review}
                    onChange={handleChange}
                    rows={10}
                    maxLength={10000}
                  />

                  {/* Display extracted review character count */}
                  <small>
                    {formData.review.length}/10000 characters
                  </small>

                </div>
              )}

            </div>
          )}


          {/* --------------------------------- */}
          {/* ERROR AND SUCCESS MESSAGES       */}
          {/* --------------------------------- */}

          {/* Display error only when error exists */}
          {error && (
            <p className="error-message">
              {error}
            </p>
          )}

          {/* Display success only when success exists */}
          {success && (
            <p className="success-message">
              {success}
            </p>
          )}


          {/* --------------------------------- */}
          {/* FINAL SUBMIT BUTTON               */}
          {/* --------------------------------- */}

          <div className="submit-section">

            <button
              type="submit"

              // Disable submission during processing
              // or before PDF extraction is completed
              disabled={
                loading ||
                extracting ||
                (inputMode === "pdf" && !extracted)
              }
            >

              {/* Display loading text during submission */}
              {loading
                ? "Processing Review..."
                : "Submit for Analysis"}

            </button>

          </div>

        </form>

      </main>
    </div>
  );
}

// Export component for use in App.jsx
export default CreateReview;
