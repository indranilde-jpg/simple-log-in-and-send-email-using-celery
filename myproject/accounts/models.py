from django.db import models
from django.contrib.auth.models import AbstractBaseUser,BaseUserManager,PermissionsMixin

class Usermanager(BaseUserManager):
  def create_user(self,email,password=None):
    if not email:
      raise ValueError("User must have an email address")
    user = self.model(email=self.normalize_email(email))
    user.set_password(password)
    user.save(using=self._db)
    return user
  def create_superuser(self,email,password=None, **extra_fields):
    extra_fields.setdefault('is_staff',False)
    extra_fields.setdefault('is_superuser',False)
    return self.create_user(email,password=password,**extra_fields)

class User(AbstractBaseUser,PermissionsMixin):
  name= models.CharField(max_length=255)
  email = models.EmailField(max_length=255,unique=True)
  password = models.CharField(max_length=255)
  is_active = models.BooleanField(default=True)
  is_staff = models.BooleanField(default=False)
  created_at = models.DateTimeField(auto_now_add=True)
  modified_by = models.CharField(max_length=255)
  modified_at = models.DateTimeField(auto_now=True)
  objects = Usermanager()

  USERNAME_FIELD = 'email'
  REQUIRED_FIELDS = ['name']

  def __str__(self):
    return self.email

