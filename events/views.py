from django.db import transaction
from django.db.models import Sum
from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Booking, Event
from .serializers import BookingSerializer, EventSerializer


class EventListCreateView(generics.ListCreateAPIView):
    # Any logged-in user can list events and create one
    serializer_class = EventSerializer
    queryset = Event.objects.select_related("organizer").all()


class EventDetailView(generics.RetrieveUpdateDestroyAPIView):
    # Anyone logged in can view an event. Only its organizer can change or delete it.
    serializer_class = EventSerializer
    queryset = Event.objects.select_related("organizer").all()

    def perform_update(self, serializer):
        if serializer.instance.organizer != self.request.user:
            raise PermissionDenied("Only the organizer can edit this event.")
        serializer.save()

    def perform_destroy(self, instance):
        if instance.organizer != self.request.user:
            raise PermissionDenied("Only the organizer can delete this event.")
        instance.delete()


class BookingListCreateView(generics.ListCreateAPIView):
    serializer_class = BookingSerializer

    def get_queryset(self):
        # Users see only their own bookings
        return Booking.objects.filter(user=self.request.user).select_related("event")

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        event = serializer.validated_data["event"]
        seats = serializer.validated_data["seats"]

        with transaction.atomic():
            # Lock the event row. Any other booking for this event waits here
            # until this one finishes, so two people can't take the last seat.
            locked_event = Event.objects.select_for_update().get(pk=event.pk)

            booked = locked_event.bookings.filter(
                status=Booking.Status.CONFIRMED
            ).aggregate(total=Sum("seats"))["total"] or 0

            seats_left = locked_event.total_seats - booked
            if seats > seats_left:
                raise ValidationError(
                    {"seats": f"Only {seats_left} seat(s) left for this event."}
                )

            serializer.save()

        return Response(serializer.data, status=201)


class BookingCancelView(APIView):
    # Cancelling keeps the booking record and frees its seats
    def post(self, request, pk):
        booking = get_object_or_404(Booking, pk=pk, user=request.user)

        if booking.status == Booking.Status.CANCELLED:
            raise ValidationError("This booking is already cancelled.")

        booking.status = Booking.Status.CANCELLED
        booking.save(update_fields=["status", "updated_at"])
        return Response({"id": booking.pk, "status": booking.status})