
import { useEffect, useState } from "react";
import { useAuth } from "../context/AuthContext";
import api from "../services/api";
import { Link } from "react-router-dom";

// Dashboard functional component
function Dashboard() {

  // Get logged-in user information and logout function
  // from AuthProvider using the custom hook
  const { user, logout } = useAuth();

  // State to store all reviews received from FastAPI
  const [reviews, setReviews] = useState([]);

  // State to track API loading status
  const [loading, setLoading] = useState(true);

  // State to store error messages
  const [error, setError] = useState("");

  // useEffect runs after the component mounts
  // We use it to fetch reviews when Dashboard opens
  useEffect(() => {

    // Async function to fetch review data
    const fetchReviews = async () => {
      try {

        // Send GET request to FastAPI /reviews endpoint
        // Axios automatically includes eligible cookies
        const response = await api.get("/reviews");

        // Check whether the API response is an array
        // If yes, store reviews; otherwise, store an empty array
        setReviews(
          Array.isArray(response.data) ? response.data : []
        );

      } catch (err) {

        // If API request fails, display backend error
        // or a default error message
        setError(
          err.response?.data?.detail || "Unable to load reviews."
        );

      } finally {

        // Runs whether request succeeds or fails
        // Stop the loading indicator
        setLoading(false);
      }
    };

    // Call the function to fetch reviews
    fetchReviews();

  }, []); // Empty dependency array: run on initial mount

  // Calculate total number of reviews
  const totalReviews = reviews.length;

  // Filter reviews where ML prediction is side effect
  // and count the matching records
  const sideEffectCount = reviews.filter(
    (review) => review.prediction === "side effect"
  ).length;

  // Filter reviews where ML prediction is no side effect
  // and count the matching records
  const noSideEffectCount = reviews.filter(
    (review) => review.prediction === "no side effect"
  ).length;

  // Return the Dashboard UI
  return (
    <div className="dashboard-layout">

      {/* Sidebar navigation */}
      <aside className="sidebar">

        {/* Application name */}
        <h2>MediReview</h2>

        <nav>

          {/* Link navigates to Dashboard without page reload */}
          <Link to="/dashboard" className="active">
            Dashboard
          </Link>

          {/* Navigate to Create Review page */}
          <Link to="/reviews/new">
            Create Review
          </Link>

          {/* Navigate to Review History page */}
          <Link to="/reviews">
            Review History
          </Link>

        </nav>

        {/* Call logout function from AuthProvider */}
        <button onClick={logout}>
          Logout
        </button>

      </aside>

      {/* Main Dashboard content */}
      <main className="dashboard-main">

        {/* Header section */}
        <header className="dashboard-header">

          <div>
            <h2>Dashboard</h2>
            <p>Medicine Safety Intelligence Platform</p>
          </div>

          {/* Display logged-in user's username */}
          {/* Optional chaining prevents errors if user is null */}
          <div className="user-info">
            {user?.username}
          </div>

        </header>

        {/* Welcome section */}
        <section className="welcome-section">

          <h1>Welcome, {user?.username}!</h1>

          <p>
            Monitor medicine reviews and automated safety predictions.
          </p>

        </section>

        {/* Statistics section */}
        <section className="stats-grid">

          {/* Display total number of reviews */}
          <div className="stat-card">
            <h3>Total Reviews</h3>

            {/* Show ... while data is loading */}
            <h1>{loading ? "..." : totalReviews}</h1>
          </div>

          {/* Display side effect prediction count */}
          <div className="stat-card">
            <h3>Side Effect Predictions</h3>
            <h1>{loading ? "..." : sideEffectCount}</h1>
          </div>

          {/* Display no side effect prediction count */}
          <div className="stat-card">
            <h3>No Side Effect Predictions</h3>
            <h1>{loading ? "..." : noSideEffectCount}</h1>
          </div>

        </section>

        {/* Recent reviews section */}
        <section className="recent-reviews">

          <h2>Recent Reviews</h2>

          {/* Display loading message while fetching data */}
          {loading && <p>Loading reviews...</p>}

          {/* Display error if API request fails */}
          {error && (
            <p className="error-message">{error}</p>
          )}

          {/* Display message when no reviews are available */}
          {!loading && !error && reviews.length === 0 && (
            <p>No reviews available. Create your first review.</p>
          )}

          {/* Display recent reviews after successful loading */}
          {!loading && reviews.length > 0 && (
            <div className="review-list">

              {/* Show only the first five reviews */}
              {/* map() creates UI elements for each review */}
              {reviews.slice(0, 5).map((review) => (

                // key uniquely identifies each review element
                <div className="review-item" key={review.id}>

                  <div>

                    {/* Display medicine name */}
                    {/* Fallback if medicine is missing */}
                    <strong>
                      {review.medicine || "Medicine not specified"}
                    </strong>

                    {/* Display first 100 characters of review */}
                    <p>
                      {review.review?.slice(0, 100)}
                    </p>

                  </div>

                  {/* Display ML prediction */}
                  <span>{review.prediction}</span>

                </div>
              ))}

            </div>
          )}

        </section>

      </main>
    </div>
  );
}

// Export component so App.jsx can import it
export default Dashboard;
