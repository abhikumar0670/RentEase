from rest_framework import serializers
from .models import House
from django.contrib.auth.models import User


class HouseOwnerSerializer(serializers.ModelSerializer):
    """
    Serializer for house owner information
    """
    class Meta:
        model = User
        fields = ('id', 'username', 'first_name', 'last_name', 'email')


class HouseSerializer(serializers.ModelSerializer):
    """
    Serializer for House model
    """
    owner = HouseOwnerSerializer(read_only=True)
    owner_id = serializers.IntegerField(write_only=True, required=False)

    class Meta:
        model = House
        fields = (
            'id', 'owner', 'owner_id', 'title', 'description', 
            'price', 'address', 'bedrooms', 'bathrooms', 
            'created_at', 'updated_at', 'is_available'
        )
        read_only_fields = ('id', 'created_at', 'updated_at')

    def create(self, validated_data):
        # Set the owner to the current user making the request
        validated_data['owner'] = self.context['request'].user
        return super().create(validated_data)

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Price must be greater than 0.")
        return value

    def validate_bedrooms(self, value):
        if value < 0:
            raise serializers.ValidationError("Number of bedrooms cannot be negative.")
        return value

    def validate_bathrooms(self, value):
        if value < 0:
            raise serializers.ValidationError("Number of bathrooms cannot be negative.")
        return value