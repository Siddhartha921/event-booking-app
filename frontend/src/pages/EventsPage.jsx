import { useEffect, useState } from "react";
import { api } from "../api";

// Turns a Django error response into one readable line.
function firstError(data) {
  if (!data) return "Something went wrong.";
  const first = Object.values(data)[0];
  return Array.isArray(first) ? first[0] : String(first);
}

const emptyForm = { title: "", description: "", location: "", starts_at: "", total_seats: "" };

// One row for an event, with its own seat count and Book button
function EventRow({ event, onBooked }) {
  const [seats, setSeats] = useState(1);
  const [note, setNote] = useState("");

  // Books seats: POST /api/bookings/
  async function handleBook() {
    setNote("");
    try {
      await api.post("/bookings/", { event: event.id, seats: Number(seats) });
      setNote("Booked.");
      onBooked();
    } catch (err) {
      setNote(firstError(err.response?.data));
    }
  }

  return (
    <li>
      <strong>{event.title}</strong> — {event.location} —{" "}
      {new Date(event.starts_at).toLocaleString()} — {event.seats_left} of {event.total_seats} seats left
      <input
        type="number"
        min="1"
        value={seats}
        onChange={(e) => setSeats(e.target.value)}
        style={{ width: "4rem", marginLeft: "0.5rem" }}
      />
      <button onClick={handleBook} disabled={event.seats_left < 1}>
        Book
      </button>
      {note && <span> {note}</span>}
    </li>
  );
}

export default function EventsPage() {
  const [events, setEvents] = useState([]);
  const [form, setForm] = useState(emptyForm);
  const [message, setMessage] = useState("");

  // Loads all events: GET /api/events/
  function loadEvents() {
    api
      .get("/events/")
      .then((response) => setEvents(response.data))
      .catch(() => setMessage("Could not load events."));
  }

  // Loads the list once when the page opens.
  useEffect(() => {
    loadEvents();
  }, []);

  // Creates an event: POST /api/events/
  async function handleCreate(event) {
    event.preventDefault();
    setMessage("");
    try {
      await api.post("/events/", { ...form, total_seats: Number(form.total_seats) });
      setForm(emptyForm);
      setMessage("Event created.");
      loadEvents();
    } catch (err) {
      setMessage(firstError(err.response?.data));
    }
  }

  return (
    <div>
      <h1>Events</h1>

      <h2>Create an event</h2>
      <form onSubmit={handleCreate}>
        <label>
          Title
          <input value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} required />
        </label>
        <label>
          Location
          <input value={form.location} onChange={(e) => setForm({ ...form, location: e.target.value })} required />
        </label>
        <label>
          Starts at
          <input
            type="datetime-local"
            value={form.starts_at}
            onChange={(e) => setForm({ ...form, starts_at: e.target.value })}
            required
          />
        </label>
        <label>
          Total seats
          <input
            type="number"
            min="1"
            value={form.total_seats}
            onChange={(e) => setForm({ ...form, total_seats: e.target.value })}
            required
          />
        </label>
        <label>
          Description
          <input value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
        </label>
        <button type="submit">Create event</button>
      </form>

      {message && <p>{message}</p>}

      <h2>Upcoming events</h2>
      <ul>
        {events.map((event) => (
          <EventRow key={event.id} event={event} onBooked={loadEvents} />
        ))}
      </ul>
    </div>
  );
}