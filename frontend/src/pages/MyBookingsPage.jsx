import { useEffect, useState } from "react";
import { api } from "../api";

// Turns a Django error response into one readable line.
function firstError(data) {
  if (!data) return "Something went wrong.";
  const first = Object.values(data)[0];
  return Array.isArray(first) ? first[0] : String(first);
}

export default function MyBookingsPage() {
  const [bookings, setBookings] = useState([]);
  const [message, setMessage] = useState("");

  // Loads your bookings only: GET /api/bookings/
  function loadBookings() {
    api
      .get("/bookings/")
      .then((response) => setBookings(response.data))
      .catch(() => setMessage("Could not load your bookings."));
  }

  // Loads the list once when the page opens.
  useEffect(() => {
    loadBookings();
  }, []);

  // Cancels a booking: POST /api/bookings/<id>/cancel/
  async function handleCancel(id) {
    setMessage("");
    try {
      await api.post(`/bookings/${id}/cancel/`);
      setMessage("Booking cancelled.");
      loadBookings();
    } catch (err) {
      setMessage(firstError(err.response?.data));
    }
  }

  return (
    <div>
      <h1>My bookings</h1>

      {message && <p>{message}</p>}

      {bookings.length === 0 && <p>You have no bookings yet.</p>}

      <ul>
        {bookings.map((b) => (
          <li key={b.id}>
            <strong>{b.event_title}</strong> — {b.seats} seat(s) — {b.status}
            {b.status === "confirmed" && (
              <button onClick={() => handleCancel(b.id)}>Cancel</button>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
}