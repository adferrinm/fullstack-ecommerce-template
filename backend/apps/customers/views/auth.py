"""
Authentication API views.
"""

from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth import login, logout
from apps.customers.serializers import (
    RegisterSerializer,
    LoginSerializer,
    ChangePasswordSerializer,
    CustomerSerializer,
)


class RegisterView(APIView):
    """
    Register a new user.

    POST /api/v1/auth/register/
    """

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.save()

        # Auto-login after registration
        login(request, user)

        # Return customer profile
        customer_serializer = CustomerSerializer(user.customer_profile)

        return Response(
            {
                "message": "Registration successful",
                "customer": customer_serializer.data,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    """
    Login user.

    POST /api/v1/auth/login/
    """

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data["user"]

        # Login user (creates session)
        login(request, user)

        # Return customer profile
        customer_serializer = CustomerSerializer(user.customer_profile)

        return Response(
            {"message": "Login successful", "customer": customer_serializer.data},
            status=status.HTTP_200_OK,
        )


class LogoutView(APIView):
    """
    Logout user.

    POST /api/v1/auth/logout/
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):
        logout(request)
        return Response({"message": "Logout successful"}, status=status.HTTP_200_OK)


class ChangePasswordView(APIView):
    """
    Change user password.

    POST /api/v1/auth/change-password/
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            {"message": "Password changed successfully"}, status=status.HTTP_200_OK
        )


class MeView(APIView):
    """
    Get current authenticated user profile.

    GET /api/v1/auth/me/
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = CustomerSerializer(request.user.customer_profile)
        return Response(serializer.data, status=status.HTTP_200_OK)
