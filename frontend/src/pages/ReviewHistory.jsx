
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "../services/api";

// ReviewHistory functional component
function ReviewHistory() {

  // -----------------------------------------
  // 1. STATE MANAGEMENT
  // -----------------------------------------

  // Stores all review records received from FastAPI
  const [reviews, setReviews] = useState([]);

  // Tracks whether reviews are being loaded
  const [loading, setLoading] = useState(true);

  // Stores error messages if API request fails
  const [error, setError] = useState("");


  // -----------------------------------------
  // 2. FETCH REVIEW HISTORY
  // -----------------------------------------

  useEffect(() => {

    // Async function to fetch all reviews
    const fetchReviews = async () => {

      try {

        // Send GET request to FastAPI
        // Axios uses the baseURL configured in api.js
        const response = await api.get("/reviews");

        // Check the structure of the API response
        // If response.data is an array, use it directly
        // Otherwise, get the reviews array from response.data.reviews
        setReviews(
          Array.isArray(response.data)
            ? response.data
            : response.data.reviews || []
        );

      } catch (err) {

        // Display backend error or default error message
        setError(
          err.response?.data?.detail || "Unable to load review history."
        );

      } finally {

        // Stop loading whether request succeeds or fails
        setLoading(false);
      }
    };

    // Call the function when the component loads
    fetchReviews();

  }, []); // Empty dependency array means run after initial render


  // -----------------------------------------
  // 3. RETURN REVIEW HISTORY UI
  // -----------------------------------------

  return (
    <div className="history-layout">


      {/* --------------------------------- */}
      {/* HEADER / NAVIGATION               */}
      {/* --------------------------------- */}

      <header className="history-header">

        <div>
          <h2>MediReview</h2>
          <p>Medicine Safety Intelligence Platform</p>
        </div>

        {/* Navigate back to Dashboard without reloading the page */}
        <Link to="/dashboard">Back to Dashboard</Link>

      </header>


      <main className="history-container">


        {/* --------------------------------- */}
        {/* PAGE TITLE AND CREATE BUTTON      */}
        {/* --------------------------------- */}

        <div className="history-title">

          <div>
            <h1>Review History</h1>
            <p>View your submitted medicine safety reviews.</p>
          </div>

          {/* Navigate to Create Review page */}
          <Link to="/reviews/new" className="create-button">
            + Create Review
          </Link>

        </div>


        {/* --------------------------------- */}
        {/* LOADING STATE                     */}
        {/* --------------------------------- */}

        {/* Display while API request is running */}
        {loading && <p>Loading reviews...</p>}


        {/* --------------------------------- */}
        {/* ERROR STATE                       */}
        {/* --------------------------------- */}

        {/* Display if API request fails */}
        {error && <p className="error-message">{error}</p>}


        {/* --------------------------------- */}
        {/* EMPTY STATE                       */}
        {/* --------------------------------- */}

        {/* Show this section when no reviews exist */}
        {!loading && !error && reviews.length === 0 && (

          <div className="empty-history">

            <h3>No reviews found</h3>

            <p>You have not submitted any reviews yet.</p>

            {/* Give user an option to create first review */}
            <Link to="/reviews/new">
              Create your first review
            </Link>

          </div>
        )}


        {/* --------------------------------- */}
        {/* REVIEW HISTORY TABLE              */}
        {/* --------------------------------- */}

        {/* Display table only when reviews are available */}
        {!loading && !error && reviews.length > 0 && (

          <div className="history-table-wrapper">

            <table className="history-table">


              {/* TABLE HEADINGS */}
              <thead>

                <tr>
                  <th>ID</th>
                  <th>Medicine</th>
                  <th>Disease</th>
                  <th>Automated Prediction</th>
                  <th>Human Assessment</th>
                  <th>Action</th>
                </tr>

              </thead>


              {/* TABLE DATA */}
              <tbody>

                {/* Loop through all reviews and create a table row */}
                {reviews.map((review) => (

                  // Unique review ID helps React identify each row
                  <tr key={review.id}>

                    {/* Display review ID */}
                    <td>{review.id}</td>


                    {/* Display medicine name or fallback */}
                    <td>
                      {review.medicine || "Not specified"}
                    </td>


                    {/* Display disease or fallback */}
                    <td>
                      {review.disease || "Not specified"}
                    </td>


                    {/* Display automated ML prediction */}
                    <td>
                      <span className="prediction-label">
                        {review.prediction || "Pending"}
                      </span>
                    </td>


                    {/* Display human reviewer assessment */}
                    <td>
                      {review.human_assessment || "Not assessed"}
                    </td>


                    {/* Navigate to individual review details */}
                    <td>

                      <Link
                        to={`/reviews/${review.id}`}
                        className="view-link"
                      >
                        View Details
                      </Link>

                    </td>

                  </tr>

                ))}

              </tbody>

            </table>

          </div>

        )}

      </main>
    </div>
  );
}


// Export component so it can be imported into App.jsx
export default ReviewHistory;
