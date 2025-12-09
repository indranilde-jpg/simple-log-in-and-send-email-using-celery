from rest_framework import status
from rest_framework.response import Response
from rest_framework.decorators import api_view,permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from .serializers import UserSerializer
from .models import User
from .task import send_welcome_email
from rest_framework_simplejwt.tokens import RefreshToken
from django.core.cache import cache


@api_view(['POST'])
def register(request):
  serializer = UserSerializer(data=request.data)
  if serializer.is_valid():
     serializer.save()
     user = User.objects.get(email=request.data['email'])
     send_welcome_email.delay(user.email)
     return Response({"message":"User created successfully","data":serializer.data,"email":user.email},status=status.HTTP_201_CREATED)
  return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def login(request):
  email = request.data.get("email")
  password = request.data.get("password")
  user = User.objects.filter(email=email).first()
  if not user:
    return Response({"message":"User not found"},status=status.HTTP_404_NOT_FOUND)
  if not user.check_password(password):
    return Response({"message":"Invalid password"},status=status.HTTP_401_UNAUTHORIZED)
  
  refresh = RefreshToken.for_user(user)
  send_welcome_email.delay(user.email)

  previous_email = cache.get("last_login_email")

  cache.set("last_login_email", user.email, timeout=24*60*60) 

  return Response(
    {"messages":"Login successful","data":{"refresh":str(refresh),"access":str(refresh.access_token),"current_email":user.email,"last_cached_email":previous_email}},status=status.HTTP_200_OK
  )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user(request):
    users = User.objects.all()
    serializer = UserSerializer(users, many=True)
    return Response({"data": serializer.data}, status=status.HTTP_200_OK)


  


# Create your views here.
