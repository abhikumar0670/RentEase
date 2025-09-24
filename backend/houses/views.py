from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import House
from .serializers import HouseSerializer


class HousePermission(permissions.BasePermission):
    """
    Custom permission class for House objects:
    - Allow any user to view listings (GET, HEAD, OPTIONS)
    - Require authentication for creating listings (POST)
    - Only allow owners to modify their own listings (PUT, PATCH, DELETE)
    """
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        # Read permissions for any request
        if request.method in permissions.SAFE_METHODS:
            return True
        # Write permissions only for the owner of the house
        return obj.owner == request.user


class HouseViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing rental house listings
    Provides CRUD operations with proper permissions
    """
    queryset = House.objects.all()
    serializer_class = HouseSerializer
    permission_classes = [HousePermission]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['bedrooms', 'bathrooms', 'is_available']
    search_fields = ['title', 'description', 'address']
    ordering_fields = ['price', 'created_at', 'bedrooms', 'bathrooms']
    ordering = ['-created_at']

    def get_queryset(self):
        """
        Optionally restricts the returned houses to a given user,
        by filtering against a `owner` query parameter in the URL.
        """
        queryset = House.objects.all()
        owner = self.request.query_params.get('owner', None)
        if owner is not None:
            queryset = queryset.filter(owner__id=owner)
        return queryset

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def my_listings(self, request):
        """
        Get all listings for the current authenticated user
        """
        houses = House.objects.filter(owner=request.user)
        serializer = self.get_serializer(houses, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def toggle_availability(self, request, pk=None):
        """
        Toggle the availability status of a house listing
        """
        house = self.get_object()
        if house.owner != request.user:
            return Response(
                {'error': 'You can only modify your own listings'}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        house.is_available = not house.is_available
        house.save()
        
        serializer = self.get_serializer(house)
        return Response(serializer.data)
