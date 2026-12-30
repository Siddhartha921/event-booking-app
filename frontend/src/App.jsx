import { BrowserRouter, Routes, Route, Link, Navigate, useLocation, useNavigate } from "react-router-dom";
import LoginPage from "./pages/LoginPage";
import EventsPage from "./pages/EventsPage";
import MyBookingsPage from "./pages/MyBookingsPage";

// Shows a page only to logged-in users. Everyone else goes to /login.
function RequireLogin({ children }) {
  const loggedIn = Boolean(localStorage.getItem("access_token"));
  return loggedIn ? children : <Navigate to="/login" replace />;
}

// The top bar with links, plus Log out when someone is logged in.
function NavBar() {
  const navigate = useNavigate();
  const location = useLocation(); // re-reads the login state whenever the page changes
  const loggedIn = Boolean(localStorage.getItem("access_token"));

  function logout() {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    navigate("/login");
  }

  return (
    <nav>
      {loggedIn ? (
        <>
          <Link to="/">Events</Link>{" "}
          <Link to="/bookings">My bookings</Link>{" "}
          <button onClick={logout}>Log out</button>
        </>
      ) : (
        <Link to="/login">Log in</Link>
      )}
    </nav>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <NavBar />
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/" element={<RequireLogin><EventsPage /></RequireLogin>} />
        <Route path="/bookings" element={<RequireLogin><MyBookingsPage /></RequireLogin>} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}