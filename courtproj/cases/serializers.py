from rest_framework import serializers
from .models import User, Case, Vote

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id','username','email','role')

class CaseSerializer(serializers.ModelSerializer):
    submitter = UserSerializer(read_only=True)
    votes_count = serializers.SerializerMethodField()

    class Meta:
        model = Case
        fields = ('id','title','description','evidence','submitter','status','created_at','votes_count')
        read_only_fields = ('status','submitter')

    def get_votes_count(self, obj):
        return obj.votes.count()

class CaseCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Case
        fields = ('title','description','evidence')

class VoteSerializer(serializers.ModelSerializer):
    juror = UserSerializer(read_only=True)
    class Meta:
        model = Vote
        fields = ('id','case','juror','vote','created_at')
        read_only_fields = ('juror','created_at')
