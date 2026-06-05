from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import Prediction


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        print(f"DEBUG: CustomTokenObtainPairSerializer.validate called for user {self.user.username}")
        
        # Add custom claims
        data['user'] = {
            'id': self.user.id,
            'username': self.user.username,
            'email': self.user.email,
            'is_staff': self.user.is_staff,
            'is_superuser': self.user.is_superuser,
        }
        
        return data


class PredictionInputSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=255)
    bio = serializers.CharField(allow_blank=True, required=False)
    tweets = serializers.CharField(allow_blank=True, required=False)
    followers = serializers.IntegerField(min_value=0)
    following = serializers.IntegerField(min_value=0)
    tweet_count = serializers.IntegerField(min_value=0, required=False, default=0)
    profile_image_flag = serializers.BooleanField()
    account_age_days = serializers.IntegerField(min_value=0, required=False, default=0)


class PredictionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Prediction
        fields = [
            "id",
            "username",
            "bio",
            "tweets",
            "followers",
            "following",
            "tweet_count",
            "profile_image_flag",
            "account_age_days",
            "prediction_label",
            "probability",
            "created_at",
        ]

