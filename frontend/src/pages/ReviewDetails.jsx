
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import api from "../services/api";

// Available human assessment options
const assessmentOptions = [
  {
    value: "side_effect_confirmed",
    title: "Side effect confirmed",
    description: "The reported experience is considered a side effect.",
    icon: "✓",
  },
  {
    value: "no_side_effect_identified",
    title: "No side effect identified",
    description: "No side effect was identified from the available information.",
    icon: "−",
  },
  {
    value: "requires_further_review",
    title: "Further review required",
    description: "More information is needed before reaching a conclusion.",
    icon: "?",
  },
];


// ReviewDetails functional component
function ReviewDetails() {

  // Get reviewId from the URL
  // Example: /reviews/32 gives reviewId = 32
  const { reviewId } = useParams();


  // -----------------------------------------
  // 1. STATE MANAGEMENT
  // -----------------------------------------

  // Stores complete review details received from FastAPI
  const [review, setReview] = useState(null);

  // Stores the selected human assessment
  const [assessment, setAssessment] = useState("");

  // Stores reviewer notes
  const [assessmentNotes, setAssessmentNotes] = useState("");

  // Tracks review loading status
  const [loading, setLoading] = useState(true);

  // Tracks assessment saving status
  const [saving, setSaving] = useState(false);

  // Stores error and success messages
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");


  // -----------------------------------------
  // 2. FORMAT INITIAL ML PREDICTION
  // -----------------------------------------

  // Converts ML prediction values into readable labels
  const getInitialResult = (value) => {

    const results = {
      "side effect": "Possible side effect identified",
      "no side effect": "No side effect identified",
      neutral: "No clear indication",
    };

    // Convert prediction to lowercase and find matching label
    // If no match is found, return original value or fallback
    return results[value?.toLowerCase()] || value || "Not available";
  };


  // -----------------------------------------
  // 3. FORMAT HUMAN ASSESSMENT LABEL
  // -----------------------------------------

  // Finds the display title for the selected assessment
  const getAssessmentLabel = (value) => {

    return (
      assessmentOptions.find((option) => option.value === value)?.title ||
      "Not assessed"
    );
  };


  // -----------------------------------------
  // 4. FORMAT ENTITY LABEL
  // -----------------------------------------

  // Converts extracted entity labels into readable names
  const getEntityLabel = (value) => {

    const labels = {
      medicine: "Medicine",
      disease: "Medical condition",
      symptom: "Symptom",
    };

    return labels[value?.toLowerCase()] || value;
  };


  // -----------------------------------------
  // 5. FORMAT ENTITY CONTEXT
  // -----------------------------------------

  // Explains how an extracted entity is mentioned
  // in the patient's review
  const getContextLabel = (value) => {

    const labels = {
      reported: "Reported by patient",
      denied: "Patient denied this",
      historical: "Past experience",
      not_applicable: "Context not specified",
      uncertain: "Needs clarification",
    };

    return labels[value] || "Context not specified";
  };


  // -----------------------------------------
  // 6. FORMAT DATE AND TIME
  // -----------------------------------------

  const formatDate = (value) => {

    // If date is missing, return fallback
    if (!value) return "Not available";

    // Convert API date value into JavaScript Date object
    const date = new Date(value);

    // Check whether date is valid
    return Number.isNaN(date.getTime())
      ? "Not available"
      : date.toLocaleString();
  };


  // -----------------------------------------
  // 7. FETCH INDIVIDUAL REVIEW
  // -----------------------------------------

  const fetchReview = async () => {

    try {

      // Start loading and clear previous errors
      setLoading(true);
      setError("");

      // Send GET request to fetch a particular review
      // reviewId comes from the URL
      const response = await api.get(`/reviews/${reviewId}`);

      // Store complete review response in state
      setReview(response.data);

      // Load previously saved human assessment, if available
      setAssessment(response.data.human_assessment || "");

      // Load previously saved assessment notes
      setAssessmentNotes(response.data.assessment_notes || "");

    } catch (err) {

      // Log error for debugging
      console.error("Review loading error:", err);

      // Display backend error or default message
      setError(
        err.response?.data?.detail ||
        "Unable to load this review. Please try again."
      );

    } finally {

      // Stop loading whether request succeeds or fails
      setLoading(false);
    }
  };


  // -----------------------------------------
  // 8. USEEFFECT - LOAD REVIEW ON PAGE OPEN
  // -----------------------------------------

  useEffect(() => {

    // Fetch review whenever reviewId changes
    fetchReview();

  }, [reviewId]);


  // -----------------------------------------
  // 9. SAVE OR UPDATE HUMAN ASSESSMENT
  // -----------------------------------------

  const handleAssessmentSubmit = async (e) => {

    // Prevent default form submission and page reload
    e.preventDefault();

    // Clear previous messages
    setError("");
    setSuccess("");

    // Ensure reviewer selects an assessment
    if (!assessment) {
      setError("Please select an assessment.");
      return;
    }

    try {

      // Show saving status
      setSaving(true);

      // Send assessment and notes to FastAPI
      const response = await api.post(
        `/reviews/${reviewId}/assessment`,
        {
          // Selected human assessment
          human_assessment: assessment,

          // Trim notes and send null if empty
          assessment_notes: assessmentNotes.trim() || null,
        }
      );

      // Update existing review state with backend response
      // Preserve previous fields and replace updated fields
      setReview((prev) => ({
        ...prev,
        ...response.data,
      }));

      // Display success message
      setSuccess("Your assessment has been saved successfully.");

    } catch (err) {

      // Log error for debugging
      console.error("Assessment saving error:", err);

      // Display backend error or fallback message
      setError(
        err.response?.data?.detail ||
        "Unable to save your assessment. Please try again."
      );

    } finally {

      // Stop saving status
      setSaving(false);
    }
  };


  // -----------------------------------------
  // 10. CONDITIONAL RENDERING - LOADING STATE
  // -----------------------------------------

  // Show loading message while review is being fetched
  if (loading) {
    return (
      <div className="workspace-loading">
        Loading review details...
      </div>
    );
  }


  // -----------------------------------------
  // 11. CONDITIONAL RENDERING - NO REVIEW
  // -----------------------------------------

  // If review was not found or API request failed,
  // show error and a link back to review history
  if (!review) {
    return (
      <div className="workspace-loading">
        <p>{error || "Review not found."}</p>
        <Link to="/reviews">Return to review history</Link>
      </div>
    );
  }


  // -----------------------------------------
  // 12. RETURN REVIEW DETAILS UI
  // -----------------------------------------

  return (
    <div className="workspace-page">


      {/* --------------------------------- */}
      {/* NAVIGATION HEADER                 */}
      {/* --------------------------------- */}

      <header className="workspace-navbar">

        {/* Navigate to Dashboard */}
        <Link to="/dashboard" className="workspace-brand">

          <span className="brand-symbol">M</span>

          <span>
            <strong>MediReview</strong>
            <small>Medicine Safety Workspace</small>
          </span>

        </Link>

        {/* Navigate back to Review History */}
        <Link to="/reviews" className="workspace-nav-link">
          <span>←</span> Review History
        </Link>

      </header>


      <main className="workspace-container">


        {/* --------------------------------- */}
        {/* PAGE HEADING                      */}
        {/* --------------------------------- */}

        <div className="workspace-breadcrumb">
          Review History <span>/</span> Review #{review.id}
        </div>

        <div className="workspace-heading">

          <div>
            <h1>Medicine Safety Review</h1>

            <p>
              Review the patient's experience and record your findings.
            </p>
          </div>

          {/* Show whether human assessment is saved or pending */}
          <span className={`workspace-status ${
            review.human_assessment ? "completed" : "pending"
          }`}>

            <span className="status-dot"></span>

            {review.human_assessment
              ? "Assessment saved"
              : "Awaiting assessment"}

          </span>

        </div>


        {/* --------------------------------- */}
        {/* REVIEW SUMMARY                    */}
        {/* --------------------------------- */}

        <section className="workspace-summary">

          {/* Display medicine name */}
          <div className="summary-item">
            <span>MEDICINE</span>
            <strong>{review.medicine || "Not provided"}</strong>
          </div>

          {/* Display medical condition */}
          <div className="summary-item">
            <span>MEDICAL CONDITION</span>
            <strong>{review.disease || "Not provided"}</strong>
          </div>

          {/* Display review ID */}
          <div className="summary-item">
            <span>REVIEW NUMBER</span>
            <strong>#{review.id}</strong>
          </div>

          {/* Display review creation date */}
          <div className="summary-item">
            <span>SUBMITTED ON</span>
            <strong>{formatDate(review.created_at)}</strong>
          </div>

        </section>


        {/* --------------------------------- */}
        {/* MAIN TWO-COLUMN WORKSPACE         */}
        {/* --------------------------------- */}

        <div className="workspace-grid">


          {/* --------------------------------- */}
          {/* LEFT COLUMN                      */}
          {/* --------------------------------- */}

          <div className="workspace-left">


            {/* ORIGINAL PATIENT REVIEW */}
            <section className="workspace-card">

              <div className="workspace-card-heading">

                <div className="heading-icon">
                  <span>▤</span>
                </div>

                <div>
                  <h2>Patient's Experience</h2>
                  <p>Original information provided for this review</p>
                </div>

              </div>

              {/* Display original patient review */}
              <div className="original-review">
                {review.review}
              </div>

            </section>


            {/* INITIAL ML PREDICTION */}
            <section className="workspace-card">

              <div className="workspace-card-heading">

                <div className="heading-icon">
                  <span>✦</span>
                </div>

                <div>
                  <h2>Initial Review Result</h2>
                  <p>Initial result based on the submitted description</p>
                </div>

              </div>

              <div className="initial-result-box">

                <span className="result-indicator"></span>

                {/* Convert ML prediction into readable text */}
                <strong>
                  {getInitialResult(review.prediction)}
                </strong>

              </div>

              {/* Explain that ML result and human assessment are separate */}
              <p className="result-disclaimer">
                This is an initial result. Your assessment is recorded
                separately and can differ from this result.
              </p>

            </section>


            {/* EXTRACTED ENTITIES */}
            <section className="workspace-card">

              <div className="workspace-card-heading">

                <div className="heading-icon">
                  <span>⌕</span>
                </div>

                <div>
                  <h2>Information Identified</h2>
                  <p>Details found in the patient's description</p>
                </div>

              </div>


              {/* Check whether extracted entities exist */}
              {review.entities?.length > 0 ? (

                <div className="entity-list">

                  {/* Loop through extracted entities */}
                  {review.entities.map((entity) => (

                    // Use unique entity ID as React key
                    <div className="entity-row" key={entity.id}>

                      <div className="entity-main">

                        {/* Display extracted entity text */}
                        <strong>{entity.text}</strong>

                        {/* Display formatted entity category */}
                        <span className={`entity-type ${
                          entity.label?.toLowerCase()
                        }`}>
                          {getEntityLabel(entity.label)}
                        </span>

                      </div>

                      {/* Display context of extracted entity */}
                      <span className="entity-context">
                        {getContextLabel(entity.context)}
                      </span>

                    </div>
                  ))}

                </div>

              ) : (

                // Show message when no entities are found
                <div className="empty-entities">
                  No additional information was identified in this review.
                </div>

              )}

            </section>

          </div>


          {/* --------------------------------- */}
          {/* RIGHT COLUMN - HUMAN ASSESSMENT  */}
          {/* --------------------------------- */}

          <aside className="workspace-right">

            <section className="assessment-workspace">

              <div className="assessment-top">

                <span className="assessment-icon">✓</span>

                <div>
                  <h2>Your Assessment</h2>

                  <p>
                    Record your conclusion based on the available information.
                  </p>
                </div>

              </div>


              {/* Form to save or update human assessment */}
              <form onSubmit={handleAssessmentSubmit}>


                {/* Assessment selection heading */}
                <div className="assessment-field-heading">

                  <label>Choose your assessment</label>

                  <span>Required</span>

                </div>


                {/* Display all available assessment options */}
                <div className="assessment-choices">

                  {assessmentOptions.map((option) => (

                    <label
                      key={option.value}
                      className={`assessment-choice ${
                        assessment === option.value ? "selected" : ""
                      }`}
                    >

                      {/* Controlled radio button */}
                      <input
                        type="radio"
                        name="assessment"
                        value={option.value}
                        checked={assessment === option.value}

                        // Update assessment state when selected
                        onChange={(e) => setAssessment(e.target.value)}
                      />

                      {/* Display assessment icon */}
                      <span className="choice-indicator">
                        {option.icon}
                      </span>

                      {/* Display assessment title and description */}
                      <span className="choice-content">
                        <strong>{option.title}</strong>
                        <small>{option.description}</small>
                      </span>

                    </label>

                  ))}

                </div>


                {/* --------------------------------- */}
                {/* ASSESSMENT NOTES                 */}
                {/* --------------------------------- */}

                <div className="assessment-notes-field">

                  <label htmlFor="assessmentNotes">
                    Assessment Notes
                  </label>

                  <span className="notes-description">
                    Add your observations, reasoning or additional details.
                  </span>

                  {/* Controlled textarea for reviewer notes */}
                  <textarea
                    id="assessmentNotes"
                    value={assessmentNotes}

                    // Update notes state whenever reviewer types
                    onChange={(e) => setAssessmentNotes(e.target.value)}

                    rows={6}
                    maxLength={5000}
                    placeholder="Write your assessment notes here..."
                  />

                  {/* Display notes character count */}
                  <div className="notes-counter">
                    {assessmentNotes.length}/5000
                  </div>

                </div>


                {/* --------------------------------- */}
                {/* ERROR AND SUCCESS MESSAGES       */}
                {/* --------------------------------- */}

                {/* Show error if something goes wrong */}
                {error && (
                  <div className="workspace-error">
                    {error}
                  </div>
                )}

                {/* Show success after saving assessment */}
                {success && (
                  <div className="workspace-success">
                    {success}
                  </div>
                )}


                {/* --------------------------------- */}
                {/* SAVE / UPDATE BUTTON              */}
                {/* --------------------------------- */}

                <button
                  type="submit"
                  className="assessment-save-button"

                  // Prevent multiple submissions while saving
                  disabled={saving}
                >

                  {/* Change button label based on save status */}
                  {saving
                    ? "Saving..."
                    : review.human_assessment
                      ? "Update Assessment"
                      : "Save Assessment"}

                </button>

                <p className="assessment-save-hint">
                  Your assessment and notes will be saved with this review.
                </p>

              </form>

            </section>


            {/* --------------------------------- */}
            {/* PREVIOUSLY SAVED ASSESSMENT      */}
            {/* --------------------------------- */}

            {/* Show this section only if assessment already exists */}
            {review.human_assessment && (

              <section className="previous-assessment">

                <div className="previous-assessment-heading">

                  <span>✓</span>

                  <h3>Saved Assessment</h3>

                </div>


                <div className="previous-assessment-content">

                  <span>YOUR CONCLUSION</span>

                  {/* Display saved assessment in readable format */}
                  <strong>
                    {getAssessmentLabel(review.human_assessment)}
                  </strong>


                  {/* Display reviewer name */}
                  <div className="saved-detail">
                    <span>Reviewed by</span>

                    <strong>
                      {review.assessed_by_name || "Not available"}
                    </strong>
                  </div>


                  {/* Display assessment saved date */}
                  <div className="saved-detail">
                    <span>Saved on</span>

                    <strong>{formatDate(review.assessed_at)}</strong>
                  </div>


                  {/* Display saved notes if available */}
                  {review.assessment_notes && (

                    <div className="saved-notes">

                      <span>Notes</span>

                      <p>{review.assessment_notes}</p>

                    </div>

                  )}

                </div>

              </section>

            )}

          </aside>

        </div>

      </main>
    </div>
  );
}


// Export component for use in App.jsx
export default ReviewDetails;
