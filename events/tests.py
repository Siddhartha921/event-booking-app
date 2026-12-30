from datetime import timedelta

from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework.test import APITestCase

from .models import Booking, Event


class EventBookingTests(APITestCase):
    def setUp(self):
        self.alice = User.objects.create_user(username="alice", password="pass-12345")
        self.bob = User.objects.create_user(username="bob", password="pass-12345")
        self.future = timezone.now() + timedelta(days=7)

    def make_event(self, seats=2, organizer=None):
        return Event.objects.create(
            organizer=organizer or self.alice,
            title="Python Meetup",
            location="Hyderabad",
            starts_at=self.future,
            total_seats=seats,
        )

    def test_booking_is_refused_when_event_is_full(self):
        event = self.make_event(seats=2)
        self.client.force_authenticate(user=self.alice)
        first = self.client.post("/api/bookings/", {"event": event.id, "seats": 2}, format="json")
        self.client.force_authenticate(user=self.bob)
        second = self.client.post("/api/bookings/", {"event": event.id, "seats": 1}, format="json")
        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 400)

    def test_user_cannot_book_the_same_event_twice(self):
        event = self.make_event(seats=5)
        self.client.force_authenticate(user=self.bob)
        first = self.client.post("/api/bookings/", {"event": event.id, "seats": 1}, format="json")
        second = self.client.post("/api/bookings/", {"event": event.id, "seats": 1}, format="json")
        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 400)

    def test_cancelled_seats_become_available_again(self):
        event = self.make_event(seats=2)
        self.client.force_authenticate(user=self.alice)
        booking = self.client.post("/api/bookings/", {"event": event.id, "seats": 2}, format="json")
        cancel = self.client.post(f"/api/bookings/{booking.data['id']}/cancel/")
        self.assertEqual(cancel.status_code, 200)

        self.client.force_authenticate(user=self.bob)
        retry = self.client.post("/api/bookings/", {"event": event.id, "seats": 2}, format="json")
        self.assertEqual(retry.status_code, 201)

    def test_only_the_organizer_can_edit_an_event(self):
        event = self.make_event()
        self.client.force_authenticate(user=self.bob)
        response = self.client.patch(f"/api/events/{event.id}/", {"title": "Hacked"}, format="json")
        self.assertEqual(response.status_code, 403)

    def test_cannot_create_an_event_in_the_past(self):
        self.client.force_authenticate(user=self.alice)
        past = timezone.now() - timedelta(days=1)
        response = self.client.post(
            "/api/events/",
            {"title": "Old", "location": "Online", "starts_at": past.isoformat(), "total_seats": 10},
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_seat_total_cannot_drop_below_booked_seats(self):
        event = self.make_event(seats=5)
        Booking.objects.create(user=self.bob, event=event, seats=3)
        self.client.force_authenticate(user=self.alice)
        response = self.client.patch(f"/api/events/{event.id}/", {"total_seats": 2}, format="json")
        self.assertEqual(response.status_code, 400)

    def test_bookings_list_shows_only_my_bookings(self):
        event = self.make_event(seats=5)
        Booking.objects.create(user=self.bob, event=event, seats=1)
        Booking.objects.create(user=self.alice, event=event, seats=2)
        self.client.force_authenticate(user=self.alice)
        response = self.client.get("/api/bookings/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["seats"], 2)