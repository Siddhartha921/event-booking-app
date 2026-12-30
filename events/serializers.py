from django.db.models import Sum
from django.utils import timezone
from rest_framework import serializers

from .models import Booking, Event


class EventSerializer(serializers.ModelSerializer):
    organizer_name = serializers.CharField(source="organizer.username", read_only=True)
    seats_left = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            "id", "organizer", "organizer_name", "title", "description",
            "location", "starts_at", "total_seats", "seats_left",
            "created_at", "updated_at",
        ]
        read_only_fields = ["organizer"]

    def get_seats_left(self, obj):
        # Total seats minus the seats in confirmed bookings
        booked = obj.bookings.filter(status=Booking.Status.CONFIRMED).aggregate(
            total=Sum("seats")
        )["total"] or 0
        return obj.total_seats - booked

    def validate_starts_at(self, value):
        # Only check on create, so organizers can still edit past events
        if self.instance is None and value <= timezone.now():
            raise serializers.ValidationError("The event must start in the future.")
        return value

    def validate(self, data):
        # Don't let the seat total drop below the seats already booked
        if self.instance is not None and "total_seats" in data:
            booked = self.instance.bookings.filter(status=Booking.Status.CONFIRMED).aggregate(
                total=Sum("seats")
            )["total"] or 0
            if data["total_seats"] < booked:
                raise serializers.ValidationError(
                    {"total_seats": f"{booked} seats are already booked, so the total can't go below that."}
                )
        return data

    def create(self, validated_data):
        # The organizer is always the logged-in user, never a value sent by the browser
        validated_data["organizer"] = self.context["request"].user
        return super().create(validated_data)


class BookingSerializer(serializers.ModelSerializer):
    event = serializers.PrimaryKeyRelatedField(queryset=Event.objects.all())
    event_title = serializers.CharField(source="event.title", read_only=True)

    class Meta:
        model = Booking
        fields = ["id", "event", "event_title", "seats", "status", "created_at"]
        read_only_fields = ["status"]

    def validate(self, data):
        event = data["event"]
        user = self.context["request"].user

        if event.starts_at <= timezone.now():
            raise serializers.ValidationError("This event has already started.")

        if Booking.objects.filter(user=user, event=event, status=Booking.Status.CONFIRMED).exists():
            raise serializers.ValidationError("You already have a booking for this event.")

        return data

    def create(self, validated_data):
        # The booking always belongs to the logged-in user
        validated_data["user"] = self.context["request"].user
        return super().create(validated_data)