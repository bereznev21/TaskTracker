from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db import IntegrityError, transaction
from drf_spectacular.utils import extend_schema

from taskTracker.models import User
from taskTracker.serializers import RegisterSerializer, UserSerializer
from taskTracker.security import create_access_token
from taskTracker.serializers import LoginSerializer, TokenSerializer
from rest_framework.decorators import authentication_classes, permission_classes
from rest_framework.permissions import IsAuthenticated

from taskTracker.authentication import JWTAuthentication
from django.shortcuts import get_object_or_404

from taskTracker.models import Task
from taskTracker.serializers import TaskSerializer

@extend_schema(
    request=RegisterSerializer,
    responses={201: UserSerializer, 400: None, 409: None},
)
@api_view(["POST"])
def auth_register(request):
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    try:
        with transaction.atomic():
            user = User.objects.create_user(**serializer.validated_data)
    except IntegrityError:
        return Response({"detail": "Этот email уже зарегистрирован"}, status=409)

    return Response(UserSerializer(user).data, status=201)


@extend_schema(
    request=LoginSerializer,
    responses={200: TokenSerializer, 400: None, 401: None},
)
@api_view(["POST"])
def auth_login(request):
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    email = serializer.validated_data["email"]
    password = serializer.validated_data["password"]

    user = User.objects.filter(email=email).first()
    if user is None:
        User().set_password(password)
    if user is None or not user.check_password(password):
        return Response({"detail": "Неверный email или пароль"}, status=401)

    token = create_access_token(user.id)
    return Response({"access_token": token, "token_type": "bearer"})


@extend_schema(responses={200: UserSerializer, 401: None})
@api_view(["GET"])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def users_me(request):
    return Response(UserSerializer(request.user).data)


@extend_schema(methods=["GET"], responses={200: TaskSerializer(many=True), 401: None})
@extend_schema(
    methods=["POST"],
    request=TaskSerializer,
    responses={201: TaskSerializer, 400: None, 401: None},
)
@api_view(["GET", "POST"])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def tasks(request):
    if request.method == "GET":
        queryset = Task.objects.filter(owner=request.user)
        return Response(TaskSerializer(queryset, many=True).data)

    serializer = TaskSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save(owner=request.user)
    return Response(serializer.data, status=201)


@extend_schema(methods=["GET"], responses={200: TaskSerializer, 401: None, 404: None})
@extend_schema(
    methods=["PATCH"],
    request=TaskSerializer(partial=True),
    responses={200: TaskSerializer, 400: None, 401: None, 404: None},
)
@extend_schema(methods=["DELETE"], responses={204: None, 401: None, 404: None})
@api_view(["GET", "PATCH", "DELETE"])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def task_detail(request, task_id):
    task = get_object_or_404(Task, pk=task_id, owner=request.user)

    if request.method == "DELETE":
        task.delete()
        return Response(status=204)

    if request.method == "PATCH":
        serializer = TaskSerializer(task, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    return Response(TaskSerializer(task).data)